# Nursing research in the Amazon and the Guianas: OpenAlex searches (Search 1 and, inside it, Search 2 on nephrology).
#
# 1. Counts for each search arm (1-2 minutes). Send the numbers to Claude:
#      powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\nursing_review\nursing_openalex.ps1" -Mode counts
# 2. Download every arm (raw OpenAlex pages, resumable: run the same command again after an interruption):
#      powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\nursing_review\nursing_openalex.ps1" -Mode download
#
# Search 2 (nephrology nursing) is a subset of Search 1, so it is not downloaded separately:
# the kidney block is applied to the downloaded records afterwards.
# Uses $env:OPENALEX_API_KEY if set. Never paste a key in a chat.
param([ValidateSet('counts','download')][string]$Mode='counts')

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$keyq = if ($env:OPENALEX_API_KEY) { "&api_key=$($env:OPENALEX_API_KEY)" } else { '' }

# ---------------- blocks (same as the search strategy doc)
$N = '(nurse OR nurses OR nursing OR enfermagem OR enfermeiro OR enfermeira OR enfermeiros OR enfermeiras OR enfermeria OR enfermero OR enfermera OR enfermeros OR enfermeras OR infirmier OR infirmiere OR infirmiers OR infirmieres OR "soins infirmiers" OR verpleegkundige OR verpleegkunde OR verpleging)'
$U = '(nursing OR nurse OR enfermagem OR enfermeria OR "soins infirmiers" OR infirmier OR verpleegkunde OR verpleegkundige)'
$CITIES = '(manaus OR belem OR macapa OR "boa vista" OR "porto velho" OR "rio branco" OR santarem OR iquitos OR cayenne OR paramaribo)'
# G is split in three packets to keep each request short
$G = @(
  '(amazon OR amazonia OR amazonian OR amazonie OR "legal amazon" OR "amazonia legal" OR "guiana shield" OR "guyana shield" OR guianas OR "french guiana" OR "french guyana" OR "guiana francesa" OR "guayana francesa" OR guyane OR cayenne OR suriname OR surinam OR surinamese OR paramaribo OR guyana OR guyanese)',
  '(amazonas OR "para state" OR "state of para" OR "estado do para" OR "acre state" OR "estado do acre" OR amapa OR rondonia OR roraima OR "mato grosso" OR maranhao OR tocantins OR manaus OR belem OR santarem OR macapa OR "porto velho" OR "rio branco" OR "boa vista")',
  '(iquitos OR loreto OR ucayali OR pucallpa OR "madre de dios" OR "puerto maldonado" OR putumayo OR caqueta OR guainia OR vaupes OR guaviare OR "beni bolivia" OR "departamento del beni" OR "pando bolivia" OR "bolivar state" OR "estado bolivar" OR "ciudad bolivar" OR "delta amacuro")'
)
function S($field, $q) { "$field.search:" + [uri]::EscapeDataString($q) }

# ---------------- arms of Search 1 (name -> OpenAlex filter)
$arms = [ordered]@{}
for ($i = 0; $i -lt 3; $i++) {
  $g = $G[$i]; $k = $i + 1
  $arms["a1_topic_place_g$k"]       = S 'title_and_abstract' "$N AND $g"                                    # nursing topic, place in text
  $arms["a2_nurseauthor_place_g$k"] = (S 'raw_affiliation_strings' $U) + ',' + (S 'title_and_abstract' $g)  # nurse author, place in text
  $arms["a5_nursingfield_place_g$k"] = 'primary_topic.field.id:29,' + (S 'title_and_abstract' $g)           # OpenAlex Nursing field, place in text
}
$arms['a3_topic_guianas_inst']   = (S 'title_and_abstract' $N) + ',authorships.institutions.country_code:GF|SR|GY'   # nursing topic, author in the Guianas
$arms['a3_topic_regional_city']  = (S 'title_and_abstract' $N) + ',' + (S 'raw_affiliation_strings' $CITIES)      # nursing topic, author in a regional city
$arms['a4_nurseauthor_guianas']  = (S 'raw_affiliation_strings' $U) + ',authorships.institutions.country_code:GF|SR|GY'
$arms['a4_nurseauthor_regional'] = S 'raw_affiliation_strings' "$U AND $CITIES"                                     # nursing school in a regional city

function Get-Text($u) {
  for ($t = 1; $t -le 8; $t++) {
    try { Start-Sleep -Milliseconds 120; $r = Invoke-WebRequest -Uri $u -UseBasicParsing -TimeoutSec 180; return [Text.Encoding]::UTF8.GetString($r.RawContentStream.ToArray()) }
    catch {
      $code = try { [int]$_.Exception.Response.StatusCode } catch { 0 }
      if ($code -eq 400) { return "ERROR400 $($_.ErrorDetails.Message)" }
      Write-Host "    retry $t ($($_.Exception.Message))"; Start-Sleep -Seconds (5 * $t)
    }
  }
  return $null
}

if ($Mode -eq 'counts') {
  foreach ($a in $arms.Keys) {
    $txt = Get-Text ("https://api.openalex.org/works?filter=$($arms[$a])&per-page=1&select=id$keyq")
    if ($txt -and $txt.StartsWith('ERROR400')) { Write-Host ("{0,-28} refused: {1}" -f $a, $txt.Substring(9)) ; continue }
    $m = [regex]::Match([string]$txt, '"count"\s*:\s*(\d+)')
    Write-Host ("{0,-28} {1,8:N0} works" -f $a, $(if ($m.Success) { [int]$m.Groups[1].Value } else { 'no answer' }))
  }
  Write-Host 'Send these numbers to Claude.'; exit
}

# ---------------- download: raw pages, one folder, resumable
$out = Join-Path $dir 'openalex_pages'; New-Item -ItemType Directory -Force -Path $out | Out-Null
$sel = 'id,ids,doi,title,publication_year,type,language,primary_location,primary_topic,keywords,authorships,abstract_inverted_index'
foreach ($a in $arms.Keys) {
  $state = Join-Path $out "$a.cursor"
  $cursor = if (Test-Path $state) { (Get-Content $state).Trim() } else { '*' }
  $page = (Get-ChildItem $out -Filter "${a}_*.json" | Measure-Object).Count
  while ($cursor -and $cursor -ne 'DONE') {
    $c = if ($cursor -eq '*') { '*' } else { [uri]::EscapeDataString($cursor) }   # the first cursor must stay a raw *
    $txt = Get-Text ("https://api.openalex.org/works?filter=$($arms[$a])&per-page=200&select=$sel&cursor=$c$keyq")
    if (-not $txt) { throw 'OpenAlex did not answer; run the same command again to resume' }
    if ($txt.StartsWith('ERROR400')) { Write-Host "  $a refused by OpenAlex: $($txt.Substring(9))"; Set-Content -Path $state -Value 'DONE'; break }
    if ($txt -notmatch '"results"\s*:\s*\[\s*\]') {
      $page++
      $f = Join-Path $out ("{0}_{1:D4}.json" -f $a, $page)
      for ($t = 1; $t -le 20; $t++) { try { [IO.File]::WriteAllText($f, $txt, (New-Object Text.UTF8Encoding $false)); break } catch { Start-Sleep -Milliseconds (300 * $t) } }
    }
    $m = [regex]::Match($txt, '"next_cursor"\s*:\s*"([^"]+)"'); $cursor = if ($m.Success) { $m.Groups[1].Value } else { 'DONE' }
    for ($t = 1; $t -le 20; $t++) { try { Set-Content -Path $state -Value $cursor; break } catch { Start-Sleep -Milliseconds (300 * $t) } }
  }
  Write-Host ("  {0,-28} done ({1} pages)" -f $a, $page)
}
Write-Host "Done. Tell Claude the download is finished: the pages are in $out"

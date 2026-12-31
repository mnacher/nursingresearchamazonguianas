"""Maps affiliation strings to territories and nursing schools, and classifies collaboration. Reconstructed."""
import re
from rules import norm
SCHOOL=re.compile(r"\b(?:nursing|nurse|enfermagem|enfermeria|soins infirmiers|infirmier|verpleegkund)")
REG={'AM':r"amazonas(?!,? peru)|manaus|\bufam\b|\buea\b|parintins|coari\b|itacoatiara|tabatinga",
'PA':r"belem|\bestado do para\b|federal do para\b|para state|state of para\b|santarem|oeste do para|\bufpa\b|\buepa\b|\bufopa\b|ananindeua|castanhal|maraba\b|altamira|tucurui|sudeste do para",
'AP':r"amapa|macapa|unifap|oiapoque",'RR':r"roraima|boa vista|\bufrr\b",'RO':r"rondonia|porto velho|\bunir\b|ji-parana|cacoal|ariquemes|vilhena",
'AC':r"\bacre\b|rio branco|\bufac\b|cruzeiro do sul",'MT':r"mato grosso(?! do sul)|cuiaba|\bufmt\b|\bunemat\b|rondonopolis|sinop\b|varzea grande|caceres",
'MA':r"maranhao|sao luis|\bufma\b|\buema\b|imperatriz|uniceuma",'TO':r"tocantins|araguaina|\buft\b|gurupi|palmas",
'GF':r"cayenne|french guiana|guyane|guiana francesa|kourou",'SR':r"suriname|paramaribo|anton de kom",'GY':r"(?<!french )guyana|georgetown public",
'AND':r"iquitos|amazonia peruana|loreto|ucayali|pucallpa|madre de dios|puerto maldonado|amazonas,? peru|chachapoyas|san martin,? peru|tarapoto|putumayo|caqueta|florencia|leticia|ciudad bolivar|universidad de oriente|puyo|napo\b|beni\b|pando\b"}
NAT={'BR-other':r"brazil|brasil|\bbr\b|universidade|faculdade|sao paulo|rio de janeiro|minas gerais|parana\b|bahia|ceara|fortaleza|goias|brasilia|pernambuco|recife|piaui|teresina|natal\b|rio grande do|santa catarina|florianopolis|porto alegre|curitiba|belo horizonte|campinas|paraiba|sergipe|alagoas|espirito santo|fiocruz|secretaria|ministerio da saude",
'Andean-other':r"peru\b|lima\b|colombia|bogota|ecuador|quito|bolivia|venezuela|caracas",'US':r"united states|\busa\b|u\.s\.a|california|new york|texas|florida|massachusetts|\bboston|washington|north carolina|maryland",
'CA':r"canada|ontario|toronto|quebec",'FR':r"france\b|paris\b",'NL':r"netherlands|amsterdam|rotterdam|utrecht",'PT':r"portugal|lisboa|lisbon|coimbra|\bporto,",'ES':r"spain|espana|madrid|barcelona",'GB':r"united kingdom|\buk\b|london|england|scotland",
'Other':r"chile|mexico|argentina|cuba\b|australia|germany|italy|india\b|china|sweden|switzerland|belgium|japan|south africa|nigeria|jamaica|trinidad|barbados|iran|uruguay|paraguay|costa rica|norway|denmark"}
RX={k:re.compile(v) for k,v in REG.items()}; NX={k:re.compile(v) for k,v in NAT.items()}
def units(a):
    a=norm(a)
    u=[k for k,r in RX.items() if r.search(a)]
    if u: return u
    f=[k for k,r in NX.items() if k!='BR-other' and r.search(a)]
    if f: return f[:1]
    return ['BR-other'] if NX['BR-other'].search(a) else []

REGIONAL = list(REG)
COUNTRY = {**{k: 'BR' for k in ('AM', 'PA', 'AP', 'RR', 'RO', 'AC', 'MT', 'MA', 'TO', 'BR-other')}, 'AND': 'Andean', 'Andean-other': 'Andean'}

def authors(aff, source):
    return re.split(r'\|\|?' if source == 'PubMed' else r'\|\|', aff or '')

def collaboration(u):
    """u: set of units of a record."""
    if not u: return None
    reg = [x for x in u if x in REGIONAL]
    if not reg: return 'No regional author'
    if len({COUNTRY.get(x, x) for x in u}) > 1: return 'International'
    if any(x not in REGIONAL for x in u): return 'Regional + rest of country'
    return 'Regional only' if len(reg) == 1 else 'Several regional units'

"""Regional place names (Amazon and the Guianas) in four languages, with homonyms removed.
Shared with the author's pathology and mental health reviews."""
import re, unicodedata

def norm(s):
    s = ''.join(c for c in unicodedata.normalize('NFKD', str(s or '')) if not unicodedata.combining(c)).lower()
    return re.sub(r'[‐-―]', '-', s)

def R(*alts):
    return re.compile(r'\b(?:' + '|'.join(alts) + r')', re.I)

# ------------------------------------------------------------------ geography
NOISE = R(r'amazon mechanical turk', r'mechanical turk', r'mturk', r'amazon web services', r'amazon\.com', r'amazon gift',
          r'amazon (?:prime|alexa|echo|fresh|kindle)', r'amazon (?:product|customer|review|marketplace|vouchers?)',
          r'amazon syndrome', r'amazon parrot', r'amazona (?:aestiva|amazonica|ochrocephala|auropalliata|oratrix|ventralis)',
          r'cayenne pepper', r'capsicum', r'pimenta de caiena')
OUTSIDE = R(r'santarem and leiria', r'leiria', r'politecnico de santarem', r'polytechnic (?:institute )?of santarem', r'santarem,? portugal',
            r'beni[- ]?suef', r'beni[- ]?mellal', r'beni[- ]?abbes', r'mato grosso do sul', r'boa vista,? cab', r'cabo verde', r'cape verde', r'ciudad bolivar,? bogota', r'bogota')

T = {  # territory -> patterns on normalised text
 'BR:Amazonas': [r'manaus', r'sao gabriel da cachoeira', r'tefe\b', r'parintins', r'itacoatiara', r'coari\b', r'tabatinga', r'estado do amazonas',
                 r'amazonas state', r'state of amazonas', r'amazonas,? brazil', r'amazonas,? brasil', r'alto solimoes', r'rio negro,? amazonas'],
 'BR:Para': [r'para state', r'state of para\b', r'estado do para\b', r'para,? brazil', r'para,? brasil', r'belem', r'santarem', r'maraba\b',
             r'altamira', r'tapajos', r'marajo', r'ananindeua', r'castanhal', r'tucurui', r'paragominas', r'sudeste paraense', r'nordeste paraense'],
 'BR:Acre': [r'estado do acre', r'acre state', r'state of acre', r'acre,? brazil', r'acre,? brasil', r'rio branco', r'cruzeiro do sul,? acre', r'acreano'],
 'BR:Amapa': [r'amapa', r'macapa', r'oiapoque'],
 'BR:Rondonia': [r'rondonia', r'porto velho', r'ji-?parana'],
 'BR:Roraima': [r'roraima', r'boa vista', r'yanomami'],
 'BR:Mato Grosso': [r'mato grosso(?! do sul)', r'cuiaba', r'rondonopolis', r'xingu'],
 'BR:Maranhao': [r'maranhao', r'sao luis', r'imperatriz', r'maranhense'],
 'BR:Tocantins': [r'tocantins', r'araguaina', r'palmas,? (?:to|tocantins)'],
 'BR:unspecified': [r'amazonia legal', r'legal amazon', r'brazilian amazon', r'amazonia brasileira', r'amazonia brasilena', r'north(?:ern)? (?:region of )?brazil',
                    r'regiao norte', r'norte do brasil', r'brazilian north'],
 'PE': [r'iquitos', r'loreto', r'ucayali', r'pucallpa', r'madre de dios', r'puerto maldonado', r'peruvian amazon', r'amazonia peruana',
        r'selva peruana', r'tarapoto', r'takiwasi', r'moyobamba', r'yurimaguas', r'san martin,? peru', r'chachapoyas', r'bagua', r'satipo', r'amazonas,? peru'],
 'CO': [r'putumayo', r'caqueta', r'guainia', r'vaupes', r'guaviare', r'leticia,? (?:amazonas|colombia)', r'colombian amazon', r'amazonia colombiana', r'mocoa', r'amazonas,? colombia'],
 'EC': [r'ecuadorian amazon', r'amazonia ecuatoriana', r'amazon(?:ian)? (?:region of )?ecuador', r'napo\b', r'pastaza', r'provincia de orellana', r'orellana province',
        r'francisco de orellana', r'sucumbios', r'morona santiago', r'zamora chinchipe', r'lago agrio', r'puyo\b', r'achuar', r'waorani|huaorani'],
 'BO': [r'departamento del? beni', r'beni department', r'beni,? bolivia', r'beni bolivia', r'riberalta', r'departamento de pando', r'pando,? bolivia',
        r'cobija', r'bolivian amazon', r'amazonia boliviana', r'tsimane', r'chimane', r'trinidad,? bolivia'],
 'VE': [r'estado bolivar', r'bolivar state', r'state of bolivar', r'ciudad bolivar', r'delta amacuro', r'puerto ayacucho', r'venezuelan amazon',
        r'amazonia venezolana', r'amazonas,? venezuela', r'gran sabana', r'warao', r'yanomami,? venezuela'],
 'GF': [r'french guian', r'french guyan', r'guyane', r'guiana francesa', r'guayana francesa', r'cayenne', r'kourou', r'saint[- ]laurent[- ]du[- ]maroni',
        r'maripasoula', r'camopi', r'trois[- ]sauts', r'remire', r'matoury', r'apatou', r'grand[- ]santi', r'papaichton', r'wayampi|wayana|teko\b|emerillon'],
 'SR': [r'suriname', r'surinam\b', r'surinaam', r'paramaribo', r'nickerie', r'marowijne', r'brokopondo', r'moengo', r'saramacca'],
 'GY': [r'guyana', r'guyanese', r'georgetown,? guyana', r'berbice', r'essequibo', r'rupununi', r'lethem', r'linden,? guyana'],
}
TRX = {k: R(*v) for k, v in T.items()}
GENERIC = R(r'amazon', r'amazonia', r'amazonie', r'guiana shield', r'guyana shield', r'escudo guianes', r'guianas', r'pan-?amazon')
AMAZONAS = R(r'amazonas')
def text_of(r):
    return ' '.join([r['title'], r['title2'], r['abstract'], r['kw']])

def geo(r):
    raw = text_of(r); t = norm(raw)
    if r.get('mesh'): t += ' ' + norm(r['mesh'])
    t2 = OUTSIDE.sub(' ', NOISE.sub(' ', t))
    terr = {k for k, rx in TRX.items() if rx.search(t2)}
    if re.search(r'\bPará\b', raw): terr.add('BR:Para')
    # Amazonas without a Brazilian marker -> Peru / Colombia / Venezuela if those are named
    if AMAZONAS.search(t2) and not terr & {'BR:Amazonas'}:
        if re.search(r'\bperu', t2): terr.add('PE')
        elif re.search(r'\bcolombi', t2): terr.add('CO')
        elif re.search(r'\bvenezuel', t2): terr.add('VE')
        else: terr.add('BR:Amazonas')
    # French Guyana must not count as Guyana
    if 'GY' in terr and not re.search(r'(?<!french )(?<!french-)guyan(?!e)', re.sub(r'french guyan\w*', ' ', t2)):
        terr.discard('GY')
    gen = bool(GENERIC.search(t2))
    return terr, gen, bool(NOISE.search(t)), t2


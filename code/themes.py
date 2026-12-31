"""Main themes: the theme with most keyword hits, title counted twice; ties go to the first theme listed.
Reconstructed: term lists were tuned on 70% of the coded records and tested on the other 30%."""
import re
from rules import norm
THEMES = [
    ('Maternal, newborn & child',
     'matern|pregnan|gestan|gestac|prenatal|pre-natal|antenatal|partos?\\b|parturient|puerper|postpartum|pos-parto|postparto|obstetr|childbirth|parteir|parter|neonat|newborn|recem-nascid|recien nacid|infants?\\b|breastfe|breast-fe|aleitamento|amament|lactancia|child|crianca|pediatr'),
    ('Infectious diseases',
     '\\bhiv\\b|aids\\b|tubercul|leprosy|hansen|malaria|dengue|zika|chikungunya|covid|sars-cov|coronavirus|syphilis|sifilis|hepatit|leishman|chagas|infecc|infection|sexually transmitted|vaccin|vacina|viral|influenza|\\bist\\b'),
    ('Chronic disease & cancer',
     'cancer|oncolog|neoplas|diabet|hipertens|hypertens|chronic|cronic|cardiovasc|renal|kidney|dialis|dialys|obes|stroke|\\bavc\\b|quimioterap|chemotherap|heart failure|ferida|wound'),
    ('Ageing',
     'elderly|older (?:adults?|people|persons?)|idos[oa]s?\\b|envelhec|ageing|aging|ancian|adult[oa]s? mayor|geriatr|gerontol|alzheimer|dementia|demencia'),
    ('Mental health',
     'mental|depress|anxiety|ansiedad|suicid|psiquiatr|psychiatr|psychosoc|psicolog|psycholog|psiquic|burnout|stress|estresse|drogas|alcool|alcohol|drug use|substance'),
    ('Hospital care & patient safety',
     'hospital|intensive care|terapia intensiva|\\buti\\b|\\bicu\\b|cirurg|perioperat|emergenc|urgenc|patient safety|seguranca do paciente|pressure (?:injur|ulcer)|lesa?o?e?s? por pressao|ulceras? por pressao|adverse event|eventos? adversos?|medicacao|curativo'),
    ('Primary & community care',
     'primary (?:health )?care|atencao (?:primaria|basica)|atencion primaria|family health|saude da familia|community health|comunitari|unidades? basicas?|visita domiciliar|saude publica|public health'),
    ('Nursing education',
     'ensino|ensenanza|teaching|student|estudante|estudiante|graduac|curricul|aprendiz|learning|formacao|training|residenc'),
    ('Nursing workforce & management',
     'workforce|working conditions|condicoes de trabalho|trabalhador|workers?\\b|lideranca|dimensionamento|staffing|job satisfaction|satisfacao (?:no|profissional)|equipe de enfermagem|nursing (?:team|staff)|ocupacional|occupational'),
    ('Indigenous & traditional peoples',
     'indigen|quilombol|ribeirinh|riverine|amerindi|maroon|yanomami|traditional (?:peoples|communit|populations)|(?:povos|comunidades|populacoes) tradicionais|etnia|aldeia'),
]
GROUP = {'Chronic disease & cancer': 'Chronic disease, cancer & ageing', 'Ageing': 'Chronic disease, cancer & ageing',
         'Nursing education': 'Nursing education & workforce', 'Nursing workforce & management': 'Nursing education & workforce'}
RX = [(n, re.compile(r'\b(?:' + p + ')')) for n, p in THEMES]
ORDER = ['Maternal, newborn & child', 'Infectious diseases', 'Chronic disease, cancer & ageing', 'Mental health', 'Hospital care & patient safety',
         'Primary & community care', 'Nursing education & workforce', 'Indigenous & traditional peoples', 'Other / general']

def main_theme(title, abstract):
    t, a = norm(title), norm(abstract)
    n, i, name = max((2 * len(rx.findall(t)) + len(rx.findall(a)), -i, name) for i, (name, rx) in enumerate(RX))
    return GROUP.get(name, name) if n else 'Other / general'

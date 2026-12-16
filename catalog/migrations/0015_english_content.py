"""English text for the catalogue, projects and news that existed when the English version launched.

Only empty `_en` fields are filled, so running it never overwrites text edited in the admin.
Records are matched by primary key; one that no longer exists is skipped.
"""
from django.db import migrations

OPTIONS_CONTAINER = 'Individual identification\nAlternative Ø 160 mm wheels\nForklift handling\nFoot-operated lid opening'

CATEGORIES = {
    1: {
        'name': 'Waste containers',
        'description': 'Mobile and steel containers for municipalities, building sites and industrial sites, from 1100 l to 20 m³.',
        'meta_description': 'Waste containers from the manufacturer: 1100 l “Bobar” and “Rakla”, 4 m³ steel containers, '
                            'construction skips up to 20 m³, green waste and recycling containers.',
        'body': 'We make containers for every stage of waste collection: 1100 l mobile containers for towns and villages, '
                '4 m³ steel household containers, construction skips up to 20 m³ and green waste containers.\n\n'
                'The mobile models are emptied by all types of trucks with EN 1501-5 lifting devices, and the steel ones '
                'have trunnions compatible with DIN 30723 vehicles. Every container can be given individual '
                'identification, which helps municipalities and companies that manage large numbers of containers.',
    },
    2: {
        'name': 'Bins and containers',
        'description': 'Metal waste and ash bins for homes, small towns and municipal sites.',
        'meta_description': '110 l metal waste bins, recycling bins and 0.27 m³ ash bins from the manufacturer. '
                            'Technical data and quotations from RILA-SNM.',
        'body': 'The 110 l metal bin is a classic, designed to the historical DIN 6629 and BDS 2587 standards. It is '
                'emptied by trucks with an EN 1501-5 comb lift, and with the extra options it can run quietly or move '
                'on wheels.\n\n'
                'This category also includes the recycling bin with an opening for each fraction, and the ash bin for '
                'the winter heating season, which stacks inside the next one to save space in summer.',
    },
    3: {
        'name': 'Park furniture',
        'description': 'Park litter bins, benches and planters for towns and cities, in the colours you choose.',
        'meta_description': 'Park litter bins from 20 to 85 l, benches with wooden slats and metal planters for parks '
                            'and public spaces. Any colour. RILA-SNM, Rila, Bulgaria.',
        'body': 'Our park litter bins and benches are made for streets, squares and parks. The range runs from a light '
                'bin on a post to a bin with a concrete base and a model with an ashtray for separate collection.\n\n'
                'They are powder coated or wet painted in the colour you choose, and the benches have a galvanised '
                'steel frame with wooden slats, for anchoring into a floor or the ground, or as a free-standing model.',
    },
}

PRODUCTS = {
    1: {
        'name': 'Mobile container “Bobar”',
        'highlight': '1100 l',
        'short_description': '1100 l mobile container with a domed lid and four wheels, in hot-dip galvanised steel.',
        'description': 'Mobile waste container with a domed lid and four wheels, for the temporary storage of waste '
                       'with a nominal density of 0.4 kg/dm³. It has a lifting interface for all types of trucks with '
                       'lifting devices to EN 1501-5.',
        'specifications': {
            'Capacity': '1100 l',
            'Nominal load': '440 kg',
            'Weight': 'approx. 130 kg',
            'Material': 'steel, hot-dip galvanised',
            'Thickness': '1.5 – 4 mm',
            'Lid': 'domed',
            'Wheels': '4, Ø 200 mm, 2 with brakes',
            'Emptying': 'trucks with EN 1501-5 lifting devices',
        },
        'standards': 'EN 840-3\nEN 840-5\nEN 840-6',
        'options': OPTIONS_CONTAINER,
    },
    2: {
        'name': 'Mobile container “Rakla”',
        'highlight': '1100 l',
        'short_description': '1100 l mobile container with a flat lid and four wheels, in HDPE or hot-dip galvanised sheet steel.',
        'description': 'Mobile waste container with a flat lid and four wheels, for the temporary storage of waste with '
                       'a nominal density of 0.4 kg/dm³. It has a lifting interface for all types of trucks with lifting '
                       'devices to EN 1501-5: trunnions at the side and a comb at the front.',
        'specifications': {
            'Capacity': '1100 l',
            'Nominal load': '440 kg',
            'Weight': 'approx. 120 kg',
            'Body material': 'HDPE or hot-dip galvanised sheet steel',
            'Lid material': 'HDPE or hot-dip galvanised sheet steel',
            'Thickness': '1.5 – 4 mm',
            'Wheels': '4, Ø 200 mm, 2 with brakes',
            'Emptying': 'EN 1501-5, by trunnions (side) and comb (front)',
        },
        'standards': 'EN 840-2\nEN 840-5\nEN 840-6',
        'options': OPTIONS_CONTAINER,
    },
    3: {
        'name': 'Steel container, household',
        'highlight': '4 m³',
        'short_description': '4 m³ steel container for household and industrial waste, with 4 or 6 flat lids.',
        'description': '4 m³ steel container for the temporary storage of household and industrial waste, with 4 or 6 '
                       'flat lids opened by hand. It has four lifting trunnions compatible with DIN 30723 vehicles and '
                       'is designed to Bulgarian industry standards.',
        'specifications': {
            'Capacity': '4 m³ (4000 l)',
            'Nominal load': '1600 kg',
            'Weight': 'approx. 400 kg',
            'Material': 'hot-rolled sheet steel',
            'Thickness': '2 – 4 mm',
            'Lids': '4 or 6 flat, opened by hand',
            'Lifting': '4 trunnions, compatible with DIN 30723',
            'Type': 'stationary',
        },
        'standards': 'Certificate of conformity',
        'options': 'Individual identification\nOther capacities available',
    },
    4: {
        'name': 'Steel container, construction',
        'highlight': 'up to 20 m³',
        'short_description': 'Steel skip for construction waste, mortar and industrial waste, from 2 to 20 m³.',
        'description': 'Steel container for construction waste, mortar and all kinds of industrial waste. It has four '
                       'lifting trunnions compatible with DIN 30723 vehicles. It comes as an asymmetric 4 m³ container '
                       'and as symmetric 3 m³ and 5.5 m³ containers. It can be fitted with a PVC cover, held taut by an '
                       'elastic rope on hooks along the walls, which keeps the load from spilling and getting wet in transit.',
        'specifications': {
            'Capacity': '2 – 20 m³',
            'Thickness': '2 – 10 mm',
            'Material': 'hot-rolled sheet steel',
            'Versions': 'asymmetric 4 m³; symmetric 3 m³ and 5.5 m³',
            'Weight and load': 'depending on capacity',
            'Lifting': '4 trunnions, compatible with DIN 30723',
            'Installation': 'stationary',
        },
        'standards': 'DIN 30720\nDIN 30722\nDIN 30735\nCertificate of conformity',
        'options': 'Individual identification\nFloor and end walls reinforced with extra sections\n'
                   'PVC cover with elastic rope',
    },
    5: {
        'name': 'Green waste container',
        'highlight': '1 – 3 m³',
        'short_description': 'Steel container for branches, grass and leaves, with ventilation holes that stop the waste rotting.',
        'description': 'Steel container for green waste from tree surgery, grass cutting and autumn leaf collection. '
                       'It has four lifting trunnions compatible with DIN 30723 vehicles, and the holes in the floor '
                       'stop the waste from rotting.',
        'specifications': {
            'Capacity': '1000 – 3000 l',
            'Material': 'hot-rolled sheet steel',
            'Ventilation': 'extra holes in the floor',
            'Weight and load': 'depending on capacity',
            'Lifting': '4 trunnions, compatible with DIN 30723',
            'Installation': 'stationary',
        },
        'standards': 'DIN 30720\nDIN 30722\nDIN 30735',
        'options': 'Individual identification',
    },
    6: {
        'name': 'Recycling containers',
        'highlight': '3 colours',
        'short_description': 'Mobile containers with a domed lid and four wheels, in blue, green and yellow for each fraction.',
        'description': 'Mobile waste container with a domed lid and four wheels, designed to be emptied by all types '
                       'of trucks with lifting devices to EN 1501-5. The lid is designed specifically for the separate '
                       'collection systems used in Bulgarian towns and villages.',
        'specifications': {
            'Colours': 'blue, green, yellow',
            'Lid': 'domed, for separate collection',
            'Wheels': '4',
            'Blue': 'paper waste',
            'Green': 'glass waste',
            'Yellow': 'plastic waste',
            'Emptying': 'trucks with EN 1501-5 lifting devices',
        },
    },
    7: {
        'name': 'Metal bin',
        'highlight': '110 l',
        'short_description': '110 l bin with a flat lid opened by hand and a bracket for EN 1501-5 comb-lift trucks.',
        'description': 'Metal waste bin with a flat lid opened by hand, for the temporary storage of waste with a '
                       'nominal density of 0.4 kg/dm³. Its bracket suits all types of trucks with EN 1501-5 lifting '
                       'devices (comb lift). It is designed to the historical DIN 6629 and BDS 2587 standards.',
        'specifications': {
            'Capacity': '110 l',
            'Nominal load': '44 kg',
            'Weight': 'approx. 15 kg',
            'Maximum load': '75 kg',
            'Material': 'galvanised sheet steel or HDPE',
            'Thickness': '1 or 1.2 mm',
            'Lid': 'flat, opens by hand to 210°',
            'Type': 'stationary',
        },
        'standards': 'DIN 6629\nBDS 2587\nCertificate of conformity\nTest report on load capacity and bracket strength',
        'options': 'Individual identification\nExtra rubber ring for quiet use\n2 wheels for easy moving',
    },
    8: {
        'name': 'Ash bin',
        'highlight': '0.27 m³',
        'short_description': 'Hot-dip galvanised bin in 3 mm sheet steel that stacks inside the next one for storage in summer.',
        'description': 'The bin takes the ash thrown out during the winter heating season and is placed where it can be '
                       'emptied mechanically. Its truncated pyramid shape lets the bins stack inside each other in '
                       'summer. It is emptied with a lifting device using the specially shaped handles, or with a '
                       'forklift.',
        'specifications': {
            'Capacity': '0.27 m³',
            'Weight': '54 kg',
            'Material': '3 mm sheet steel, hot-dip galvanised',
            'Top opening': '700 × 700 mm',
            'Base': '625 × 625 mm',
            'Height': '600 mm',
            'Height with feet and handles': '750 mm',
            'Emptying': 'mechanical',
            'Installation': 'stationary',
        },
    },
    12: {
        'name': 'Park litter bin “Dekorativen”',
        'highlight': '20 – 35 l',
        'short_description': 'Light bin on a metal post with a locking mechanism against accidental tipping and stray animals.',
        'description': 'This park litter bin collects and temporarily holds light waste such as paper, food wrappers '
                       'and leaves. It is a light metal structure of a post and a cylindrical container, which is '
                       'emptied by hand by turning it on its axis.',
        'specifications': {
            'Capacity': '20 – 35 l (nominal)',
            'Emptying': 'by hand, by turning',
            'Safety': 'locking mechanism',
            'Construction': 'metal post and cylindrical container',
            'Finish': 'powder coated or wet painted',
            'Installation': 'set in concrete or bolted on base plates',
        },
        'options': 'Any colour\nVersion with base plates and bolts',
    },
    13: {
        'name': 'Park litter bin “RILA”',
        'highlight': '50 l',
        'short_description': 'Park litter bin with a concrete base, a flat lid with an opening and an inner container with a handle.',
        'description': 'A 50 litre park litter bin based on our metal bin. The flat lid has an opening for easy use, and '
                       'the inner container with a metal handle makes emptying and cleaning easier. It is made for '
                       'parks, gardens and small towns.',
        'specifications': {
            'Usable capacity': '50 l',
            'Base': 'concrete',
            'Lid': 'flat, with opening',
            'Inner container': 'with metal handle',
            'Installation': 'free-standing, can be anchored',
        },
    },
    14: {
        'name': 'Park litter bin “RILA II”',
        'highlight': '85 l',
        'short_description': 'Park litter bin with an ashtray and an 85 l inner container for separate collection of light waste.',
        'description': 'Park litter bin with an ashtray, for collecting and temporarily holding light waste (paper and '
                       'plastics) separately, in line with Implementing Regulation (EU) 2020/2151. It is a light metal '
                       'structure with an outer and an inner body.',
        'specifications': {
            'Inner body capacity': '85 l (nominal)',
            'Dimensions': '890 × 430 × 410 mm',
            'Emptying': 'by hand',
            'Ashtray': 'built in',
            'Finish': 'powder coated or wet painted',
        },
        'standards': 'Implementing Regulation (EU) 2020/2151',
        'options': 'Any colour',
    },
    15: {
        'name': 'Benches and planters',
        'highlight': 'Benches',
        'short_description': 'Benches with wooden slats and powder-coated galvanised steel planters.',
        'description': 'Our park furniture includes benches and metal planters and decorations for streets and parks. '
                       'The frame is powder-coated galvanised steel, and the wooden slat seats are bolted on.',
        'specifications': {
            'Frame': 'galvanised steel',
            'Finish': 'powder coated',
            'Seat': 'wooden slats',
            'Installation': 'anchored into a floor or the ground, or free-standing',
        },
        'options': 'Ground anchoring\nFree-standing model for yards',
    },
}

IMAGE_ALT = {
    1: '4 m³ steel container with flat lids, grey',
    2: '4 m³ steel container with flat lids, red',
    3: '4 m³ steel container with flat lids, black',
    4: '4 m³ steel container — side and front view',
    5: '4 m³ steel container — side view with the flat lids',
    6: '4 m³ steel container — open, view of the inside',
    7: '4 m³ steel container — detail of the lifting trunnions',
    8: '4 m³ steel container with open flat lids in the workshop',
    9: '4 m³ steel container — detail of the support section under the floor',
    10: '110 l metal bin, hot-dip galvanised, with the flat lid closed',
    11: '110 l metal bin with the lid open',
    12: '110 l metal bin — view of the inside',
    13: '110 l metal bin — the floor seen from above',
    14: '110 l metal bin — the lid from above with the RILA-SNM logo',
    15: 'Steel construction waste container — overall view',
    16: 'Steel construction waste container — front view with the sloping wall',
    17: 'Steel construction waste container — view from the other side',
    18: 'Steel construction waste container — inside, with reinforcing sections on the floor',
    19: 'Steel construction waste container — close-up of the floor reinforcing sections',
    20: 'Steel construction waste container — detail of the lifting trunnions',
    21: 'Steel construction waste container — the underside with the supports',
    22: 'Steel construction waste container — detail of the welded reinforced edge',
    23: 'Construction skips stacked inside each other on a delivery truck',
    24: '110 l metal bin — the floor seen from below',
    54: '3D model of a bench with wooden slats and metal legs',
    55: '1100 l “Rakla” mobile container — galvanised body with a green lid',
    56: '1100 l “Rakla” container with a galvanised metal lid',
    57: '“Rakla” container — side view with the lid open',
    58: '“Rakla” container with a green lid — front view',
    77: '“Dekorativen” park litter bins in yellow, blue and green',
    82: 'Bench with wooden slats and a backrest',
    83: 'Benches with and without a backrest, with wooden slats',
    84: '“Green waste” container — two containers stacked inside each other, front view',
    85: 'Green waste container — the side wall with the “Green waste” lettering and the four lifting trunnions',
    86: 'Three green waste containers stacked inside each other — side view with the ventilation holes',
    87: 'Inside the green waste container, with the ventilation holes in the floor',
    88: '1100 l “Bobar” mobile container with a brown domed lid',
    89: '1100 l “Bobar” container with a brown domed lid — front view',
    90: '1100 l “Bobar” container — side view with the lid open and its mechanism',
    91: 'A row of “Bobar” containers in the plant yard',
    92: 'Hot-dip galvanised ash bin with red “Pepel” (ash) lettering',
    93: 'Hot-dip galvanised ash bin with blue “Pepel” (ash) lettering',
    94: 'Two ash bins with red “Pepel” (ash) lettering, front view',
    95: 'Metal recycling bin with a blue lid, for paper waste',
    96: 'Metal recycling bin with a green lid, for glass waste',
    97: 'Metal recycling bin with a yellow lid, for plastic waste',
    98: 'Metal recycling bins in the three colours — front view',
    99: '“Dekorativen” park litter bin on a metal post, green',
    100: '“Dekorativen” park litter bin on a metal post, blue',
    101: '“Dekorativen” park litter bin on a metal post, yellow',
    102: '“Dekorativen” park litter bin on a metal post, graphite',
    103: 'Steel construction waste container, red',
    104: 'Steel construction waste container, blue',
    105: 'Steel construction waste container, green',
    106: '110 l metal bin, hot-dip galvanised, with wheels',
    107: '4 m³ steel container with flat lids, blue',
    108: '4 m³ steel container with flat lids, orange',
    109: '4 m³ steel container with flat lids, green',
    110: '“RILA” park litter bin in yellow with a green lid',
    111: '“RILA” park litter bin in yellow with the green lid open',
    112: '“RILA” park litter bin — the lid with its opening seen from above',
    113: '“RILA II” park litter bins in four colours',
    114: '“RILA II” park litter bin in green',
    115: '“RILA II” park litter bin in blue with a flap opening',
    116: '“RILA II” park litter bin in blue with a white lid',
    117: '“RILA II” park litter bin in graphite with the ashtray on top',
    118: '“RILA II” park litter bin in graphite with the lid open and the ashtray — front view',
    119: '“RILA II” park litter bin in graphite with the lid open — side view',
    120: '4 m³ steel container with 6 flat lids, grey',
    121: '4 m³ steel container with 6 flat lids, red',
    122: '4 m³ steel container with 6 flat lids, black',
    123: '4 m³ steel container with 6 flat lids, green',
    124: '4 m³ steel container with 6 flat lids, blue',
    125: '4 m³ steel container with 6 flat lids, orange',
    126: '4 m³ steel container with 6 flat lids — side view',
    127: '4 m³ steel container with 6 flat lids — rear and side view',
    128: '3D model of a steel construction waste container — view of the inside',
    129: '3D model of a steel container with flat lids',
    130: '3D model of the “RILA II” park litter bin with the ashtray on the lid',
    131: '1100 l “Bobar” mobile container, hot-dip galvanised — overall view',
    132: 'Galvanised “Bobar” container — front and side view with the lid mechanism',
    133: 'Galvanised “Bobar” container — the lever mechanism that opens the lid',
    134: 'Galvanised “Bobar” container — view from the left with the reflective strips',
    135: 'Galvanised “Bobar” container with the domed lid open',
    136: '“Bobar” container — the wheels and supports from below',
    137: '“Bobar” container — detail of a Ø 200 mm swivel wheel',
    138: '“Bobar” container — wheel with brake',
    139: 'Steel construction waste container, black',
    140: 'Steel construction waste container, orange',
    141: 'Steel construction waste container with a PVC cover — side view',
    142: 'Steel construction waste container with a PVC cover — front view',
    143: 'The construction container’s PVC cover, held taut by an elastic rope on the hooks',
}

ERDF = ('co-funded by the European Union through the European Regional Development Fund')

PROJECTS = {
    1: {
        'title': 'Modernisation of the family business RILA-SNM EOOD',
        'programme': 'Programme “Competitiveness and Innovation in Enterprises” 2021–2027',
        'summary': 'We are expanding our production capacity and improving productivity and quality, with less waste '
                   'and a more careful use of raw materials: a step towards the circular economy.',
        'body': 'With this project RILA-SNM EOOD aims to create the technological and production conditions to expand '
                'its production capacity and improve productivity and product quality.\n\n'
                'The project enables a move to the circular economy by increasing the scope for recycling products '
                'after use and by reducing the waste produced and the raw materials used in production.',
    },
    2: {
        'title': 'Improving the production capacity of RILA-SNM EOOD',
        'programme': 'Operational Programme “Innovation and Competitiveness” 2014–2020',
        'summary': 'New machines in the workshop: a sheet and tube laser, a hydraulic press brake and guillotine, a '
                   'press, a tube bender and eight new welders.',
        'body': 'The project aims to increase the company’s production capacity and competitive advantages and to '
                'expand its market position by optimising the production process, cutting production costs, raising '
                'productivity, improving product quality and increasing export potential.\n\n'
                'The project is carried out under procedure BG16RFOP002-2.040 “Improving production capacity in SMEs”. '
                'It covers the supply, installation and commissioning of an electro-hydraulic mandrel tube bender, a '
                'sheet and tube laser cutter, a hydraulic press brake, a hydraulic guillotine shear, a screw compressor, '
                'a hydraulic press and eight three-phase inverter welders.',
        'funding_statement': 'Project No. BG16RFOP002-2.040-1567-C01 Improving the production capacity of RILA-SNM '
                             'EOOD, funded by Operational Programme “Innovation and Competitiveness”, ' + ERDF + '.',
        'documents': {
            'Публична покана': 'Public invitation',
            'Изисквания към офертите': 'Requirements for tenders',
            'Оферта': 'Tender form',
            'Методика за оценка': 'Evaluation method',
            'Декларация по ЗУСЕСИФ': 'Declaration under the ESIF Management Act',
            'Проект на договор': 'Draft contract',
            'Техническа спецификация': 'Technical specification',
        },
    },
    3: {
        'title': 'Support to overcome the economic consequences of the COVID-19 pandemic',
        'programme': 'Operational Programme “Innovation and Competitiveness” 2014–2020',
        'summary': 'Working capital that helped us keep our team and production going through the hardest months of '
                   'the pandemic.',
        'body': 'The project is carried out under procedure BG16RFOP002-2.089 “Support for small enterprises with a '
                'turnover above BGN 500,000 to overcome the economic consequences of the COVID-19 pandemic”. Its aim '
                'is to provide working capital to deal with the effects of the pandemic.',
        'funding_statement': 'Project No. BG16RFOP002-2.089-3021-C01 Support for small enterprises with a turnover '
                             'above BGN 500,000 to overcome the economic consequences of the COVID-19 pandemic for '
                             'RILA-SNM EOOD, funded by Operational Programme “Innovation and Competitiveness”, '
                             + ERDF + '.',
    },
}

NEWS = {
    1: {
        'title': 'We have signed a contract to modernise the company',
        'excerpt': 'RILA-SNM EOOD has signed a grant contract under the “Competitiveness and Innovation in '
                   'Enterprises” Programme 2021–2027.',
        'body': 'On 11.06.2025 RILA-SNM EOOD signed administrative grant contract No. BG16RFPR001-1.004-0275-C01.\n\n'
                'The aim is to expand production capacity, improve productivity and product quality, and move to the '
                'circular economy. The project is worth BGN 193,822.75, with a grant of BGN 145,367.06.',
    },
    2: {
        'title': 'Support for small enterprises to overcome the consequences of COVID-19',
        'excerpt': 'RILA-SNM EOOD is carrying out a working capital project under Operational Programme '
                   '“Innovation and Competitiveness”.',
        'body': 'On 01.11.2021 RILA-SNM EOOD signed administrative grant contract No. BG16RFOP002-2.089-3021-C01.\n\n'
                'The project is worth BGN 50,000, of which BGN 42,500 is EU and BGN 7,500 national co-funding. It runs '
                'from 01.11.2021 to 01.02.2022.',
    },
    3: {
        'title': 'We are starting a project to improve our production capacity',
        'excerpt': 'A grant contract for new machines and more capacity under Operational Programme “Innovation and '
                   'Competitiveness”.',
        'body': 'On 22.12.2020 RILA-SNM EOOD signed administrative grant contract No. BG16RFOP002-2.040-1567-C01.\n\n'
                'The project is worth BGN 404,336.00, with a grant of BGN 283,035.20. The aim is higher productivity, '
                'better quality and greater export potential.',
    },
}


def _fill(model, data):
    for pk, fields in data.items():
        obj = model.objects.filter(pk=pk).first()
        if obj is None:
            continue
        changed = []
        for name, value in fields.items():
            if not getattr(obj, f'{name}_en'):
                setattr(obj, f'{name}_en', value)
                changed.append(f'{name}_en')
        if changed:
            obj.save(update_fields=changed)


def add_english(apps, schema_editor):
    _fill(apps.get_model('catalog', 'Category'), CATEGORIES)
    _fill(apps.get_model('catalog', 'Product'), PRODUCTS)
    _fill(apps.get_model('catalog', 'ProductImage'), {pk: {'alt_text': alt} for pk, alt in IMAGE_ALT.items()})
    _fill(apps.get_model('news', 'News'), NEWS)

    Project = apps.get_model('projects', 'Project')
    for pk, fields in PROJECTS.items():
        fields = dict(fields)
        titles = fields.pop('documents', None)
        project = Project.objects.filter(pk=pk).first()
        if project is None:
            continue
        if titles and not project.documents_en:
            # Same files, English titles.
            fields['documents'] = [{**doc, 'title': titles.get(doc.get('title'), doc.get('title'))}
                                   for doc in project.documents_bg or []]
        _fill(Project, {pk: fields})


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0014_category_body_bg_category_body_en_and_more'),
        ('news', '0003_news_body_bg_news_body_en_news_cover_alt_bg_and_more'),
        ('projects', '0005_project_body_bg_project_body_en_project_client_bg_and_more'),
    ]

    operations = [
        migrations.RunPython(add_english, migrations.RunPython.noop),
    ]

import random
import re
from datetime import date, timedelta
from faker import Faker

fake = Faker('ru_RU')
Faker.seed(42)
random.seed(42)

OUT_SQL = '/tmp/lab4_data.sql'

NUM_TOURISTS   = 300
NUM_GUIDES     = 80
NUM_INVENTORY  = 60
NUM_POINTS     = 30
NUM_ROUTES     = 50
NUM_SUBROUTES  = 120
NUM_TRANSPORT  = 50
NUM_LANDLORDS  = 10
NUM_BOOK       = 200

TOURIST_IDS   = list(range(1, NUM_TOURISTS + 1))
GUIDE_IDS     = list(range(1, NUM_GUIDES + 1))
INVENTORY_IDS = list(range(1, NUM_INVENTORY + 1))
POINT_IDS     = list(range(1, NUM_POINTS + 1))
ROUTE_IDS     = list(range(1, NUM_ROUTES + 1))
TRANSPORT_IDS = list(range(1, NUM_TRANSPORT + 1))
LANDLORD_IDS  = list(range(1, NUM_LANDLORDS + 1))


def fmt(v):
    """Форматирует Python-значение как SQL-литерал."""
    if v is None:
        return 'NULL'
    if isinstance(v, bool):
        return 'TRUE' if v else 'FALSE'
    if isinstance(v, float):
        return f'{v:.2f}'
    if isinstance(v, int):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


def clean_name(s):
    """Оставляем только кириллицу/латиницу и дефис."""
    s = re.sub(r'[^А-Яа-яЁёA-Za-z\-]', '', s)
    return s[:30] if s else fake.first_name()


def russian_passport():
    return f'{random.randint(1000, 9999)} {random.randint(100000, 999999)}'


def russian_phone():
    return f'+7{random.randint(1000000000, 9999999999)}'


def random_date(start_year=2025):
    d = date(start_year, 1, 1) + timedelta(days=random.randint(0, 364))
    return d.isoformat()


out_lines = []


def emit_insert(table, columns, rows, identity=False):
    """Добавляет в out_lines один многострочный INSERT."""
    if not rows:
        return
    overriding = ' OVERRIDING SYSTEM VALUE' if identity else ''
    cols = ', '.join(columns)
    out_lines.append(f'\n-- {table}: {len(rows)} rows')
    out_lines.append(f'INSERT INTO {table} ({cols}){overriding} VALUES')
    value_lines = []
    for row in rows:
        vals = ', '.join(fmt(row[c]) for c in columns)
        value_lines.append(f'  ({vals})')
    out_lines.append(',\n'.join(value_lines) + ';')


# ---------- ГЕНЕРАЦИЯ ДАННЫХ (логика осталась той же) ----------

tourists = []
for i in TOURIST_IDS:
    tourists.append({
        'id': i,
        'last_name':  clean_name(fake.last_name()),
        'first_name': clean_name(fake.first_name()),
        'middle_name': clean_name(fake.middle_name()),
        'gender': random.choice(['M', 'F']),
        'age': random.randint(18, 70),
        'passport_data': russian_passport(),
        'contact_data':  russian_phone(),
        'level_id': random.randint(1, 3),
    })

guides = []
for i in GUIDE_IDS:
    guides.append({
        'id': i,
        'last_name':  clean_name(fake.last_name()),
        'first_name': clean_name(fake.first_name()),
        'middle_name': clean_name(fake.middle_name()),
        'gender': random.choice(['M', 'F']),
        'age': random.randint(22, 65),
        'passport_data': russian_passport(),
        'contact_data':  russian_phone(),
        'level_id': random.randint(1, 3),
    })

inventory = []
for i in INVENTORY_IDS:
    inventory.append({
        'id': i,
        'kind': random.choice(['E', 'T', 'S']),
        'name': fake.word()[:50],
        'weight': round(random.uniform(0.1, 30.0), 2),
        'volume': round(random.uniform(0.1, 100.0), 2),
        'rental_price': round(random.uniform(0.0, 5000.0), 2),
        'type': random.choice(['A', 'B', 'C']),
        'quantity': random.randint(1, 20),
    })

guide_equipment = []
for gid in GUIDE_IDS:
    for inv_id in random.sample(INVENTORY_IDS, k=random.randint(1, 3)):
        guide_equipment.append({'guide_id': gid, 'inventory_id': inv_id})

equipment_rental = []
for tid in TOURIST_IDS:
    chosen = random.sample(INVENTORY_IDS, k=random.randint(1, 2))
    for inv_id in chosen:
        equipment_rental.append({
            'tourist_id': tid,
            'inventory_id': inv_id,
            'quantity': random.randint(1, 2),
            'issue_date': random_date(),
        })

seasons_data = [
    (1, 'Winter1', '2024-12-01', '2025-02-28'),
    (2, 'Spring',  '2025-03-01', '2025-05-31'),
    (3, 'Summer',  '2025-06-01', '2025-08-31'),
    (4, 'Autumn',  '2025-09-01', '2025-11-30'),
    (5, 'Winter2', '2025-12-01', '2026-02-28'),
]
seasons = [
    {'id': i, 'name': n, 'start_date': s, 'end_date': e}
    for i, n, s, e in seasons_data
]
SEASON_IDS = [s['id'] for s in seasons]

route_points = []
for i in POINT_IDS:
    route_points.append({
        'id': i,
        'name': 'Перевал Фролова' if i == 1 else f'Точка {i}',
        'latitude':  round(random.uniform(40.0, 60.0), 5),
        'longitude': round(random.uniform(30.0, 100.0), 5),
        'short_description': fake.sentence(nb_words=8),
    })

point_season = []
accessibilities = ['easy', 'medium', 'hard', 'closed']
for pid in POINT_IDS:
    for sid in SEASON_IDS:
        point_season.append({
            'point_id': pid,
            'season_id': sid,
            'accessibility': random.choice(accessibilities),
            'rest_possible': random.choice([True, False]),
            'scenic_rating': random.randint(1, 10),
        })

routes = []
for i in ROUTE_IDS:
    routes.append({
        'id': i,
        'name': fake.sentence(nb_words=3)[:100],
        'description': fake.text(max_nb_chars=200),
        'level_id': random.randint(1, 3),
    })

pairs = []
base_pairs = [(1, 2), (2, 3), (3, 1), (1, 3), (3, 2), (2, 1), (1, 4), (4, 1)]
for p in base_pairs:
    if p[0] != p[1] and p not in pairs:
        pairs.append(p)
while len(pairs) < NUM_SUBROUTES:
    a = random.randint(1, NUM_POINTS)
    c = random.randint(1, NUM_POINTS)
    if a != c and (a, c) not in pairs:
        pairs.append((a, c))

subroutes = []
for idx, (start, end) in enumerate(pairs[:NUM_SUBROUTES], start=1):
    subroutes.append({
        'subroute_id': idx,
        'start_point_id': start,
        'end_point_id': end,
        'length': round(random.uniform(0.5, 9.99), 2),
    })

all_subroute_ids = [r['subroute_id'] for r in subroutes]
subroutes_with_point_1 = [
    r['subroute_id'] for r in subroutes
    if r['start_point_id'] == 1 or r['end_point_id'] == 1
]

route_subroute = []
for rid in ROUTE_IDS:
    chosen = [random.choice(subroutes_with_point_1)]
    while len(chosen) < 3:
        sub_id = random.choice(all_subroute_ids)
        if sub_id not in chosen:
            chosen.append(sub_id)
    for pos, sub_id in enumerate(chosen, start=1):
        route_subroute.append({
            'route_id': rid,
            'position': pos,
            'subroute_id': sub_id,
        })

subroute_season = []
for sr in subroutes:
    for sid in random.sample(SEASON_IDS, k=2):
        subroute_season.append({
            'subroute_id': sr['subroute_id'],
            'season_id': sid,
            'scenic_rating': random.randint(1, 10),
            'extremity_rating': random.randint(1, 10),
        })

transport = []
for i in TRANSPORT_IDS:
    transport.append({
        'id': i,
        'kind': random.choice(['B', 'C', 'S']),
        'name': fake.word()[:50],
        'passenger_capacity': random.randint(1, 50),
        'luggage_capacity':   random.randint(1, 100),
        'quantity': random.randint(1, 10),
    })

landlords = []
for i in LANDLORD_IDS:
    name = (fake.last_name() + ' ' + fake.last_name())[:100]
    landlords.append({
        'id': i,
        'name': clean_name(name).replace('-', ' '),
        'contact_number': russian_phone(),
        'type': random.choice(['individual', 'company']),
    })

own_transport = []
rented_transport = []
for tr_id in TRANSPORT_IDS:
    if random.random() < 0.5:
        own_transport.append({
            'transport_id': tr_id,
            'transport_cost':   round(random.uniform(100000, 5000000), 2),
            'maintenance_cost': round(random.uniform(0, 500000), 2),
            'purchase_date': random_date(2020),
        })
    else:
        rented_transport.append({
            'transport_id': tr_id,
            'landlord_id': random.choice(LANDLORD_IDS),
            'rent_price_per_day': round(random.uniform(1000, 50000), 2),
        })

guide_transport = []
for gid in GUIDE_IDS:
    for tr_id in random.sample(TRANSPORT_IDS, k=random.randint(1, 2)):
        guide_transport.append({'guide_id': gid, 'transport_id': tr_id})

subroute_transport = []
for sr in subroutes:
    for tr_id in random.sample(TRANSPORT_IDS, k=random.randint(1, 2)):
        subroute_transport.append({
            'subroute_id': sr['subroute_id'],
            'transport_id': tr_id,
        })

route_levels = {r['id']: r['level_id'] for r in routes}

book, book_tourist, book_guide = [], [], []
book_route, book_transport, book_inventory = [], [], []

for bid in range(1, NUM_BOOK + 1):
    start = date(2025, 1, 1) + timedelta(days=random.randint(0, 300))
    end = start + timedelta(days=random.randint(1, 14))
    book.append({
        'id': bid,
        'start_date': start.isoformat(),
        'end_date': end.isoformat(),
        'state': random.choice(['N', 'A', 'F']),
    })

    rid = random.choice(ROUTE_IDS)
    book_route.append({'trip_id': bid, 'route_id': rid})

    for tid in random.sample(TOURIST_IDS, k=random.randint(1, 5)):
        book_tourist.append({'trip_id': bid, 'tourist_id': tid})

    guide_count = 2 if route_levels[rid] == 3 else random.randint(1, 2)
    for gid in random.sample(GUIDE_IDS, k=guide_count):
        book_guide.append({'trip_id': bid, 'guide_id': gid})

    if random.random() < 0.5:
        book_transport.append({
            'trip_id': bid,
            'transport_id': random.choice(TRANSPORT_IDS),
        })

    if random.random() < 0.5:
        for inv_id in random.sample(INVENTORY_IDS, k=random.randint(1, 2)):
            book_inventory.append({
                'trip_id': bid,
                'inventory_id': inv_id,
                'quantity': random.randint(1, 3),
            })

for offset, bid in enumerate(range(NUM_BOOK + 1, NUM_BOOK + 21)):
    start = date(2025, 12, 1) + timedelta(days=offset % 25)
    end = start + timedelta(days=random.randint(3, 10))
    book.append({'id': bid, 'start_date': start.isoformat(),
                 'end_date': end.isoformat(), 'state': 'N'})
    rid = random.choice(ROUTE_IDS)
    book_route.append({'trip_id': bid, 'route_id': rid})
    for tid in random.sample(TOURIST_IDS, k=random.randint(1, 4)):
        book_tourist.append({'trip_id': bid, 'tourist_id': tid})
    for gid in random.sample(GUIDE_IDS, k=2 if route_levels[rid] == 3 else 1):
        book_guide.append({'trip_id': bid, 'guide_id': gid})


# ---------- СБОРКА SQL ----------

out_lines.append('-- Generated by gen.py. Do not edit by hand.')
out_lines.append('BEGIN;')

emit_insert('tourists',
            ['id', 'last_name', 'first_name', 'middle_name',
             'gender', 'age', 'passport_data', 'contact_data', 'level_id'],
            tourists, identity=True)
emit_insert('guides',
            ['id', 'last_name', 'first_name', 'middle_name',
             'gender', 'age', 'passport_data', 'contact_data', 'level_id'],
            guides, identity=True)
emit_insert('inventory',
            ['id', 'kind', 'name', 'weight', 'volume',
             'rental_price', 'type', 'quantity'],
            inventory, identity=True)
emit_insert('guide_equipment', ['guide_id', 'inventory_id'], guide_equipment)
emit_insert('equipment_rental',
            ['tourist_id', 'inventory_id', 'quantity', 'issue_date'],
            equipment_rental)
emit_insert('seasons',
            ['id', 'name', 'start_date', 'end_date'],
            seasons, identity=True)
emit_insert('route_points',
            ['id', 'name', 'latitude', 'longitude', 'short_description'],
            route_points, identity=True)
emit_insert('point_season',
            ['point_id', 'season_id', 'accessibility', 'rest_possible', 'scenic_rating'],
            point_season)
emit_insert('routes',
            ['id', 'name', 'description', 'level_id'],
            routes, identity=True)
emit_insert('subroutes',
            ['subroute_id', 'start_point_id', 'end_point_id', 'length'],
            subroutes, identity=True)
emit_insert('route_subroute',
            ['route_id', 'position', 'subroute_id'],
            route_subroute)
emit_insert('subroute_season',
            ['subroute_id', 'season_id', 'scenic_rating', 'extremity_rating'],
            subroute_season)
emit_insert('transport',
            ['id', 'kind', 'name', 'passenger_capacity', 'luggage_capacity', 'quantity'],
            transport, identity=True)
emit_insert('landlords',
            ['id', 'name', 'contact_number', 'type'],
            landlords, identity=True)
emit_insert('own_transport',
            ['transport_id', 'transport_cost', 'maintenance_cost', 'purchase_date'],
            own_transport)
emit_insert('rented_transport',
            ['transport_id', 'landlord_id', 'rent_price_per_day'],
            rented_transport)
emit_insert('guide_transport', ['guide_id', 'transport_id'], guide_transport)
emit_insert('subroute_transport',
            ['subroute_id', 'transport_id'],
            subroute_transport)
emit_insert('book', ['id', 'start_date', 'end_date', 'state'], book, identity=True)
emit_insert('book_tourist', ['trip_id', 'tourist_id'], book_tourist)
emit_insert('book_guide', ['trip_id', 'guide_id'], book_guide)
emit_insert('book_route', ['trip_id', 'route_id'], book_route)
emit_insert('book_transport', ['trip_id', 'transport_id'], book_transport)
emit_insert('book_inventory',
            ['trip_id', 'inventory_id', 'quantity'], book_inventory)


# ---------- СБРОС ПОСЛЕДОВАТЕЛЬНОСТЕЙ ----------

IDENTITY_TABLES = [
    ('tourists',     'id'),
    ('guides',       'id'),
    ('inventory',    'id'),
    ('seasons',      'id'),
    ('route_points', 'id'),
    ('routes',       'id'),
    ('subroutes',    'subroute_id'),
    ('transport',    'id'),
    ('landlords',    'id'),
    ('book',         'id'),
]

out_lines.append('\n-- Reset identity sequences after explicit IDs')
for tbl, col in IDENTITY_TABLES:
    out_lines.append(
        f"SELECT setval(pg_get_serial_sequence('{tbl}', '{col}'), "
        f"GREATEST(COALESCE((SELECT MAX({col}) FROM {tbl}), 1), 1), TRUE);"
    )

out_lines.append('\nCOMMIT;')

with open(OUT_SQL, 'w', encoding='utf-8') as f:
    f.write('\n'.join(out_lines) + '\n')

print(f'SQL written to {OUT_SQL}')

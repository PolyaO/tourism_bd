import csv
import random
import re
from datetime import date, timedelta
from faker import Faker

fake = Faker('ru_RU')
Faker.seed(42)
random.seed(42)

OUT_DIR = '/tmp'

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


def write_csv(name, fieldnames, rows):
    path = f'{OUT_DIR}/lab4_{name}.csv'
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f'{path}: {len(rows)} rows')


def b(v):
    return 'true' if v else 'false'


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


# 1. Туристы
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
write_csv('tourists',
          ['id', 'last_name', 'first_name', 'middle_name',
           'gender', 'age', 'passport_data', 'contact_data', 'level_id'],
          tourists)

# 2. Гиды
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
write_csv('guides',
          ['id', 'last_name', 'first_name', 'middle_name',
           'gender', 'age', 'passport_data', 'contact_data', 'level_id'],
          guides)

# 3. Инвентарь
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
write_csv('inventory',
          ['id', 'kind', 'name', 'weight', 'volume',
           'rental_price', 'type', 'quantity'],
          inventory)

# 4. Гид -> инвентарь
guide_equipment = []
for gid in GUIDE_IDS:
    for inv_id in random.sample(INVENTORY_IDS, k=random.randint(1, 3)):
        guide_equipment.append({'guide_id': gid, 'inventory_id': inv_id})
write_csv('guide_equipment', ['guide_id', 'inventory_id'], guide_equipment)

# 5. Турист арендует инвентарь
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
write_csv('equipment_rental',
          ['tourist_id', 'inventory_id', 'quantity', 'issue_date'],
          equipment_rental)

# 6. Сезоны — 5 штук, зима разделена на 2 года, name совпадает с CHECK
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
write_csv('seasons', ['id', 'name', 'start_date', 'end_date'], seasons)

# 7. Точки маршрута. id=1 — «Перевал Фролова»
route_points = []
for i in POINT_IDS:
    route_points.append({
        'id': i,
        'name': 'Перевал Фролова' if i == 1 else f'Точка {i}',
        'latitude':  round(random.uniform(40.0, 60.0), 5),
        'longitude': round(random.uniform(30.0, 100.0), 5),
        'short_description': fake.sentence(nb_words=8),
    })
write_csv('route_points',
          ['id', 'name', 'latitude', 'longitude', 'short_description'],
          route_points)

# 8. Точка-сезон
point_season = []
accessibilities = ['easy', 'medium', 'hard', 'closed']
for pid in POINT_IDS:
    for sid in SEASON_IDS:
        point_season.append({
            'point_id': pid,
            'season_id': sid,
            'accessibility': random.choice(accessibilities),
            'rest_possible': b(random.choice([True, False])),
            'scenic_rating': random.randint(1, 10),
        })
write_csv('point_season',
          ['point_id', 'season_id', 'accessibility', 'rest_possible', 'scenic_rating'],
          point_season)

# 9. Маршруты
routes = []
for i in ROUTE_IDS:
    routes.append({
        'id': i,
        'name': fake.sentence(nb_words=3)[:100],
        'description': fake.text(max_nb_chars=200),
        'level_id': random.randint(1, 3),
    })
write_csv('routes', ['id', 'name', 'description', 'level_id'], routes)

# 10. Подмаршруты. Гарантируем пары с точкой 1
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
write_csv('subroutes',
          ['subroute_id', 'start_point_id', 'end_point_id', 'length'],
          subroutes)

all_subroute_ids = [r['subroute_id'] for r in subroutes]
subroutes_with_point_1 = [
    r['subroute_id'] for r in subroutes
    if r['start_point_id'] == 1 or r['end_point_id'] == 1
]

# 11. Маршрут -> подмаршруты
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
write_csv('route_subroute',
          ['route_id', 'position', 'subroute_id'],
          route_subroute)

# 12. Подмаршрут-сезон
subroute_season = []
for sr in subroutes:
    for sid in random.sample(SEASON_IDS, k=2):
        subroute_season.append({
            'subroute_id': sr['subroute_id'],
            'season_id': sid,
            'scenic_rating': random.randint(1, 10),
            'extremity_rating': random.randint(1, 10),
        })
write_csv('subroute_season',
          ['subroute_id', 'season_id', 'scenic_rating', 'extremity_rating'],
          subroute_season)

# 13. Транспорт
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
write_csv('transport',
          ['id', 'kind', 'name', 'passenger_capacity', 'luggage_capacity', 'quantity'],
          transport)

# 14. Арендодатели: имя только из букв и пробелов
landlords = []
for i in LANDLORD_IDS:
    name = (fake.last_name() + ' ' + fake.last_name())[:100]
    landlords.append({
        'id': i,
        'name': clean_name(name).replace('-', ' '),
        'contact_number': russian_phone(),
        'type': random.choice(['individual', 'company']),
    })
write_csv('landlords',
          ['id', 'name', 'contact_number', 'type'],
          landlords)

# 15. Собственный / арендованный транспорт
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
write_csv('own_transport',
          ['transport_id', 'transport_cost', 'maintenance_cost', 'purchase_date'],
          own_transport)
write_csv('rented_transport',
          ['transport_id', 'landlord_id', 'rent_price_per_day'],
          rented_transport)

# 16. Гид -> транспорт
guide_transport = []
for gid in GUIDE_IDS:
    for tr_id in random.sample(TRANSPORT_IDS, k=random.randint(1, 2)):
        guide_transport.append({'guide_id': gid, 'transport_id': tr_id})
write_csv('guide_transport', ['guide_id', 'transport_id'], guide_transport)

# 17. Подмаршрут -> транспорт
subroute_transport = []
for sr in subroutes:
    for tr_id in random.sample(TRANSPORT_IDS, k=random.randint(1, 2)):
        subroute_transport.append({
            'subroute_id': sr['subroute_id'],
            'transport_id': tr_id,
        })
write_csv('subroute_transport',
          ['subroute_id', 'transport_id'],
          subroute_transport)

# 18. Походы и связи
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
# дополнительные походы в Winter2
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

write_csv('book', ['id', 'start_date', 'end_date', 'state'], book)
write_csv('book_tourist', ['trip_id', 'tourist_id'], book_tourist)
write_csv('book_guide', ['trip_id', 'guide_id'], book_guide)
write_csv('book_route', ['trip_id', 'route_id'], book_route)
write_csv('book_transport', ['trip_id', 'transport_id'], book_transport)
write_csv('book_inventory', ['trip_id', 'inventory_id', 'quantity'], book_inventory)

print('Генерация завершена.')

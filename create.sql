BEGIN;

CREATE TYPE accessibility_level AS ENUM ('easy', 'medium', 'hard', 'closed');
CREATE TYPE landlord_type       AS ENUM ('individual', 'company');

-- Уровни: только новичок / средний / опытный
CREATE TABLE levels (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    level_value INTEGER NOT NULL UNIQUE CHECK (level_value IN (1, 2, 3)),
    name        VARCHAR(20) NOT NULL UNIQUE CHECK (name IN ('новичок', 'средний', 'опытный')),
    description TEXT
);

-- Туристы
CREATE TABLE tourists (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    last_name     VARCHAR(30) NOT NULL
        CHECK (last_name ~ '^[А-Яа-яЁёA-Za-z]+(-[А-Яа-яЁёA-Za-z]+)?$'),
    first_name    VARCHAR(30) NOT NULL
        CHECK (first_name ~ '^[А-Яа-яЁёA-Za-z]+(-[А-Яа-яЁёA-Za-z]+)?$'),
    middle_name   VARCHAR(30)
        CHECK (middle_name ~ '^[А-Яа-яЁёA-Za-z]+(-[А-Яа-яЁёA-Za-z]+)?$'),
    gender        CHAR(1) CHECK (gender IN ('M', 'F')),
    age           SMALLINT CHECK (age >= 0),
    passport_data TEXT NOT NULL CHECK (passport_data ~ '^\d{4}\s?\d{6}$'),
    contact_data  TEXT NOT NULL CHECK (contact_data ~ '^\+7\d{10}$'),
    level_id      BIGINT NOT NULL DEFAULT 1 REFERENCES levels(id)
);

-- Гиды
CREATE TABLE guides (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    last_name     VARCHAR(30) NOT NULL
        CHECK (last_name ~ '^[А-Яа-яЁёA-Za-z]+(-[А-Яа-яЁёA-Za-z]+)?$'),
    first_name    VARCHAR(30) NOT NULL
        CHECK (first_name ~ '^[А-Яа-яЁёA-Za-z]+(-[А-Яа-яЁёA-Za-z]+)?$'),
    middle_name   VARCHAR(30)
        CHECK (middle_name ~ '^[А-Яа-яЁёA-Za-z]+(-[А-Яа-яЁёA-Za-z]+)?$'),
    gender        CHAR(1) CHECK (gender IN ('M', 'F')),
    age           SMALLINT CHECK (age >= 0),
    passport_data TEXT NOT NULL CHECK (passport_data ~ '^\d{4}\s?\d{6}$'),
    contact_data  TEXT NOT NULL CHECK (contact_data ~ '^\+7\d{10}$'),
    level_id      BIGINT NOT NULL DEFAULT 1 REFERENCES levels(id)
);

-- Инвентарь
CREATE TABLE inventory (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    kind CHAR(1),
    name VARCHAR(50) NOT NULL,
    weight NUMERIC(6,2),
    volume NUMERIC(6,2),
    rental_price NUMERIC(9,2),
    type CHAR(1),
    quantity SMALLINT NOT NULL DEFAULT 0 CHECK (quantity >= 0)
);

CREATE TABLE guide_equipment (
    guide_id     BIGINT NOT NULL REFERENCES guides(id)    ON DELETE CASCADE,
    inventory_id BIGINT NOT NULL REFERENCES inventory(id) ON DELETE CASCADE,
    PRIMARY KEY (guide_id, inventory_id)
);

CREATE TABLE equipment_rental (
    tourist_id   BIGINT NOT NULL REFERENCES tourists(id)  ON DELETE CASCADE,
    inventory_id BIGINT NOT NULL REFERENCES inventory(id) ON DELETE CASCADE,
    quantity     INTEGER NOT NULL CHECK (quantity > 0),
    issue_date   DATE NOT NULL,
    PRIMARY KEY (tourist_id, inventory_id)
);

-- Сезоны: name — естественный ключ, значения ограничены
CREATE TABLE seasons (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(20) NOT NULL UNIQUE
        CHECK (name IN ('Winter1', 'Winter2', 'Spring', 'Summer', 'Autumn')),
    start_date DATE NOT NULL,
    end_date   DATE NOT NULL,
    CHECK (start_date <= end_date)
);

-- Точки
CREATE TABLE route_points (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(30) NOT NULL,
    latitude  NUMERIC(8,5),
    longitude NUMERIC(8,5),
    short_description TEXT
);

-- Точка-сезон (живописность определяется парой)
CREATE TABLE point_season (
    point_id      BIGINT NOT NULL REFERENCES route_points(id) ON DELETE CASCADE,
    season_id     BIGINT NOT NULL REFERENCES seasons(id)      ON DELETE CASCADE,
    accessibility accessibility_level NOT NULL,
    rest_possible BOOLEAN NOT NULL DEFAULT FALSE,
    scenic_rating INTEGER,
    PRIMARY KEY (point_id, season_id)
);

-- Маршруты
CREATE TABLE routes (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    level_id BIGINT NOT NULL REFERENCES levels(id)
);

-- Подмаршруты (суррогатный id + UNIQUE на пару точек)
CREATE TABLE subroutes (
    subroute_id    BIGSERIAL PRIMARY KEY,
    start_point_id BIGINT NOT NULL REFERENCES route_points(id),
    end_point_id   BIGINT NOT NULL REFERENCES route_points(id),
    length NUMERIC(3,2) NOT NULL CHECK (length > 0),
    CHECK (start_point_id <> end_point_id),
    UNIQUE (start_point_id, end_point_id)
);

-- Один подмаршрут может входить в маршрут несколько раз → уникальность по (route_id, position)
CREATE TABLE route_subroute (
    route_id    BIGINT  NOT NULL REFERENCES routes(id) ON DELETE CASCADE,
    position    INTEGER NOT NULL CHECK (position > 0),
    subroute_id BIGINT  NOT NULL REFERENCES subroutes(subroute_id) ON DELETE CASCADE,
    PRIMARY KEY (route_id, position)
);

CREATE TABLE subroute_season (
    subroute_id      BIGINT NOT NULL REFERENCES subroutes(subroute_id) ON DELETE CASCADE,
    season_id        BIGINT NOT NULL REFERENCES seasons(id)            ON DELETE CASCADE,
    scenic_rating    INTEGER,
    extremity_rating INTEGER,
    PRIMARY KEY (subroute_id, season_id)
);

-- Транспорт
CREATE TABLE transport (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    kind CHAR(1),
    name VARCHAR(50) NOT NULL,
    passenger_capacity SMALLINT,
    luggage_capacity   SMALLINT,
    quantity SMALLINT NOT NULL DEFAULT 0 CHECK (quantity >= 0)
);

-- Арендодатели: имя только из букв и пробелов
CREATE TABLE landlords (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL
        CHECK (name ~ '^[А-Яа-яЁёA-Za-z ]+$'),
    contact_number VARCHAR(20)
        CHECK (contact_number ~ '^\+7\d{10}$'),
    type landlord_type NOT NULL
);

CREATE TABLE own_transport (
    transport_id     BIGINT PRIMARY KEY REFERENCES transport(id) ON DELETE CASCADE,
    transport_cost   NUMERIC(12,2),
    maintenance_cost NUMERIC(10,2),
    purchase_date    DATE
);

CREATE TABLE rented_transport (
    transport_id       BIGINT PRIMARY KEY REFERENCES transport(id) ON DELETE CASCADE,
    landlord_id        BIGINT NOT NULL REFERENCES landlords(id),
    rent_price_per_day NUMERIC(9,2)
);

CREATE TABLE guide_transport (
    guide_id     BIGINT NOT NULL REFERENCES guides(id)    ON DELETE CASCADE,
    transport_id BIGINT NOT NULL REFERENCES transport(id) ON DELETE CASCADE,
    PRIMARY KEY (guide_id, transport_id)
);

CREATE TABLE subroute_transport (
    subroute_id  BIGINT NOT NULL REFERENCES subroutes(subroute_id) ON DELETE CASCADE,
    transport_id BIGINT NOT NULL REFERENCES transport(id)          ON DELETE CASCADE,
    PRIMARY KEY (subroute_id, transport_id)
);

-- Походы
CREATE TABLE book (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    start_date DATE NOT NULL,
    end_date   DATE NOT NULL,
    state CHAR(1),
    CHECK (start_date <= end_date)
);

CREATE TABLE book_tourist (
    trip_id    BIGINT NOT NULL REFERENCES book(id)     ON DELETE CASCADE,
    tourist_id BIGINT NOT NULL REFERENCES tourists(id) ON DELETE CASCADE,
    PRIMARY KEY (trip_id, tourist_id)
);

CREATE TABLE book_guide (
    trip_id  BIGINT NOT NULL REFERENCES book(id)   ON DELETE CASCADE,
    guide_id BIGINT NOT NULL REFERENCES guides(id) ON DELETE CASCADE,
    PRIMARY KEY (trip_id, guide_id)
);

CREATE TABLE book_route (
    trip_id  BIGINT NOT NULL REFERENCES book(id)   ON DELETE CASCADE,
    route_id BIGINT NOT NULL REFERENCES routes(id) ON DELETE CASCADE,
    PRIMARY KEY (trip_id, route_id)
);

CREATE TABLE book_transport (
    trip_id      BIGINT NOT NULL REFERENCES book(id)      ON DELETE CASCADE,
    transport_id BIGINT NOT NULL REFERENCES transport(id) ON DELETE CASCADE,
    PRIMARY KEY (trip_id, transport_id)
);

CREATE TABLE book_inventory (
    trip_id      BIGINT  NOT NULL REFERENCES book(id)      ON DELETE CASCADE,
    inventory_id BIGINT  NOT NULL REFERENCES inventory(id) ON DELETE CASCADE,
    quantity     INTEGER NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (trip_id, inventory_id)
);

COMMIT;

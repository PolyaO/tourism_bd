-- ============================================================
-- 1. Проверка: все таблицы существуют и заполнены
-- ============================================================
\echo '=== [1] Количество строк в таблицах ==='

SELECT table_name,
       (xpath('/row/cnt/text()',
              query_to_xml(format('SELECT count(*) AS cnt FROM %I.%I',
                                  table_schema, table_name),
                           false, true, '')))[1]::text::int AS row_count
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_type   = 'BASE TABLE'
ORDER BY table_name;

-- ============================================================
-- 2. Проверка ограничений и инвариантов (ожидаем 0 везде)
-- ============================================================
\echo '=== [2] Проверки целостности (должны вернуть 0) ==='

-- 2.1 уровни вне диапазона 1..3
SELECT 'levels out of range' AS check_name,
       count(*) AS bad_rows
FROM levels
WHERE level_value NOT IN (1, 2, 3)
   OR name NOT IN ('новичок', 'средний', 'опытный');

-- 2.2 сезоны: недопустимые имена
SELECT 'seasons bad names' AS check_name,
       count(*) AS bad_rows
FROM seasons
WHERE name NOT IN ('Winter1', 'Winter2', 'Spring', 'Summer', 'Autumn');

-- 2.3 подмаршруты с одинаковым началом и концом
SELECT 'subroutes same start/end' AS check_name,
       count(*) AS bad_rows
FROM subroutes
WHERE start_point_id = end_point_id;

-- 2.4 транспорт одновременно и собственный, и арендованный
SELECT 'transport both own and rented' AS check_name,
       count(*) AS bad_rows
FROM own_transport ot
JOIN rented_transport rt USING (transport_id);

-- 2.5 у маршрутов нет точки «Перевал Фролова»
WITH frolov AS (
    SELECT id FROM route_points WHERE name = 'Перевал Фролова'
)
SELECT 'routes without Frolov pass' AS check_name,
       count(*) AS bad_rows
FROM routes r
WHERE NOT EXISTS (
    SELECT 1
    FROM route_subroute rs
    JOIN subroutes sr ON sr.subroute_id = rs.subroute_id
    JOIN frolov f ON f.id IN (sr.start_point_id, sr.end_point_id)
    WHERE rs.route_id = r.id
);

-- 2.6 «экстремальные» маршруты (уровень 3) с < 2 гидами в походе
-- (это бизнес-правило, при генерации мы его соблюдали,
--  но триггерами не закрепляли — здесь просто проверяем данные)
SELECT 'extreme trips with <2 guides' AS check_name,
       count(*) AS bad_rows
FROM book b
JOIN book_route br ON br.trip_id = b.id
JOIN routes r      ON r.id = br.route_id
WHERE r.level_id = 3
  AND (SELECT count(*) FROM book_guide bg WHERE bg.trip_id = b.id) < 2;

-- ============================================================
-- 3. Отчёт: зимние походы, сортировка по длине и сложности
-- ============================================================
\echo '=== [3] Зимние походы ==='
-- «Зимний поход» = поход, интервал дат которого пересекается
-- с сезоном Winter1 или Winter2.
-- Длина маршрута = сумма длин всех подмаршрутов,
--   входящих в маршрут похода (по позициям; повтор подмаршрута
--   в маршруте учитывается столько раз, сколько входит).
-- Сложность:
--   * route_level — уровень маршрута (1 новичок / 2 средний / 3 опытный)
--   * avg_extremity — средняя экстремальность подмаршрутов в зимних сезонах
--   * max_extremity — максимальная экстремальность
-- Сортировка: длина ↓, затем средняя экстремальность ↓, затем уровень ↓.

WITH winter_seasons AS (
    SELECT id, name, start_date, end_date
    FROM seasons
    WHERE name IN ('Winter1', 'Winter2')
),
winter_trips AS (
    -- поход пересекается хотя бы с одним зимним сезоном
    SELECT b.id AS trip_id,
           b.start_date,
           b.end_date,
           b.state,
           ws.name AS season_name
    FROM book b
    JOIN winter_seasons ws
      ON b.start_date <= ws.end_date
     AND b.end_date   >= ws.start_date
),
route_length AS (
    -- сумма длин подмаршрутов маршрута
    SELECT rs.route_id,
           SUM(sr.length) AS total_length,
           COUNT(*)       AS subroute_positions
    FROM route_subroute rs
    JOIN subroutes sr ON sr.subroute_id = rs.subroute_id
    GROUP BY rs.route_id
),
route_winter_extremity AS (
    -- экстремальность подмаршрутов маршрута в зимних сезонах
    SELECT rs.route_id,
           AVG(ss.extremity_rating) AS avg_extremity,
           MAX(ss.extremity_rating) AS max_extremity
    FROM route_subroute rs
    JOIN subroute_season ss ON ss.subroute_id = rs.subroute_id
    JOIN winter_seasons  ws ON ws.id          = ss.season_id
    GROUP BY rs.route_id
)
SELECT wt.trip_id,
       wt.season_name,
       wt.start_date,
       wt.end_date,
       wt.state,
       r.name                                              AS route_name,
       l.name                                              AS route_level,
       rl.total_length,
       rl.subroute_positions,
       round(rwe.avg_extremity::numeric, 2)                AS avg_extremity,
       rwe.max_extremity,
       (SELECT count(*) FROM book_guide   bg WHERE bg.trip_id = wt.trip_id) AS guides,
       (SELECT count(*) FROM book_tourist bt WHERE bt.trip_id = wt.trip_id) AS tourists
FROM winter_trips wt
JOIN book_route br ON br.trip_id = wt.trip_id
JOIN routes     r  ON r.id       = br.route_id
JOIN levels     l  ON l.id       = r.level_id
LEFT JOIN route_length          rl  ON rl.route_id  = r.id
LEFT JOIN route_winter_extremity rwe ON rwe.route_id = r.id
ORDER BY rl.total_length   DESC NULLS LAST,
         rwe.avg_extremity DESC NULLS LAST,
         l.level_value     DESC,
         wt.trip_id;

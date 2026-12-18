-- Справочник уровней.
INSERT INTO levels (id, level_value, name, description)
OVERRIDING SYSTEM VALUE
VALUES
    (1, 1, 'новичок',  'Начальный уровень подготовки'),
    (2, 2, 'средний',  'Средний уровень подготовки'),
    (3, 3, 'опытный',  'Опытный участник / гид');

SELECT setval(
    pg_get_serial_sequence('levels', 'id'),
    GREATEST(COALESCE((SELECT MAX(id) FROM levels), 1), 1),
    TRUE
);

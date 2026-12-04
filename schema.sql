CREATE TABLE IF NOT EXISTS grants (
    id SERIAL PRIMARY KEY,
    name VARCHAR(300) NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    direction VARCHAR(150) NOT NULL,
    amount NUMERIC(14,2) NOT NULL CHECK (amount > 0),
    date_start DATE NOT NULL,
    date_end DATE NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    CHECK (date_end >= date_start)
);

CREATE TABLE IF NOT EXISTS researchers (
    id SERIAL PRIMARY KEY,
    fio VARCHAR(250) NOT NULL,
    specialty VARCHAR(150) NOT NULL,
    degree VARCHAR(150) NOT NULL DEFAULT '',
    achievements TEXT NOT NULL DEFAULT '',
    email VARCHAR(254) NOT NULL UNIQUE,
    password VARCHAR(64) NOT NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'Исследователь'
        CHECK (role IN ('Исследователь', 'Администратор'))
);

CREATE TABLE IF NOT EXISTS applications (
    id SERIAL PRIMARY KEY,
    researcher_id INTEGER NOT NULL REFERENCES researchers(id) ON DELETE RESTRICT,
    grant_id INTEGER NOT NULL REFERENCES grants(id) ON DELETE RESTRICT,
    status VARCHAR(30) NOT NULL DEFAULT 'На рассмотрении'
        CHECK (status IN ('На рассмотрении', 'Одобрена', 'Отклонена')),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (researcher_id, grant_id)
);

INSERT INTO grants(name,description,direction,amount,date_start,date_end,active)
SELECT 'Исследование биоразнообразия Астраханской области',
       'Изучение состояния и сохранения биоразнообразия региона.', 'Биология',
       450000, '2026-09-01', '2027-08-31', TRUE
WHERE NOT EXISTS (SELECT 1 FROM grants WHERE id=1);
INSERT INTO grants(name,description,direction,amount,date_start,date_end,active)
SELECT 'Разработка информационной системы для научных исследований',
       'Создание программных средств для хранения и анализа научных данных.',
       'Информационные технологии', 700000, '2026-10-01', '2027-09-30', TRUE
WHERE NOT EXISTS (SELECT 1 FROM grants WHERE id=2);
INSERT INTO grants(name,description,direction,amount,date_start,date_end,active)
SELECT 'Историческое наследие Нижнего Поволжья',
       'Исследование исторических источников и культурного наследия региона.',
       'История', 300000, '2026-06-01', '2027-05-31', FALSE
WHERE NOT EXISTS (SELECT 1 FROM grants WHERE id=3);

INSERT INTO researchers(fio,specialty,degree,achievements,email,password,role)
SELECT 'Администратор','Администрирование','','','admin@grant.ru',
       '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'Администратор'
WHERE NOT EXISTS (SELECT 1 FROM researchers WHERE email='admin@grant.ru');

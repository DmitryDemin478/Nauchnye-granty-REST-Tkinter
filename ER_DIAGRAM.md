# ER-диаграмма и словарь данных

![ER-диаграмма](diagrams/er_diagram.png)

## Сущности и связи
- `researchers (1) — (0..N) applications`: у исследователя может не быть заявок или может быть несколько; каждая заявка принадлежит одному исследователю.
- `grants (1) — (0..N) applications`: у гранта может не быть заявок или может быть несколько; каждая заявка относится к одному гранту.
- `applications` реализует связь многие-ко-многим между исследователями и грантами.

Примечание: `SERIAL` в PostgreSQL соответствует столбцу `INTEGER` с последовательностью. Имена, типы и ограничения ниже соответствуют `schema.sql`.

## grants — гранты

| Поле | Тип PostgreSQL | Ключ | NULL | Назначение и ограничения |
|---|---|---|---|---|
| id | SERIAL / INTEGER | PK | нет | Идентификатор, назначается БД |
| name | VARCHAR(300) | — | нет | Название гранта |
| description | TEXT | — | нет | Описание, DEFAULT пустая строка |
| direction | VARCHAR(150) | — | нет | Научное направление |
| amount | NUMERIC(14,2) | — | нет | CHECK (amount > 0) |
| date_start | DATE | — | нет | Дата начала |
| date_end | DATE | — | нет | CHECK (date_end >= date_start) |
| active | BOOLEAN | — | нет | Признак активности, DEFAULT TRUE |

## researchers — исследователи и администратор

| Поле | Тип PostgreSQL | Ключ | NULL | Назначение и ограничения |
|---|---|---|---|---|
| id | SERIAL / INTEGER | PK | нет | Идентификатор, назначается БД |
| fio | VARCHAR(250) | — | нет | Фамилия, имя, отчество |
| specialty | VARCHAR(150) | — | нет | Специальность |
| degree | VARCHAR(150) | — | нет | Учёная степень, DEFAULT пустая строка |
| achievements | TEXT | — | нет | Достижения, DEFAULT пустая строка |
| email | VARCHAR(254) | UNIQUE | нет | Уникальный адрес электронной почты |
| password | VARCHAR(64) | — | нет | SHA-256-хеш пароля в текущей реализации |
| role | VARCHAR(30) | — | нет | DEFAULT «Исследователь»; CHECK двух допустимых ролей |

## applications — заявки

| Поле | Тип PostgreSQL | Ключ | NULL | Назначение и ограничения |
|---|---|---|---|---|
| id | SERIAL / INTEGER | PK | нет | Идентификатор заявки, назначается БД |
| researcher_id | INTEGER | FK | нет | Ссылка на researchers.id, ON DELETE RESTRICT |
| grant_id | INTEGER | FK | нет | Ссылка на grants.id, ON DELETE RESTRICT |
| status | VARCHAR(30) | — | нет | DEFAULT «На рассмотрении», CHECK трёх статусов |
| created_at | TIMESTAMP | — | нет | DEFAULT CURRENT_TIMESTAMP |

## Ограничения целостности
- `UNIQUE (researcher_id, grant_id)` запрещает повторную заявку на один грант.
- Внешние ключи запрещают заявки с несуществующими исследователем или грантом.
- `CHECK` в `grants` ограничивает сумму и порядок дат; `CHECK` в `applications` ограничивает допустимые статусы.

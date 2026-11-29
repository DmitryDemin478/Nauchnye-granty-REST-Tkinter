"""Создание таблиц и начальных демонстрационных записей."""
import os
import psycopg2

DSN = os.getenv('DATABASE_URL', 'dbname=grants_db user=postgres password=postgres host=localhost port=5432')
with open('schema.sql', encoding='utf-8') as file:
    sql = file.read()
with psycopg2.connect(DSN) as connection:
    with connection.cursor() as cursor:
        cursor.execute(sql)
print('Схема PostgreSQL успешно подготовлена.')

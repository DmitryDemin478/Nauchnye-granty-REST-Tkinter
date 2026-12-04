"""Слой доступа к PostgreSQL для проекта «Научные гранты»."""
import os
from datetime import datetime
from models import Grant, Researcher, Application


class PostgresDAO:
    def __init__(self, dsn=None):
        self.dsn = dsn or os.getenv(
            "DATABASE_URL",
            "dbname=grants_db user=postgres password=postgres host=localhost port=5432",
        )

    def _connect(self):
        import psycopg2
        from psycopg2.extras import RealDictCursor
        return psycopg2.connect(self.dsn, cursor_factory=RealDictCursor)

    @staticmethod
    def _grant(row):
        return Grant(row['id'], row['name'], row['description'], row['direction'],
                     float(row['amount']), row['date_start'], row['date_end'], row['active'])

    @staticmethod
    def _researcher(row):
        return Researcher(row['id'], row['fio'], row['specialty'], row['degree'],
                          row['achievements'], row['email'], row['password'], row['role'])

    @staticmethod
    def _application(row):
        created = row['created_at'].strftime('%Y-%m-%d %H:%M') if hasattr(row['created_at'], 'strftime') else str(row['created_at'])
        return Application(row['id'], row['researcher_id'], row['grant_id'], row['status'], created)

    def list_grants(self, search=''):
        with self._connect() as c, c.cursor() as cur:
            cur.execute("SELECT * FROM grants WHERE name ILIKE %s OR direction ILIKE %s ORDER BY id",
                        (f'%{search}%', f'%{search}%'))
            return [self._grant(r) for r in cur.fetchall()]

    def get_grant(self, grant_id):
        with self._connect() as c, c.cursor() as cur:
            cur.execute('SELECT * FROM grants WHERE id=%s', (grant_id,)); row = cur.fetchone()
            return self._grant(row) if row else None

    def save_grant(self, grant):
        with self._connect() as c, c.cursor() as cur:
            if grant.id:
                cur.execute('''UPDATE grants SET name=%s, description=%s, direction=%s, amount=%s,
                    date_start=%s, date_end=%s, active=%s WHERE id=%s RETURNING *''',
                    (grant.name, grant.description, grant.direction, grant.amount,
                     grant.date_start, grant.date_end, grant.active, grant.id))
            else:
                cur.execute('''INSERT INTO grants(name,description,direction,amount,date_start,date_end,active)
                    VALUES(%s,%s,%s,%s,%s,%s,%s) RETURNING *''',
                    (grant.name, grant.description, grant.direction, grant.amount,
                     grant.date_start, grant.date_end, grant.active))
            return self._grant(cur.fetchone())

    def get_researcher(self, researcher_id):
        with self._connect() as c, c.cursor() as cur:
            cur.execute('SELECT * FROM researchers WHERE id=%s', (researcher_id,)); r=cur.fetchone()
            return self._researcher(r) if r else None

    def find_researcher_by_email(self, email):
        with self._connect() as c, c.cursor() as cur:
            cur.execute('SELECT * FROM researchers WHERE lower(email)=lower(%s)', (email,)); r=cur.fetchone()
            return self._researcher(r) if r else None

    def save_researcher(self, researcher):
        with self._connect() as c, c.cursor() as cur:
            if researcher.id:
                cur.execute('''UPDATE researchers SET fio=%s,specialty=%s,degree=%s,achievements=%s,
                    email=%s,password=%s,role=%s WHERE id=%s RETURNING *''',
                    (researcher.fio,researcher.specialty,researcher.degree,researcher.achievements,
                     researcher.email,researcher.password,researcher.role,researcher.id))
            else:
                cur.execute('''INSERT INTO researchers(fio,specialty,degree,achievements,email,password,role)
                    VALUES(%s,%s,%s,%s,%s,%s,%s) RETURNING *''',
                    (researcher.fio,researcher.specialty,researcher.degree,researcher.achievements,
                     researcher.email,researcher.password,researcher.role))
            return self._researcher(cur.fetchone())

    def list_researchers(self):
        with self._connect() as c, c.cursor() as cur:
            cur.execute("SELECT * FROM researchers WHERE role='Исследователь' ORDER BY lower(fio)")
            return [self._researcher(r) for r in cur.fetchall()]

    def get_application(self, application_id):
        with self._connect() as c, c.cursor() as cur:
            cur.execute('SELECT * FROM applications WHERE id=%s', (application_id,)); r=cur.fetchone()
            return self._application(r) if r else None

    def find_duplicate_application(self, researcher_id, grant_id):
        with self._connect() as c, c.cursor() as cur:
            cur.execute('SELECT 1 FROM applications WHERE researcher_id=%s AND grant_id=%s', (researcher_id,grant_id))
            return cur.fetchone() is not None

    def save_application(self, application):
        with self._connect() as c, c.cursor() as cur:
            cur.execute('''INSERT INTO applications(researcher_id,grant_id,status,created_at)
                VALUES(%s,%s,%s,%s) RETURNING *''',
                (application.researcher_id, application.grant_id, application.status,
                 datetime.strptime(application.created_at, '%Y-%m-%d %H:%M')))
            return self._application(cur.fetchone())

    def update_application_status(self, application_id, status):
        with self._connect() as c, c.cursor() as cur:
            cur.execute("UPDATE applications SET status=%s WHERE id=%s AND status='На рассмотрении' RETURNING *",
                        (status, application_id)); r=cur.fetchone()
            return self._application(r) if r else None

    def list_applications(self, researcher_id=None):
        sql = 'SELECT * FROM applications'; params=()
        if researcher_id is not None:
            sql += ' WHERE researcher_id=%s'; params=(researcher_id,)
        sql += ' ORDER BY id DESC'
        with self._connect() as c, c.cursor() as cur:
            cur.execute(sql, params); return [self._application(r) for r in cur.fetchall()]

"""Простая подмена DAO для быстрых unit/API-тестов без PostgreSQL."""
from datetime import date
from models import Grant, Researcher, Application
from service_impl import hash_password

class FakeDAO:
    def __init__(self):
        self.grants = {
            1: Grant(1, 'Исследование биоразнообразия Астраханской области', 'Изучение состояния и сохранения биоразнообразия региона.', 'Биология', 450000.0, date(2026,9,1), date(2027,8,31), True),
            2: Grant(2, 'Разработка информационной системы для научных исследований', 'Создание программных средств для хранения и анализа научных данных.', 'Информационные технологии', 700000.0, date(2026,10,1), date(2027,9,30), True),
            3: Grant(3, 'Историческое наследие Нижнего Поволжья', 'Исследование исторических источников и культурного наследия региона.', 'История', 300000.0, date(2026,6,1), date(2027,5,31), False)}
        self.researchers = {1: Researcher(1,'Администратор','Администрирование','','','admin@grant.ru',hash_password('admin123'),'Администратор')}
        self.applications = {}; self.ids = {'grant':4,'researcher':2,'application':1}
    def list_grants(self, search=''):
        q=search.casefold(); return [g for g in sorted(self.grants.values(),key=lambda x:x.id) if q in g.name.casefold() or q in g.direction.casefold()]
    def get_grant(self, i): return self.grants.get(i)
    def save_grant(self, g):
        if not g.id: g.id=self.ids['grant']; self.ids['grant']+=1
        self.grants[g.id]=g; return g
    def get_researcher(self,i): return self.researchers.get(i)
    def find_researcher_by_email(self,e): return next((r for r in self.researchers.values() if r.email.lower()==e.lower()),None)
    def save_researcher(self,r):
        if not r.id: r.id=self.ids['researcher']; self.ids['researcher']+=1
        self.researchers[r.id]=r; return r
    def list_researchers(self): return sorted([r for r in self.researchers.values() if r.role=='Исследователь'],key=lambda x:x.fio.casefold())
    def get_application(self,i): return self.applications.get(i)
    def find_duplicate_application(self,r,g): return any(a.researcher_id==r and a.grant_id==g for a in self.applications.values())
    def save_application(self,a):
        a.id=self.ids['application']; self.ids['application']+=1; self.applications[a.id]=a; return a
    def update_application_status(self,i,s):
        a=self.applications.get(i)
        if not a or a.status!='На рассмотрении': return None
        a.status=s; return a
    def list_applications(self,rid=None): return [a for a in sorted(self.applications.values(),key=lambda x:x.id,reverse=True) if rid is None or a.researcher_id==rid]

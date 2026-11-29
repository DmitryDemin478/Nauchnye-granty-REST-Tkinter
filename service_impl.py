from datetime import datetime
import hashlib
from models import Application, Grant, Researcher
from service import GrantService
from mapper import application_to_response, researcher_to_response


class ServiceError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


class GrantServiceImpl(GrantService):
    """Бизнес-логика. Все операции хранения выполняются через DAO."""
    def __init__(self, dao):
        self.dao = dao

    def find_grants(self, search=''):
        return self.dao.list_grants(search.strip())

    def find_grant(self, grant_id):
        grant = self.dao.get_grant(grant_id)
        if grant is None:
            raise ServiceError(404, 'Грант не найден.')
        return grant

    def register_researcher(self, data):
        email = data.email.strip().lower()
        if self.dao.find_researcher_by_email(email):
            raise ServiceError(409, 'Пользователь с такой электронной почтой уже зарегистрирован.')
        researcher = Researcher(0, data.fio.strip(), data.specialty.strip(), data.degree.strip(),
                                data.achievements.strip(), email, hash_password(data.password), 'Исследователь')
        try:
            researcher = self.dao.save_researcher(researcher)
        except Exception as exc:
            # UNIQUE(email) также защищает от одновременной регистрации.
            if 'unique' in str(exc).lower() or 'duplicate' in str(exc).lower():
                raise ServiceError(409, 'Пользователь с такой электронной почтой уже зарегистрирован.') from exc
            raise
        return {'id': researcher.id, 'message': 'Регистрация завершена.'}

    def login(self, email, password):
        researcher = self.dao.find_researcher_by_email(email.strip().lower())
        if researcher and researcher.password == hash_password(password):
            return researcher_to_response(researcher)
        raise ServiceError(401, 'Неверная электронная почта или пароль.')

    def update_profile(self, researcher_id, data):
        researcher = self.dao.get_researcher(researcher_id)
        if researcher is None or researcher.role != 'Исследователь':
            raise ServiceError(404, 'Исследователь не найден.')
        researcher.fio, researcher.specialty = data.fio.strip(), data.specialty.strip()
        researcher.degree, researcher.achievements = data.degree.strip(), data.achievements.strip()
        return researcher_to_response(self.dao.save_researcher(researcher))

    def list_researchers(self):
        return [{'fio': r.fio, 'specialty': r.specialty, 'degree': r.degree,
                 'achievements': r.achievements, 'email': r.email}
                for r in self.dao.list_researchers()]

    @staticmethod
    def _validate_grant(data):
        if not data.name.strip() or not data.direction.strip():
            raise ServiceError(400, 'Название и направление обязательны.')
        if data.amount <= 0:
            raise ServiceError(400, 'Сумма гранта должна быть больше нуля.')
        if data.date_end < data.date_start:
            raise ServiceError(400, 'Дата окончания не может быть раньше даты начала.')

    def create_grant(self, data):
        self._validate_grant(data)
        grant = Grant(0, data.name.strip(), data.description.strip(), data.direction.strip(),
                      data.amount, data.date_start, data.date_end, data.active)
        saved = self.dao.save_grant(grant)
        return {'id': saved.id, 'message': 'Грант добавлен.'}

    def update_grant(self, grant_id, data):
        self._validate_grant(data)
        if self.dao.get_grant(grant_id) is None:
            raise ServiceError(404, 'Грант не найден.')
        self.dao.save_grant(Grant(grant_id, data.name.strip(), data.description.strip(),
                                  data.direction.strip(), data.amount, data.date_start,
                                  data.date_end, data.active))
        return {'message': 'Изменения сохранены.'}

    @staticmethod
    def _specialty_matches(specialty, direction):
        return specialty.strip().casefold().replace('ё', 'е') == direction.strip().casefold().replace('ё', 'е')

    def create_application(self, researcher_id, grant_id):
        researcher, grant = self.dao.get_researcher(researcher_id), self.dao.get_grant(grant_id)
        if researcher is None or researcher.role != 'Исследователь':
            raise ServiceError(404, 'Исследователь не найден.')
        if grant is None:
            raise ServiceError(404, 'Грант не найден.')
        if not grant.active:
            raise ServiceError(400, 'Подать заявку можно только на активный грант.')
        if not self._specialty_matches(researcher.specialty, grant.direction):
            raise ServiceError(400, 'Специальность исследователя не соответствует направлению выбранного гранта.')
        if self.dao.find_duplicate_application(researcher_id, grant_id):
            raise ServiceError(409, 'Вы уже подавали заявку на этот грант.')
        application = Application(0, researcher_id, grant_id, 'На рассмотрении',
                                  datetime.now().strftime('%Y-%m-%d %H:%M'))
        try:
            application = self.dao.save_application(application)
        except Exception as exc:
            if 'unique' in str(exc).lower() or 'duplicate' in str(exc).lower():
                raise ServiceError(409, 'Вы уже подавали заявку на этот грант.') from exc
            raise
        return {'id': application.id, 'message': 'Заявка отправлена. Её статус: «На рассмотрении».',
                'status': application.status}

    def find_application(self, application_id):
        app = self.dao.get_application(application_id)
        if app is None:
            raise ServiceError(404, 'Заявка не найдена.')
        researcher, grant = self.dao.get_researcher(app.researcher_id), self.dao.get_grant(app.grant_id)
        return application_to_response(app, researcher, grant)

    def list_applications(self, researcher_id=None):
        result = []
        for app in self.dao.list_applications(researcher_id):
            researcher, grant = self.dao.get_researcher(app.researcher_id), self.dao.get_grant(app.grant_id)
            if researcher and grant:
                result.append(application_to_response(app, researcher, grant))
        return result

    def change_application_status(self, application_id, status):
        if status not in ('Одобрена', 'Отклонена'):
            raise ServiceError(400, 'Недопустимый статус заявки.')
        if self.dao.update_application_status(application_id, status) is None:
            raise ServiceError(404, 'Заявка не найдена или уже рассмотрена.')
        return {'message': 'Статус заявки изменён.'}

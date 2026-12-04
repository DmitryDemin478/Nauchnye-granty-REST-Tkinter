-- Проверка связи заявок с исследователями и грантами
SELECT a.id, r.fio, g.name, a.status, a.created_at
FROM applications AS a
JOIN researchers AS r ON r.id = a.researcher_id
JOIN grants AS g ON g.id = a.grant_id
ORDER BY a.id DESC;

-- Проверка внешнего ключа: запрос должен завершиться ошибкой FK,
-- если исследователя с таким ID не существует.
-- Выполнять отдельно и затем отменить транзакцию:
-- BEGIN;
-- INSERT INTO applications(researcher_id, grant_id, status)
-- VALUES (999999, 1, 'На рассмотрении');
-- ROLLBACK;

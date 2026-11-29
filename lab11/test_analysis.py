import json
from pathlib import Path
from tempfile import TemporaryDirectory
from analysis import validate_todos, completion_counts, top_users, select_tasks


folder = Path(__file__).resolve().parent
todos_json = folder / "todos.json"
with open(todos_json, 'r', encoding='utf-8') as file:
    todos = json.load(file)

# 1. Учебный набор
validate_todos(todos)

counts = completion_counts(todos)
assert counts == {5: 2, 10: 2}, "Ошибка в подсчете выполненных задач"

assert top_users(counts) == [5, 10], "Ошибка в поиске лидеров"

# вариант 15: user_id=5, подстрока "и"
selected = select_tasks(todos, 5, "и")
assert len(selected) == 1, "Ошибка в варианте 15 (должна быть 1 задача)"
assert selected[0]["id"] == 5, "Вариант 15 выбрал не ту задачу"

# регистр не важен
assert select_tasks(todos, 5, "И") == selected, "Поиск должен игнорировать регистр"

# "Циклы" не завершена — в выборке её быть не должно
assert all(record["id"] != 2 for record in selected), "Незавершённые задачи не должны отбираться"

assert select_tasks(todos, 999, "и") == [], "Неизвестный пользователь должен вернуть []"
assert select_tasks(todos, 5, "я") == [], "Нет совпадений - должен быть []"

assert top_users({5: 3, 10: 1}) == [5], "Единственный лидер должен быть один"

# 2. Пустой список и набор без выполненных
assert top_users({}) == [], "Пустой словарь должен давать []"

todos_false = [{"id": 1, "userId": 5, "title": "Тест", "completed": False}]
assert top_users(completion_counts(todos_false)) == [], "Нет выполненных - лидеров нет"
assert select_tasks(todos_false, 5, "и") == [], "Нет выполненных задач - выборка пуста"

# 3. Ошибки валидации

# 3.1. Повторный id
bad_todos_id = [
    {"id": 1, "userId": 5, "title": "А", "completed": True},
    {"id": 1, "userId": 5, "title": "Б", "completed": True}
]
try:
    validate_todos(bad_todos_id)
except ValueError:
    pass
else:
    assert False, "Ошибка: повторный ID не обнаружен!"

# 3.2. Отсутствует userId
bad_todos_user = [{"id": 1, "title": "А", "completed": True}]
try:
    validate_todos(bad_todos_user)
except ValueError:
    pass
else:
    assert False, "Ошибка: отсутствие userId не обнаружено!"

# 3.3. completed="false" (строка вместо bool)
bad_todos_comp = [{"id": 1, "userId": 5, "title": "А", "completed": "false"}]
try:
    validate_todos(bad_todos_comp)
except ValueError:
    pass
else:
    assert False, "Ошибка: completed='false' не обнаружена!"

# 3.4. id=true (булево вместо int)
bad_todos_bool = [{"id": True, "userId": 5, "title": "А", "completed": True}]
try:
    validate_todos(bad_todos_bool)
except ValueError:
    pass
else:
    assert False, "Ошибка: id=true не обнаружена!"

# 3.5. Объект вместо списка
bad_root = {"id": 1, "userId": 5, "title": "А", "completed": True}
try:
    validate_todos(bad_root)
except ValueError:
    pass
else:
    assert False, "Ошибка: корень не является списком (не обнаружено)!"

# 4. Запись и чтение JSON
with TemporaryDirectory() as directory:
    path = Path(directory) / "test_selected.json"

    with open(path, "w", encoding="utf-8") as file:
        json.dump(selected, file, ensure_ascii=False, indent=2)

    with open(path, "r", encoding="utf-8") as file:
        loaded = json.load(file)

    assert loaded == selected, "Структура JSON после записи и чтения изменилась!"

print("Все проверки пройдены успешно!")

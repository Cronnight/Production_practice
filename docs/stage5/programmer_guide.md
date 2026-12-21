# Руководство программиста

## Структура проекта

```
src/
  app.py
  models.py
  services.py
  routes.py
  templates/
  static/css/
tests/
  test_services.py
docs/
  stage1
  stage2
  stage3
  stage4
  stage5
```

## Зависимости

См. `requirements.txt`. Основные: Flask, Flask-SQLAlchemy, pytest.

## Запуск локально

```bash
export EQUIPMENT_DB=/path/to/equipment.db
cd src
python app.py
```

БД создаётся автоматически, три стандартных профиля сидируются при первом запуске.

## Тесты

```bash
PYTHONPATH=src pytest tests/ -v
```

Покрывают:

- расчёт severity;
- compliant / non-compliant сценарии;
- HDD vs SSD;
- формирование текстового отчёта;
- проверку требования Windows 11.

## Добавление нового параметра сравнения

1. Поле в `EquipmentStandard` и `ComputerInventory` (models.py).
2. Логика в `compare_with_standard` (services.py).
3. Поля форм (templates).
4. Unit-тест.

## Экспорт

CSV формируется в `report_export` (routes.py) через csv.writer, разделитель `;`.

## Безопасность (тестовый контур)

- SECRET_KEY из окружения.
- Нет production-секретов в репозитории.
- SQLite-файл в .gitignore.

## Возможные улучшения (backlog после практики)

- Аутентификация и роли.
- Импорт инвентаря из CSV/CMDB.
- REST API для интеграции.
- Автоматический сбор характеристик через агент на рабочей станции.

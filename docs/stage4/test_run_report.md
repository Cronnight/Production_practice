# Отчёт о прогоне тестов (дни 13-14)

**Сборка:** итоговая после feature freeze  
**Окружение:** Python 3.12, Flask, SQLite, браузер Chrome/Firefox  

## Unit-тесты

Команда: `PYTHONPATH=src pytest tests/ -v`

| Тест | Результат |
|------|-----------|
| test_severity_ok | PASSED |
| test_severity_levels | PASSED |
| test_compliant_equipment | PASSED |
| test_low_ram_mismatch | PASSED |
| test_hdd_vs_ssd | PASSED |
| test_multiple_mismatches | PASSED |
| test_report_text_contains_key_fields | PASSED |
| test_windows11_requirement | PASSED |

**Итого unit:** 8/8 PASSED

## Ручные тест-кейсы

| ID | Название | Результат | Комментарий |
|----|----------|-----------|-------------|
| TC-01 | Создание заявки | PASS | Заявка в списке, статус new |
| TC-02 | Валидация обязательных полей | PASS | Flash-ошибка, не сохраняется |
| TC-03 | Создание стандарта | PASS | Появляется в списке |
| TC-04 | Добавление ПК | PASS | Виден в инвентаре |
| TC-05 | Соответствующий ПК | PASS | is_compliant, нет mismatches |
| TC-06 | Низкая RAM | PASS | mismatch + рекомендация |
| TC-07 | HDD vs SSD | PASS | mismatch типа, рекомендация замены |
| TC-08 | Экспорт CSV | PASS | Файл открывается в Excel |
| TC-09 | Смена статуса заявки | PASS | Фильтр «В работе» корректен |
| TC-10 | Сохранение после перезапуска | PASS | Данные на месте |
| TC-11 | Unit severity | PASS | см. pytest |
| TC-12 | Unit multiple mismatches | PASS | см. pytest |

**Итого ручные:** 10/10 PASS (плюс 2 unit-кейса в таблице)

## Дефекты, найденные на прогоне

Новых блокирующих не выявлено. Ранее закрытые - см. `docs/stage3/defect_list.md`.

## Вывод

Критерии выхода из этапа тестирования выполнены: unit зелёные, критические сценарии Must пройдены, экспорт и сохранение после перезапуска подтверждены.

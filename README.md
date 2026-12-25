# Вариант 1. «Последняя коробка»

Небольшой REST API сервис для резервирования товаров на складе.

## Установка и запуск

```bash
python3.12 -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

pip install -r requirements-dev.txt
python -m uvicorn app:app
```

По умолчанию используется `examples/config.json`. Свой файл можно передать через переменную окружения `APP_CONFIG`.

## Проверка тестов и линтера

```bash
python -m pytest -q
ruff check .
```

## Демонстрационный сценарий

1. Начальное состояние:
```bash
curl -i [http://127.0.0.1:8000/state](http://127.0.0.1:8000/state)
```
Ожидаемый ответ: `200 OK`, `{"available":{"A":5},"active_ids":[]}`.

2. Резервируем 5 штук товара A под ID `r1`:
```bash
curl -i -X POST [http://127.0.0.1:8000/reservations](http://127.0.0.1:8000/reservations) \
  -H "Content-Type: application/json" \
  -d '{"id":"r1","sku":"A","quantity":5}'
```
Ожидаемый ответ: `201 Created`, `{"id":"r1"}`.

3. Пытаемся зарезервировать ещё 1 штуку под ID `r2`:
```bash
curl -i -X POST [http://127.0.0.1:8000/reservations](http://127.0.0.1:8000/reservations) \
  -H "Content-Type: application/json" \
  -d '{"id":"r2","sku":"A","quantity":1}'
```
Ожидаемый ответ: `409 Conflict`, `{"detail":"insufficient_stock"}`.

4. Проверяем, что состояние не изменилось:
```bash
curl -i [http://127.0.0.1:8000/state](http://127.0.0.1:8000/state)
```
Ожидаемый ответ: `200 OK`, `{"available":{"A":0},"active_ids":["r1"]}`.

5. Отменяем `r1`:
```bash
curl -i -X DELETE [http://127.0.0.1:8000/reservations/r1](http://127.0.0.1:8000/reservations/r1)
```
Ожидаемый ответ: `204 No Content` (пустое тело).

6. Повторяем запрос для `r2`:
```bash
curl -i -X POST [http://127.0.0.1:8000/reservations](http://127.0.0.1:8000/reservations) \
  -H "Content-Type: application/json" \
  -d '{"id":"r2","sku":"A","quantity":1}'
```
Ожидаемый ответ: `201 Created`, `{"id":"r2"}`.

7. Проверяем итоговое состояние:
```bash
curl -i [http://127.0.0.1:8000/state](http://127.0.0.1:8000/state)
```
Ожидаемый ответ: `200 OK`, `{"available":{"A":4},"active_ids":["r2"]}`.

## GitHub Actions (PR)

- Pull Request: https://github.com/dimadedmoroz/python/pull/1

- Запуск с ошибкой: 
https://github.com/dimadedmoroz/python/actions/runs/51686279181/job/159773535098?pr=1

- Запуск после исправления: https://github.com/dimadedmoroz/python/actions/runs/51686911909/job/159775606898?pr=1
# Вариант 1. «Последняя коробка»

Небольшой REST API сервис для резервирования товаров на складе.

## Установка и запуск

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m uvicorn app:app

- Запуск с ошибкой:
https://github.com/dimadedmoroz/python/actions/runs/51686279181/job/159773535098?pr=1

- после исправ.:
https://github.com/dimadedmoroz/python/actions/runs/51686911909/job/159775606898?pr=1
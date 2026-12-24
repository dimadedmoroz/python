# Вариант 1. «Последняя коробка»

Небольшой REST API сервис для резервирования товаров на складе.

## Установка и запуск

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m uvicorn app:app
# Delivery API

Учебный REST API на FastAPI и PostgreSQL для учёта посылок: создание заказов, смена статусов доставки и расчёт примерной стоимости.

**Стек:** Python 3.12+, FastAPI, PostgreSQL 14, psycopg2, Pydantic 2.

## Запуск

Нужны установленные Python и работающий сервер PostgreSQL на `localhost:5432`. Команды для Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python setup_db.py
.venv\Scripts\python -m uvicorn main:app --reload
```

`setup_db.py` спросит пароль пользователя `postgres`, создаст базу `delivery` и таблицу `orders` и сохранит подключение в `.env`. Повторный запуск безопасен: данные не удаляются.

Документация и отправка запросов из браузера: <http://localhost:8000/docs>

![Swagger UI со списком эндпоинтов Delivery API](docs/swagger.png)

## Настройки

Если сервер, порт или пользователь другие, скопируйте `.env.example` в `.env` и укажите своё подключение до запуска `setup_db.py`.

| Переменная | Назначение | По умолчанию |
|---|---|---|
| `DATABASE_URL` | подключение к PostgreSQL | `postgresql://postgres:postgres@localhost:5432/delivery` |
| `DB_CONNECT_TIMEOUT` | таймаут подключения для `/health`, секунды | `5` |

Спецсимволы в пароле внутри `DATABASE_URL` нужно кодировать, например `@` как `%40`.

## Эндпоинты

| Метод | Путь | Описание |
|---|---|---|
| `GET` | `/health` | проверка связи с базой |
| `GET` | `/orders` | список заказов |
| `POST` | `/orders` | создать заказ |
| `PATCH` | `/orders/{tracking_number}/status` | изменить статус |
| `GET` | `/orders/estimate?weight_kg=2.5` | рассчитать стоимость |

Пример тела для `POST /orders`:

```json
{
  "tracking_number": "TRK-0001",
  "receiver_name": "Аяна",
  "city": "Bishkek",
  "weight_kg": 1.5
}
```

## Статусы

- `created` → `in_transit` или `cancelled`
- `in_transit` → `delivered` или `cancelled`
- `delivered` и `cancelled` конечные

## Расчёт стоимости

150 + 40 за каждый килограмм. Для посылок тяжелее 20 кг добавляется 100.

## Тесты

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

PostgreSQL для тестов не нужен: заказы хранятся в памяти. Проверяются создание заказа, повторный трек-номер, порядок статусов, несуществующий заказ и расчёт стоимости. SQL-запросы тесты не покрывают.

## Структура

```
main.py              точка входа для uvicorn
setup_db.py          создание базы, таблиц и .env
schema.sql           таблица orders и индексы
requirements-dev.txt зависимости для тестов
tests/               тесты API
docs/                скриншот для README
app/
  main.py            приложение FastAPI и /health
  config.py          настройки из .env
  database.py        подключение к PostgreSQL
  models.py          схемы данных и правила статусов
  repository.py      SQL-запросы
  service.py         бизнес-логика и расчёт стоимости
  routes.py          эндпоинты /orders
```

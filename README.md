# Сервис расчета стоимости с учетом исторического индекса цен

Асинхронный микросервис на Django для расчета стоимости с учетом инфляции и исторического индекса цен.

## Описание

Сервис принимает заявку на расчет, выполняет вычисления по формуле с задержкой 5-10 секунд, и отправляет результат обратно в основной сервис через HTTP callback.

### Формула расчета

```
ИТОГОВАЯ_СТОИМОСТЬ = Σ(Цена_услуги_i × Количество_i) × (1 + Инфляция)^(Год_расчета - Средний_год_услуг)
```

## Технологии

- **Python 3.11**
- **Django 4.2** - веб-фреймворк
- **Django REST Framework** - для REST API
- **Celery** - для асинхронной обработки задач
- **Redis** - брокер сообщений для Celery
- **Docker & Docker Compose** - контейнеризация

## Структура проекта

```
iu5_web_calculation/
├── calculation_service/     # Основной Django проект
│   ├── __init__.py
│   ├── settings.py         # Настройки проекта
│   ├── urls.py             # URL маршруты
│   ├── celery.py           # Конфигурация Celery
│   ├── wsgi.py
│   └── asgi.py
├── calculator/              # Django приложение для расчетов
│   ├── __init__.py
│   ├── apps.py
│   ├── views.py            # API endpoints
│   ├── tasks.py            # Celery задачи
│   ├── utils.py            # Утилиты для расчетов
│   └── urls.py             # URL маршруты приложения
├── manage.py               # Django management команды
├── requirements.txt        # Python зависимости
├── Dockerfile              # Docker образ
├── docker-compose.yml      # Docker Compose конфигурация
├── .env                    # Переменные окружения
├── .env.example            # Пример переменных окружения
└── README.md               # Документация
```

## Установка и запуск

### Вариант 1: Docker Compose (рекомендуется)

1. Скопируйте `.env.example` в `.env` и настройте параметры:
   ```bash
   cp .env.example .env
   ```

2. Запустите сервисы:
   ```bash
   docker-compose up -d
   ```

3. Проверьте работу сервиса:
   ```bash
   curl http://localhost:8000/api/health/
   ```

### Вариант 2: Локальный запуск

1. Создайте виртуальное окружение:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Для Windows: venv\Scripts\activate
   ```

2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

3. Скопируйте и настройте `.env`:
   ```bash
   cp .env.example .env
   ```

4. Запустите миграции:
   ```bash
   python manage.py migrate
   ```

5. Запустите Redis (в отдельном терминале):
   ```bash
   redis-server
   ```

6. Запустите Django сервер (в отдельном терминале):
   ```bash
   python manage.py runserver 8000
   ```

7. Запустите Celery worker (в отдельном терминале):
   ```bash
   celery -A calculation_service worker --loglevel=info
   ```

## API Endpoints

### 1. Health Check

**GET** `/api/health/`

Проверка работоспособности сервиса.

**Ответ:**
```json
{
  "status": "ok",
  "service": "calculation_service",
  "version": "1.0.0"
}
```

### 2. Calculate Price

**POST** `/api/calculate/`

Отправка заявки на расчет стоимости.

**Запрос:**
```json
{
  "request_id": "123",
  "services": [
    {
      "price": 1000.0,
      "quantity": 2.0,
      "year": 2020
    },
    {
      "price": 500.0,
      "quantity": 3.0,
      "year": 2021
    }
  ],
  "inflation_rate": 0.05,
  "calculation_year": 2025,
  "callback_url": "http://localhost:8080/api/update_calculated_price"
}
```

**Параметры:**
- `request_id` (string) - уникальный идентификатор заявки
- `services` (array) - массив услуг для расчета:
  - `price` (float) - цена услуги
  - `quantity` (float) - количество
  - `year` (int) - год услуги
- `inflation_rate` (float) - коэффициент инфляции (например, 0.05 = 5%)
- `calculation_year` (int) - год, на который делается расчет
- `callback_url` (string) - URL для отправки результата

**Ответ (202 Accepted):**
```json
{
  "status": "accepted",
  "message": "Расчет принят в обработку",
  "request_id": "123",
  "task_id": "abc123-def456-ghi789"
}
```

### 3. Task Status

**GET** `/api/task/{task_id}/`

Проверка статуса выполнения задачи.

**Ответ:**
```json
{
  "task_id": "abc123-def456-ghi789",
  "status": "SUCCESS",
  "result": {
    "status": "success",
    "request_id": "123",
    "calculated_price": 3500.75,
    "callback_response_status": 200
  }
}
```

## Callback в основной сервис

После завершения расчета (с задержкой 5-10 секунд) сервис отправляет POST запрос на `callback_url` с результатом:

**POST** `{callback_url}`

**Headers:**
```
Content-Type: application/json
Authorization: Bearer {AUTH_TOKEN}
```

**Body (успех):**
```json
{
  "request_id": "123",
  "calculated_price": 3500.75,
  "status": "success"
}
```

**Body (ошибка):**
```json
{
  "request_id": "123",
  "status": "error",
  "error_message": "Описание ошибки"
}
```

## Конфигурация

Основные параметры настраиваются через переменные окружения в файле `.env`:

| Параметр | Описание | По умолчанию |
|----------|----------|--------------|
| `SECRET_KEY` | Django secret key | - |
| `DEBUG` | Режим отладки | `True` |
| `ALLOWED_HOSTS` | Разрешенные хосты | `localhost,127.0.0.1` |
| `REDIS_HOST` | Хост Redis | `localhost` |
| `REDIS_PORT` | Порт Redis | `6379` |
| `MAIN_SERVICE_URL` | URL основного сервиса | `http://localhost:8080` |
| `AUTH_TOKEN` | Токен авторизации | `12345678` |
| `SERVICE_PORT` | Порт сервиса | `8000` |

## Примеры использования

### Curl

```bash
curl -X POST http://localhost:8000/api/calculate/ \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": "test-123",
    "services": [
      {"price": 1000, "quantity": 2, "year": 2020},
      {"price": 500, "quantity": 3, "year": 2021}
    ],
    "inflation_rate": 0.05,
    "calculation_year": 2025,
    "callback_url": "http://localhost:8080/api/update_calculated_price"
  }'
```

### Python requests

```python
import requests

data = {
    "request_id": "test-123",
    "services": [
        {"price": 1000.0, "quantity": 2.0, "year": 2020},
        {"price": 500.0, "quantity": 3.0, "year": 2021}
    ],
    "inflation_rate": 0.05,
    "calculation_year": 2025,
    "callback_url": "http://localhost:8080/api/update_calculated_price"
}

response = requests.post(
    "http://localhost:8000/api/calculate/",
    json=data
)

print(response.json())
```

## Логирование

Логи доступны:
- **Docker**: `docker-compose logs -f celery`
- **Локально**: выводятся в консоль где запущен Celery worker

## Мониторинг задач

Для мониторинга Celery задач можно использовать Flower:

```bash
# Установка
pip install flower

# Запуск
celery -A calculation_service flower
```

Доступ: http://localhost:5555

## Остановка сервисов

### Docker Compose
```bash
docker-compose down
```

### Локальный запуск
Нажмите `Ctrl+C` в каждом терминале

## Интеграция с основным Go сервисом

Основной Go сервис должен:

1. Отправлять POST запрос на `/api/calculate/` с данными заявки
2. Принимать callback запрос с результатом на свой endpoint
3. Проверять токен авторизации в заголовке `Authorization: Bearer {token}`
4. Обновлять поле `calculated_price` в заявке

Пример endpoint в Go для приема результата будет добавлен позже.

## Разработка

### Запуск тестов
```bash
python manage.py test
```

### Проверка кода
```bash
flake8 .
black .
```

## Лицензия

MIT

## Автор

Егоров, ИУ5-51Б

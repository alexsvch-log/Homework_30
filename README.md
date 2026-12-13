# LMS Backend (Django REST Framework)

Бэкенд-приложение для платформы онлайн-обучения (курсы, уроки, подписки, оплата через Stripe и фоновые рассылки на Celery). Проект упакован в Docker и готов к запуску одной командой.

## Стек технологий
* **Python 3.14**, **Django**, **Django REST Framework**
* **PostgreSQL 16** — основная база данных
* **Redis 7** — брокер сообщений и хранилище результатов
* **Celery & Celery Beat** — асинхронные и периодические задачи (`DatabaseScheduler`)
* **Poetry** — управление зависимостями
* **Docker & Docker Compose** — контейнеризация и оркестрация сервисов

## Архитектура сервисов в Docker Compose
* `db` — PostgreSQL (доступен внутри сети по порту `5432`, данные сохраняются в volume `postgres_data`).
* `redis` — Redis (доступен внутри сети по порту `6379`, данные сохраняются в volume `redis_data`).
* `backend` — Django API (автоматически применяет миграции при старте, доступен снаружи на порту `8000`).
* `celery` — воркер для выполнения фоновых задач.
* `celery-beat` — планировщик периодических задач.

---

## Запуск проекта через Docker

### 1. Клонирование репозитория
```bash
git clone https://github.com
cd Homework_30
```

### 2. Настройка переменных окружения
Создайте файл `.env` в корне проекта на основе шаблона `.env.sample`:
```bash
cp .env.sample .env
```
Заполните переменные в файле `.env` (если в значении `SECRET_KEY` есть символ `$`, оберните его в одинарные кавычки `'...'`):

| Переменная | Описание | Пример значения |
| :--- | :--- | :--- |
| `SECRET_KEY` | Секретный ключ Django | `'django-insecure-your-secret-key'` |
| `DEBUG` | Режим отладки (`True` / `False`) | `True` |
| `ALLOWED_HOSTS` | Разрешённые хосты через запятую | `127.0.0.1,localhost,backend,0.0.0.0` |
| `POSTGRES_DB` | Имя базы данных PostgreSQL | `lms_db` |
| `POSTGRES_USER` | Пользователь PostgreSQL | `postgres` |
| `POSTGRES_PASSWORD` | Пароль пользователя PostgreSQL | `postgres` |
| `POSTGRES_HOST` | Имя сервиса БД в Docker-сети | `db` |
| `POSTGRES_PORT` | Порт PostgreSQL | `5432` |
| `STRIPE_API_KEY` | Секретный тестовый ключ Stripe | `sk_test_...` |
| `CELERY_BROKER_URL` | Адрес брокера Redis в Docker-сети | `redis://redis:6379/0` |
| `CELERY_RESULT_BACKEND` | Адрес хранилища результатов Celery | `redis://redis:6379/0` |

### 3. Сборка и запуск контейнеров
Убедитесь, что **Docker Desktop** (или Docker Engine) запущен, и выполните в корне проекта:
```bash
docker compose up -d --build
```

### 4. Создание суперпользователя (опционально)
Для доступа в административную панель Django выполните:
```bash
docker compose exec backend python manage.py createsuperuser
```

---

## Проверка работы сервисов
* **Статус контейнеров:**
  ```bash
  docker compose ps
  ```
* **Просмотр логов:**
  ```bash
  docker compose logs -f backend celery celery-beat
  ```
* **Основные эндпоинты (после запуска на порту `8000`):**
  * Документация API: `../swagger/` и `../redoc/`
  * Административная панель: `../admin/`
  * Авторизация пользователя: `../users/login/`
* **Остановка всех сервисов:**
  ```bash
  docker compose down
  ```

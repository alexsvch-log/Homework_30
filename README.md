# LMS Backend (Django REST Framework)

Бэкенд-приложение для платформы онлайн-обучения (курсы, уроки, подписки, оплата через Stripe и фоновые рассылки на Celery). Проект полностью контейнеризирован с использованием Docker Compose (включая Nginx) и настроен для автоматического тестирования и деплоя через GitHub Actions.

## Стек технологий
* **Python 3.12+**, **Django**, **Django REST Framework**
* **PostgreSQL 16** — основная база данных
* **Redis 7** — брокер сообщений и хранилище результатов
* **Celery & Celery Beat** — асинхронные и периодические задачи (`DatabaseScheduler`)
* **Gunicorn & Nginx** — WSGI-сервер и обратный прокси в контейнерах
* **Docker & Docker Compose** — оркестрация всех сервисов проекта
* **GitHub Actions** — CI/CD (тесты, линтинг `flake8`, сборка Docker-образа и автодеплой по SSH)

---

## Архитектура контейнеров (`docker-compose.yml`)
* `db` — PostgreSQL (доступен внутри Docker-сети на порту `5432`, данные сохраняются в `postgres_data`).
* `redis` — Redis (доступен внутри Docker-сети на порту `6379`, данные сохраняются в `redis_data`).
* `backend` — Django + Gunicorn (выполняет миграции, собирает статику в `static_volume` и слушает порт `8000` внутри сети).
* `celery` — воркер для выполнения фоновых задач.
* `celery-beat` — планировщик периодических задач.
* `nginx` — обратный прокси на порту `80`, раздаёт статику (`/static/`) и медиа (`/media/`) и проксирует API-запросы на `backend`.

---

## Локальный запуск одной командой

### 1. Клонирование репозитория
```bash
git clone https://github.com\alexsvch-log/Homework_30.git
cd Homework_30
```

### 2. Настройка переменных окружения
Создайте файл `.env` на основе `.env.sample`:
```bash
cp .env.sample .env
```
Заполните переменные в файле `.env`:

| Переменная | Описание | Пример значения |
| :--- | :--- | :--- |
| `SECRET_KEY` | Секретный ключ Django | `'django-insecure-your-secret-key'` |
| `DEBUG` | Режим отладки (`True` / `False`) | `True` |
| `ALLOWED_HOSTS` | Разрешённые хосты | `127.0.0.1,localhost,backend,0.0.0.0` |
| `POSTGRES_DB` | Имя базы данных PostgreSQL | `lms_db` |
| `POSTGRES_USER` | Пользователь PostgreSQL | `postgres` |
| `POSTGRES_PASSWORD` | Пароль пользователя PostgreSQL | `postgres` |
| `POSTGRES_HOST` | Имя сервиса БД в Docker-сети | `db` |
| `POSTGRES_PORT` | Порт PostgreSQL | `5432` |
| `STRIPE_API_KEY` | Секретный тестовый ключ Stripe | `sk_test_...` |
| `CELERY_BROKER_URL` | Адрес брокера Redis | `redis://redis:6379/0` |
| `CELERY_RESULT_BACKEND` | Адрес результатов Celery | `redis://redis:6379/0` |

### 3. Сборка и запуск всех сервисов
```bash
docker compose up -d --build
```
После запуска проект доступен на порту `80`:
* **Документация API (Swagger / ReDoc):** `http://localhost/api/docs/` и `http://localhost/api/redoc/`
* **Административная панель:** `http://localhost/admin/`

---

## Настройка CI/CD и деплоя на сервер (Yandex Cloud)
Проект развёрнут на облачном сервере Ubuntu 24.04 LTS (`http://153.51.176.254`):
* **Документация API на сервере:** `http://153.51.176.254/api/docs/`
* **Админ-панель на сервере:** `http://153.51.176.254/admin/`

### Как работает автоматический деплой (`.github/workflows/ci-cd.yml`)
1. В **GitHub Secrets** добавлены переменные `SERVER_HOST`, `SERVER_USER`, `SSH_PRIVATE_KEY` и `STRIPE_API_KEY`.
2. При каждом `push` и `pull_request` этап **`test-and-lint`** запускает линтер `flake8` и тесты Django с сервисами PostgreSQL и Redis.
3. Этап **`build-docker`** проверяет корректность сборки Docker-образа (`docker build`).
4. При успешных проверках на `push` этап **`deploy`** подключается к серверу по SSH, обновляет код ветки и перезапускает контейнеры командой `docker compose up -d --build`.

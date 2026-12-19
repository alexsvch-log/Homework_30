# LMS Backend (Django REST Framework)

Бэкенд-приложение для платформы онлайн-обучения (курсы, уроки, подписки, оплата через Stripe и фоновые рассылки на Celery). Проект упакован в Docker, развёрнут на облачном сервере (Yandex Cloud) с использованием Gunicorn + Nginx и настроенным CI/CD в GitHub Actions.

## Стек технологий
* **Python 3.12+**, **Django**, **Django REST Framework**
* **PostgreSQL 16** — основная база данных
* **Redis 7** — брокер сообщений и хранилище результатов
* **Celery & Celery Beat** — асинхронные и периодические задачи (`DatabaseScheduler`)
* **Gunicorn & Nginx** — WSGI-сервер и обратный прокси для продакшена
* **Poetry** — управление зависимостями
* **Docker & Docker Compose** — контейнеризация и оркестрация сервисов
* **GitHub Actions** — автоматическое тестирование, линтинг (`flake8`) и деплой (CI/CD)

---

## Продакшен-сервер (Yandex Cloud)
Проект развёрнут на виртуальной машине Ubuntu 24.04 LTS:
* **Публичный IP-адрес сервера:** `http://153.51.176.254`
* **Документация API (Swagger / ReDoc):** `http://153.51.176` и `http://153.51.176`
* **Административная панель:** `http://153.51.176`

### Архитектура на сервере
* **Фаервол (`ufw`):** закрыты все неиспользуемые порты; открыты только `22` (SSH), `80` (HTTP) и `443` (HTTPS).
* **Nginx:** принимает входящие запросы на порту `80`, напрямую отдаёт статические (`/static/`) и медиа (`/media/`) файлы, а динамические запросы проксирует на локальный Gunicorn (`127.0.0.1:8000`).
* **Systemd-службы:** настроены юниты `gunicorn.service`, `celery.service` и `celerybeat.service` для автоматического запуска при старте системы и перезапуска при сбоях.

---

## CI/CD (GitHub Actions)
Пайплайн описан в `.github/workflows/ci-cd.yml` и запускается автоматически при `push` и `pull_request`:
1. **`test-and-lint`:** поднимает сервисы PostgreSQL и Redis, проверяет стиль кода через `flake8` и запускает тесты Django (`python manage.py test`).
2. **`deploy`:** при успешном прохождении проверок в ветке `push` подключается к серверу по SSH, подтягивает изменения (`git pull`), обновляет зависимости, применяет миграции, собирает статику и перезапускает службы `gunicorn`, `celery` и `celerybeat`.

---

## Локальный запуск через Docker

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

| Переменная | Описание | Пример значения (Docker) |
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
```bash
docker compose up -d --build
```

### 4. Создание суперпользователя (опционально)
```bash
docker compose exec backend python manage.py createsuperuser
```

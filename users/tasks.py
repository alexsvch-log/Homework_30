from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from users.models import User


@shared_task
def deactivate_inactive_users():
    """Блокирует пользователей, которые не заходили в систему более 30 дней."""
    month_ago = timezone.now() - timedelta(days=30)
    inactive_users = User.objects.filter(
        last_login__lt=month_ago,
        is_active=True,
        is_superuser=False,
    )
    inactive_users.update(is_active=False)
# Обратить внимание: .update(is_active=False) делает всё одним быстрым SQL-запросом в базу без лишних циклов;
# а last_login__lt=month_ago в Django ORM автоматически исключает пользователей с last_login=None,
# которые только зарегистрировались и ещё ни разу не логинились.

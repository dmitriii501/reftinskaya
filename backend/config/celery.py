import os
from celery import Celery
from celery.schedules import crontab

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('reft')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Периодические задачи (Celery Beat)
app.conf.beat_schedule = {
    'update-employee-statuses': {
        'task': 'apps.core.tasks.update_employee_statuses',
        'schedule': crontab(hour=0, minute=0),  # Каждый день в полночь
    },
    'check-document-expiry': {
        'task': 'apps.core.tasks.check_document_expiry',
        'schedule': crontab(hour=1, minute=0),  # Каждый день в 01:00
    },
    'update-plan-statuses': {
        'task': 'apps.core.tasks.update_plan_statuses',
        'schedule': crontab(hour=2, minute=0),  # Каждый день в 02:00
    },
    'notify-upcoming-plans': {
        'task': 'apps.core.tasks.notify_upcoming_plans',
        'schedule': crontab(hour=8, minute=0),  # Каждый день в 08:00
    },
}

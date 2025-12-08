"""
Celery задачи для автоматических действий
"""
from celery import shared_task
from django.utils import timezone
from datetime import date, timedelta
from apps.employees.models import Employee
from apps.factory_plan.models import ProductionPlan
from apps.notifications.models import Notification
from apps.employees.models import EmployeeDocument


@shared_task
def update_employee_statuses():
    """
    Автоматическое обновление статусов сотрудников
    Выполняется ежедневно
    """
    employees = Employee.objects.filter(is_archived=False)
    updated_count = 0
    
    for employee in employees:
        old_status = employee.status
        employee.update_status()
        if old_status != employee.status:
            updated_count += 1
    
    return f"Обновлено статусов: {updated_count}"


@shared_task
def check_document_expiry():
    """
    Проверка сроков действия документов
    Выполняется ежедневно
    """
    today = date.today()
    # Документы, срок действия которых истекает в ближайшие 30 дней
    expiring_soon = EmployeeDocument.objects.filter(
        expiry_date__gte=today,
        expiry_date__lte=today + timedelta(days=30)
    )
    
    notifications_created = 0
    for document in expiring_soon:
        # Создать уведомление для HR-специалистов
        from apps.authentication.models import Role
        try:
            hr_role = Role.objects.get(name='outsourcing_hr')
            hr_users = hr_role.users.all()
            
            for hr_user in hr_users:
                Notification.objects.get_or_create(
                    user=hr_user,
                    notification_type='document_expiry',
                    related_object_type='employee_document',
                    related_object_id=document.id,
                    defaults={
                        'title': 'Срок действия документа истекает',
                        'message': f'Документ {document.get_document_type_display()} сотрудника {document.employee.get_full_name()} истекает {document.expiry_date}',
                    }
                )
                notifications_created += 1
        except Role.DoesNotExist:
            pass
    
    return f"Создано уведомлений: {notifications_created}"


@shared_task
def update_plan_statuses():
    """
    Автоматическое обновление статусов планов
    Выполняется ежедневно
    """
    today = date.today()
    
    # Планы, которые должны быть завершены
    completed_plans = ProductionPlan.objects.filter(
        status__in=['in_progress', 'sent'],
        end_date__lt=today
    )
    
    completed_count = completed_plans.update(status='completed')
    
    return f"Завершено планов: {completed_count}"


@shared_task
def notify_upcoming_plans():
    """
    Уведомление о планах, которые начинаются через 2 дня
    Выполняется ежедневно
    """
    today = date.today()
    target_date = today + timedelta(days=2)
    
    # Планы, которые начинаются через 2 дня
    upcoming_plans = ProductionPlan.objects.filter(
        start_date=target_date,
        status='sent'
    )
    
    notifications_created = 0
    for plan in upcoming_plans:
        # Уведомление мастерам от Фабрики
        from apps.authentication.models import Role
        try:
            master_role = Role.objects.get(name='factory_master')
            masters = master_role.users.all()
            
            for master in masters:
                Notification.objects.get_or_create(
                    user=master,
                    notification_type='task_reminder',
                    related_object_type='production_plan',
                    related_object_id=plan.id,
                    defaults={
                        'title': 'План начинается через 2 дня',
                        'message': f'План {plan.plan_id} начинается {plan.start_date}',
                    }
                )
                notifications_created += 1
        except Role.DoesNotExist:
            pass
    
    return f"Создано уведомлений: {notifications_created}"


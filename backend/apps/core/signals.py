"""
Сигналы Django для автоматических действий
"""
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from apps.factory_plan.models import ProductionPlan, ProductionArea, ProductionOperation
from apps.hr_plan.models import HRPlan, HRArea, HROperation
from apps.factory_fact.models import Explanation
from apps.notifications.models import Notification
from apps.employees.models import Employee


@receiver(post_save, sender=ProductionOperation)
def update_production_plan_summary(sender, instance, **kwargs):
    """Автоматический пересчет итогов плана при изменении операций"""
    if instance.area and instance.area.plan:
        instance.area.plan.calculate_summary()


@receiver(post_save, sender=ProductionArea)
def update_production_plan_summary_on_area(sender, instance, **kwargs):
    """Автоматический пересчет итогов плана при изменении участков"""
    if instance.plan:
        instance.plan.calculate_summary()


@receiver(post_save, sender=HROperation)
def update_hr_plan_summary(sender, instance, **kwargs):
    """Автоматический пересчет итогов HR плана"""
    if instance.hr_area and instance.hr_area.hr_plan:
        instance.hr_area.hr_plan.calculate_summary()


@receiver(post_save, sender=HRArea)
def update_hr_plan_summary_on_area(sender, instance, **kwargs):
    """Автоматический пересчет итогов HR плана при изменении участков"""
    if instance.hr_plan:
        instance.hr_plan.calculate_summary()


@receiver(post_save, sender=Explanation)
def notify_on_explanation(sender, instance, created, **kwargs):
    """Отправка уведомления при создании пояснения от Мастера Фабрики"""
    if created:
        # Найти Мастера от Аутсорсера для этого сотрудника
        work_fact = instance.work_fact
        employee = work_fact.outsourcing_operation.employee
        
        # Найти пользователей с ролью "Мастер от Аутсорсера"
        from apps.authentication.models import Role
        try:
            outsourcing_master_role = Role.objects.get(name='outsourcing_master')
            masters = outsourcing_master_role.users.all()
            
            for master in masters:
                Notification.objects.create(
                    user=master,
                    notification_type='explanation',
                    title='Новое пояснение',
                    message=f'Мастер от Фабрики создал пояснение для сотрудника {employee.get_full_name()}',
                    related_object_type='explanation',
                    related_object_id=instance.id
                )
        except Role.DoesNotExist:
            pass


@receiver(post_save, sender='apps.outsourcing_fact.OutsourcingExplanation')
def notify_on_outsourcing_explanation(sender, instance, created, **kwargs):
    """Отправка уведомления при создании пояснения от Мастера Аутсорсера"""
    if created:
        # Найти Мастера от Фабрики
        explanation = instance.explanation
        work_fact = explanation.work_fact
        employee = work_fact.outsourcing_operation.employee
        
        # Найти пользователей с ролью "Мастер от Фабрики"
        from apps.authentication.models import Role
        try:
            factory_master_role = Role.objects.get(name='factory_master')
            masters = factory_master_role.users.all()
            
            for master in masters:
                Notification.objects.create(
                    user=master,
                    notification_type='explanation',
                    title='Новое пояснение от Аутсорсера',
                    message=f'Мастер от Аутсорсера создал пояснение для сотрудника {employee.get_full_name()}',
                    related_object_type='outsourcing_explanation',
                    related_object_id=instance.id
                )
        except Role.DoesNotExist:
            pass


@receiver(pre_save, sender=ProductionPlan)
def update_status_on_edit(sender, instance, **kwargs):
    """Изменение статуса при редактировании отправленного плана"""
    if instance.pk:
        try:
            old_instance = ProductionPlan.objects.get(pk=instance.pk)
            # Если план был отправлен и редактируется, меняем статус на "В доработке"
            if old_instance.status == 'sent' and instance.status == 'sent':
                # Проверяем изменения
                if (old_instance.start_date != instance.start_date or
                    old_instance.end_date != instance.end_date):
                    instance.status = 'in_progress'
        except ProductionPlan.DoesNotExist:
            pass


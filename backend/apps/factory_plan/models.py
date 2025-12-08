from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from apps.authentication.models import User
from apps.core.utils import generate_plan_id


class ProductionPlan(models.Model):
    """План потребности в персонале от Фабрики"""
    STATUS_CHOICES = [
        ('in_progress', 'В доработке'),
        ('sent', 'Отправлено'),
        ('completed', 'Завершен'),
    ]
    
    plan_id = models.CharField(max_length=50, unique=True, verbose_name=_('ID плана'))
    start_date = models.DateField(verbose_name=_('Дата начала'))
    end_date = models.DateField(verbose_name=_('Дата окончания'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress', verbose_name=_('Статус'))
    
    # Отправитель и получатель
    sender = models.ForeignKey(User, on_delete=models.PROTECT, related_name='sent_production_plans', verbose_name=_('Отправитель'))
    sender_position = models.CharField(max_length=200, blank=True, verbose_name=_('Должность отправителя'))
    receiver = models.ForeignKey(User, on_delete=models.PROTECT, related_name='received_production_plans', null=True, blank=True, verbose_name=_('Получатель'))
    receiver_position = models.CharField(max_length=200, blank=True, verbose_name=_('Должность получателя'))
    
    # Фиксация даты/времени отправки
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Дата отправки'))
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('План производства')
        verbose_name_plural = _('Планы производства')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"План {self.plan_id} ({self.start_date} - {self.end_date})"
    
    def save(self, *args, **kwargs):
        # Автогенерация уникального ID при создании
        if not self.plan_id:
            self.plan_id = generate_plan_id()
            # Проверка на уникальность
            while ProductionPlan.objects.filter(plan_id=self.plan_id).exists():
                self.plan_id = generate_plan_id()
        
        # Автоподстановка должности отправителя
        if not self.sender_position and self.sender and self.sender.role:
            self.sender_position = self.sender.role.get_name_display()
        
        super().save(*args, **kwargs)
    
    def can_be_edited(self):
        """Проверка возможности редактирования"""
        return self.status != 'completed'
    
    def can_be_deleted(self):
        """Проверка возможности удаления"""
        return self.sent_at is None
    
    def send_to_hr(self, receiver_user):
        """Отправка плана HR"""
        if not self.can_be_sent():
            raise ValueError("Не все поля заполнены")
        
        self.receiver = receiver_user
        if receiver_user.role:
            self.receiver_position = receiver_user.role.get_name_display()
        self.status = 'sent'
        self.sent_at = timezone.now()
        self.save()
    
    def can_be_sent(self):
        """Проверка возможности отправки"""
        # Проверка заполненности всех полей
        if not self.start_date or not self.end_date:
            return False
        if not self.areas.exists():
            return False
        # Проверка что все операции заполнены
        for area in self.areas.all():
            if not area.operations.exists():
                return False
        return True
    
    def calculate_summary(self):
        """Автоматический расчет итогов плана"""
        total_personnel = sum(
            op.personnel_count 
            for area in self.areas.all() 
            for op in area.operations.all()
        )
        total_areas = self.areas.count()
        total_operations = sum(area.operations.count() for area in self.areas.all())
        
        summary, created = ProductionPlanSummary.objects.get_or_create(plan=self)
        summary.total_personnel = total_personnel
        summary.total_areas = total_areas
        summary.total_operations = total_operations
        summary.save()
        return summary


class ProductionArea(models.Model):
    """Участок производства"""
    plan = models.ForeignKey(ProductionPlan, on_delete=models.CASCADE, related_name='areas', verbose_name=_('План'))
    name = models.CharField(max_length=200, verbose_name=_('Название участка'))
    order = models.IntegerField(default=0, verbose_name=_('Порядок'))
    
    class Meta:
        verbose_name = _('Участок')
        verbose_name_plural = _('Участки')
        ordering = ['order', 'name']
    
    def __str__(self):
        return f"{self.plan.plan_id} - {self.name}"


class ProductionOperation(models.Model):
    """Операция на участке"""
    area = models.ForeignKey(ProductionArea, on_delete=models.CASCADE, related_name='operations', verbose_name=_('Участок'))
    name = models.CharField(max_length=200, verbose_name=_('Название операции'))
    personnel_count = models.IntegerField(default=0, verbose_name=_('Количество персонала'))
    order = models.IntegerField(default=0, verbose_name=_('Порядок'))
    
    class Meta:
        verbose_name = _('Операция')
        verbose_name_plural = _('Операции')
        ordering = ['order', 'name']
    
    def __str__(self):
        return f"{self.area.name} - {self.name}"


class ProductionPlanSummary(models.Model):
    """Итоги плана (автоматический расчет)"""
    plan = models.OneToOneField(ProductionPlan, on_delete=models.CASCADE, related_name='summary', verbose_name=_('План'))
    total_personnel = models.IntegerField(default=0, verbose_name=_('Всего персонала'))
    total_areas = models.IntegerField(default=0, verbose_name=_('Всего участков'))
    total_operations = models.IntegerField(default=0, verbose_name=_('Всего операций'))
    calculated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Итоги плана')
        verbose_name_plural = _('Итоги планов')
    
    def __str__(self):
        return f"Итоги плана {self.plan.plan_id}"


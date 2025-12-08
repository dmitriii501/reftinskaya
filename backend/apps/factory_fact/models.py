from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import date, datetime, time
from apps.authentication.models import User
from apps.outsourcing_plan.models import OutsourcingPlan, OutsourcingOperation
from apps.core.utils import generate_explanation_id


class WorkFact(models.Model):
    """Фактическая работа персонала (фиксация Мастером от Фабрики)"""
    outsourcing_operation = models.ForeignKey(OutsourcingOperation, on_delete=models.PROTECT, related_name='work_facts', verbose_name=_('Операция'))
    work_date = models.DateField(verbose_name=_('Дата работы'))
    
    # Время работы
    start_time = models.TimeField(null=True, blank=True, verbose_name=_('Время начала'))
    end_time = models.TimeField(null=True, blank=True, verbose_name=_('Время окончания'))
    
    # Перестановка на другую операцию
    moved_to_operation = models.ForeignKey(OutsourcingOperation, on_delete=models.SET_NULL, null=True, blank=True, related_name='moved_work_facts', verbose_name=_('Перемещен на операцию'))
    
    # Штрафы
    penalty_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name=_('Сумма штрафа'))
    penalty_reason = models.TextField(blank=True, verbose_name=_('Причина штрафа'))
    
    # Фиксация создателя
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_work_facts', verbose_name=_('Создано'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Факт работы')
        verbose_name_plural = _('Факты работы')
        ordering = ['-work_date', '-created_at']
        unique_together = [['outsourcing_operation', 'work_date']]
        indexes = [
            models.Index(fields=['work_date', 'outsourcing_operation']),
        ]
    
    def __str__(self):
        return f"{self.outsourcing_operation.employee} - {self.work_date}"
    
    def clean(self):
        """Валидация данных"""
        # Проверка что дата не в будущем (для создания пояснений)
        if self.work_date > date.today():
            raise ValidationError({'work_date': 'Нельзя фиксировать работу за будущую дату'})
        
        # Проверка времени
        if self.start_time and self.end_time:
            if self.end_time <= self.start_time:
                raise ValidationError({'end_time': 'Время окончания должно быть позже времени начала'})
    
    def can_be_edited(self):
        """Проверка возможности редактирования"""
        # Редактирование только для текущих/будущих дат
        today = date.today()
        return self.work_date >= today
    
    def save(self, *args, **kwargs):
        # Валидация перед сохранением
        self.full_clean()
        
        # При перестановке сотрудника на другую операцию
        if self.moved_to_operation:
            # Обновление операции для последующих дней
            # Это должно обрабатываться в сигналах или задачах
            pass
        
        super().save(*args, **kwargs)


class Explanation(models.Model):
    """Пояснения к фактам работы"""
    work_fact = models.ForeignKey(WorkFact, on_delete=models.CASCADE, related_name='explanations', verbose_name=_('Факт работы'))
    explanation_id = models.CharField(max_length=50, unique=True, verbose_name=_('ID пояснения'))
    text = models.TextField(verbose_name=_('Текст пояснения'))
    
    # Фиксация создателя
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_explanations', verbose_name=_('Создано'))
    created_by_position = models.CharField(max_length=200, blank=True, verbose_name=_('Должность создателя'))
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Пояснение')
        verbose_name_plural = _('Пояснения')
        ordering = ['created_at']  # Старые → новые
    
    def __str__(self):
        return f"Пояснение {self.explanation_id} для {self.work_fact}"
    
    def clean(self):
        """Валидация данных"""
        # Пояснения можно создавать только для текущей даты (до 00:00)
        if self.work_fact.work_date < date.today():
            raise ValidationError('Пояснения можно создавать только для текущей даты')
    
    def save(self, *args, **kwargs):
        # Автогенерация уникального ID при создании
        if not self.explanation_id:
            self.explanation_id = generate_explanation_id()
            # Проверка на уникальность
            while Explanation.objects.filter(explanation_id=self.explanation_id).exists():
                self.explanation_id = generate_explanation_id()
        
        # Автоподстановка должности создателя
        if not self.created_by_position and self.created_by and self.created_by.role:
            self.created_by_position = self.created_by.role.get_name_display()
        
        # Валидация перед сохранением
        self.full_clean()
        
        super().save(*args, **kwargs)
        
        # Отправка уведомления Мастеру от Аутсорсера
        # Это будет обработано в сигналах


from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from decimal import Decimal
from apps.authentication.models import User
from apps.employees.models import Employee
from apps.core.utils import generate_booking_id


class AccommodationPlace(models.Model):
    """Место проживания"""
    name = models.CharField(max_length=200, unique=True, verbose_name=_('Название места'))
    address = models.CharField(max_length=500, verbose_name=_('Адрес'))
    capacity = models.IntegerField(default=0, verbose_name=_('Вместимость'))
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00'))], verbose_name=_('Цена за день'))
    is_active = models.BooleanField(default=True, verbose_name=_('Активно'))
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Место проживания')
        verbose_name_plural = _('Места проживания')
        ordering = ['name']
    
    def __str__(self):
        return self.name


class AccommodationBooking(models.Model):
    """Бронь проживания"""
    STATUS_CHOICES = [
        ('not_checked_in', 'Не заехал'),
        ('checked_in', 'Заехал'),
        ('checked_out', 'Выехал'),
    ]
    
    booking_id = models.CharField(max_length=50, unique=True, verbose_name=_('ID брони'))
    place = models.ForeignKey(AccommodationPlace, on_delete=models.PROTECT, related_name='bookings', verbose_name=_('Место'))
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name='accommodations', verbose_name=_('Сотрудник'))
    
    check_in_date = models.DateField(verbose_name=_('Дата заезда'))
    check_out_date = models.DateField(verbose_name=_('Дата выезда'))
    
    # Автоматический расчет стоимости
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name=_('Общая стоимость'))
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_checked_in', verbose_name=_('Статус'))
    
    # Фиксация создателя
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_accommodations', verbose_name=_('Создано'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Бронь проживания')
        verbose_name_plural = _('Брони проживания')
        ordering = ['-created_at']
        unique_together = [['employee', 'check_in_date', 'check_out_date']]  # Один сотрудник - одна бронь в период
    
    def __str__(self):
        return f"Бронь {self.booking_id} - {self.employee} ({self.check_in_date} - {self.check_out_date})"
    
    def clean(self):
        """Валидация данных"""
        if self.check_in_date and self.check_out_date:
            if self.check_out_date < self.check_in_date:
                raise ValidationError({'check_out_date': 'Дата выезда не может быть раньше даты заезда'})
        
        # Проверка что сотрудник нуждается в жилье
        if self.employee and not self.employee.needs_accommodation:
            raise ValidationError({'employee': 'Сотрудник не нуждается в жилье'})
        
        # Проверка пересечений дат
        if self.employee and self.check_in_date and self.check_out_date:
            overlapping = AccommodationBooking.objects.filter(
                employee=self.employee,
                check_in_date__lte=self.check_out_date,
                check_out_date__gte=self.check_in_date
            ).exclude(pk=self.pk if self.pk else None)
            
            if overlapping.exists():
                raise ValidationError('У сотрудника уже есть бронь на этот период')
    
    def save(self, *args, **kwargs):
        # Автогенерация уникального ID при создании
        if not self.booking_id:
            self.booking_id = generate_booking_id()
            # Проверка на уникальность
            while AccommodationBooking.objects.filter(booking_id=self.booking_id).exists():
                self.booking_id = generate_booking_id()
        
        # Валидация перед сохранением
        self.full_clean()
        
        # Автоматический расчет стоимости
        if self.place and self.check_in_date and self.check_out_date:
            days = (self.check_out_date - self.check_in_date).days + 1
            if days > 0:
                self.total_cost = Decimal(str(days)) * self.place.price_per_day
        
        super().save(*args, **kwargs)


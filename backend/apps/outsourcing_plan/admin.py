from django.contrib import admin
from .models import OutsourcingPlan, OutsourcingOperation


@admin.register(OutsourcingPlan)
class OutsourcingPlanAdmin(admin.ModelAdmin):
    list_display = ['hr_plan', 'status', 'sender', 'sent_at', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['hr_plan__production_plan__plan_id']


@admin.register(OutsourcingOperation)
class OutsourcingOperationAdmin(admin.ModelAdmin):
    list_display = ['outsourcing_plan', 'hr_operation', 'employee', 'start_date', 'end_date']
    list_filter = ['outsourcing_plan', 'start_date']
    search_fields = ['employee__first_name', 'employee__last_name']


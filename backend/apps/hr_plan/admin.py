from django.contrib import admin
from .models import HRPlan, HRArea, HROperation, HRPlanSummary


@admin.register(HRPlan)
class HRPlanAdmin(admin.ModelAdmin):
    list_display = ['production_plan', 'status', 'sender', 'sent_at', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['production_plan__plan_id']


@admin.register(HRArea)
class HRAreaAdmin(admin.ModelAdmin):
    list_display = ['hr_plan', 'production_area', 'personnel_count', 'staff_count', 'outsourcing_count']
    list_filter = ['hr_plan']


@admin.register(HROperation)
class HROperationAdmin(admin.ModelAdmin):
    list_display = ['hr_area', 'production_operation', 'personnel_count', 'staff_count', 'outsourcing_count']
    list_filter = ['hr_area__hr_plan']


@admin.register(HRPlanSummary)
class HRPlanSummaryAdmin(admin.ModelAdmin):
    list_display = ['hr_plan', 'total_personnel', 'total_staff', 'total_outsourcing', 'calculated_at']


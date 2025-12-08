from django.contrib import admin
from .models import ProductionPlan, ProductionArea, ProductionOperation, ProductionPlanSummary


@admin.register(ProductionPlan)
class ProductionPlanAdmin(admin.ModelAdmin):
    list_display = ['plan_id', 'start_date', 'end_date', 'status', 'sender', 'sent_at', 'created_at']
    list_filter = ['status', 'created_at', 'start_date']
    search_fields = ['plan_id', 'sender__username']
    date_hierarchy = 'created_at'


@admin.register(ProductionArea)
class ProductionAreaAdmin(admin.ModelAdmin):
    list_display = ['name', 'plan', 'order']
    list_filter = ['plan']
    search_fields = ['name']


@admin.register(ProductionOperation)
class ProductionOperationAdmin(admin.ModelAdmin):
    list_display = ['name', 'area', 'personnel_count', 'order']
    list_filter = ['area__plan']
    search_fields = ['name']


@admin.register(ProductionPlanSummary)
class ProductionPlanSummaryAdmin(admin.ModelAdmin):
    list_display = ['plan', 'total_personnel', 'total_areas', 'total_operations', 'calculated_at']


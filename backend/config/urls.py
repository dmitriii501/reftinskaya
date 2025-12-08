"""
URL configuration for reft project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.authentication.urls')),
    path('api/factory-plan/', include('apps.factory_plan.urls')),
    path('api/hr-plan/', include('apps.hr_plan.urls')),
    path('api/outsourcing-plan/', include('apps.outsourcing_plan.urls')),
    path('api/employees/', include('apps.employees.urls')),
    path('api/accommodation/', include('apps.accommodation.urls')),
    path('api/factory-fact/', include('apps.factory_fact.urls')),
    path('api/outsourcing-fact/', include('apps.outsourcing_fact.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
    path('api/telegram/', include('apps.telegram_bot.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)


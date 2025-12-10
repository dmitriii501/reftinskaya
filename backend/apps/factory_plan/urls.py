from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductionPlanViewSet

router = DefaultRouter()
router.register(r'plans', ProductionPlanViewSet, basename='production-plan')

urlpatterns = [
    path('', include(router.urls)),
]


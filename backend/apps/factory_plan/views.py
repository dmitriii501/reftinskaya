from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import ProductionPlan
from .serializers import ProductionPlanSerializer, ProductionPlanListSerializer
from apps.authentication.models import User


class ProductionPlanViewSet(viewsets.ModelViewSet):
    """
    ViewSet для работы с планами производства
    """
    permission_classes = [IsAuthenticated]
    queryset = ProductionPlan.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ProductionPlanListSerializer
        return ProductionPlanSerializer
    
    def get_queryset(self):
        queryset = ProductionPlan.objects.select_related('sender', 'receiver', 'summary').prefetch_related('areas__operations')
        
        # Фильтрация по статусу
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Фильтрация по отправителю
        sender_id = self.request.query_params.get('sender')
        if sender_id:
            queryset = queryset.filter(sender_id=sender_id)
        
        # Фильтрация по получателю
        receiver_id = self.request.query_params.get('receiver')
        if receiver_id:
            queryset = queryset.filter(receiver_id=receiver_id)
        
        return queryset.order_by('-created_at')
    
    def perform_create(self, serializer):
        # Автоматически устанавливаем отправителя
        serializer.save(sender=self.request.user)
    
    @action(detail=True, methods=['post'])
    def send_to_hr(self, request, pk=None):
        """Отправка плана HR"""
        plan = self.get_object()
        receiver_id = request.data.get('receiver_id')
        
        if not receiver_id:
            return Response(
                {'error': 'Не указан получатель'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            receiver = User.objects.get(pk=receiver_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'Получатель не найден'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if not plan.can_be_sent():
            return Response(
                {'error': 'План не может быть отправлен. Проверьте заполненность всех полей.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            plan.send_to_hr(receiver)
            return Response(
                {'message': 'План успешно отправлен', 'plan': ProductionPlanSerializer(plan).data},
                status=status.HTTP_200_OK
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def calculate_summary(self, request, pk=None):
        """Пересчет итогов плана"""
        plan = self.get_object()
        summary = plan.calculate_summary()
        return Response(
            {'message': 'Итоги пересчитаны', 'summary': ProductionPlanSerializer(plan).data['summary']},
            status=status.HTTP_200_OK
        )


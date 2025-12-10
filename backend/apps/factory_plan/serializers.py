from rest_framework import serializers
from .models import ProductionPlan, ProductionArea, ProductionOperation, ProductionPlanSummary
from apps.authentication.serializers import UserSerializer


class ProductionOperationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductionOperation
        fields = ['id', 'name', 'personnel_count', 'order']
        read_only_fields = ['id']


class ProductionAreaSerializer(serializers.ModelSerializer):
    operations = ProductionOperationSerializer(many=True, required=False)
    
    class Meta:
        model = ProductionArea
        fields = ['id', 'name', 'order', 'operations']
        read_only_fields = ['id']


class ProductionPlanSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductionPlanSummary
        fields = ['total_personnel', 'total_areas', 'total_operations', 'calculated_at']
        read_only_fields = ['total_personnel', 'total_areas', 'total_operations', 'calculated_at']


class ProductionPlanSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    receiver = UserSerializer(read_only=True)
    areas = ProductionAreaSerializer(many=True, required=False)
    summary = ProductionPlanSummarySerializer(read_only=True)
    class Meta:
        model = ProductionPlan
        fields = [
            'id', 'plan_id', 'start_date', 'end_date', 'status',
            'sender', 'sender_position', 'receiver', 'receiver_position',
            'sent_at', 'created_at', 'updated_at', 'areas', 'summary'
        ]
        read_only_fields = ['id', 'plan_id', 'sender', 'sender_position', 'receiver_position', 'sent_at', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        areas_data = validated_data.pop('areas', [])
        request = self.context.get('request')
        
        if request and request.user:
            validated_data['sender'] = request.user
        
        plan = ProductionPlan.objects.create(**validated_data)
        
        # Создаем участки и операции
        for area_data in areas_data:
            operations_data = area_data.pop('operations', [])
            area = ProductionArea.objects.create(plan=plan, **area_data)
            
            for operation_data in operations_data:
                ProductionOperation.objects.create(area=area, **operation_data)
        
        # Рассчитываем итоги
        plan.calculate_summary()
        
        return plan
    
    def update(self, instance, validated_data):
        areas_data = validated_data.pop('areas', None)
        
        # Обновляем основные поля
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Обновляем участки и операции если они переданы
        if areas_data is not None:
            # Удаляем старые участки (и операции каскадно)
            instance.areas.all().delete()
            
            # Создаем новые
            for area_data in areas_data:
                operations_data = area_data.pop('operations', [])
                area = ProductionArea.objects.create(plan=instance, **area_data)
                
                for operation_data in operations_data:
                    ProductionOperation.objects.create(area=area, **operation_data)
            
            # Пересчитываем итоги
            instance.calculate_summary()
        
        return instance


class ProductionPlanListSerializer(serializers.ModelSerializer):
    """Упрощенный сериализатор для списка планов"""
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    receiver_name = serializers.CharField(source='receiver.get_full_name', read_only=True)
    summary = ProductionPlanSummarySerializer(read_only=True)
    
    class Meta:
        model = ProductionPlan
        fields = [
            'id', 'plan_id', 'start_date', 'end_date', 'status',
            'sender_name', 'receiver_name', 'sent_at', 'created_at', 'summary'
        ]


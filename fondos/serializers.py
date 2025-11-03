from rest_framework import serializers
from .models import Docente, Carrera, FondoTiempo, CategoriaFuncion, Actividad


class DocenteSerializer(serializers.ModelSerializer):
    nombre_completo = serializers.ReadOnlyField()
    
    class Meta:
        model = Docente
        fields = '__all__'


class CarreraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Carrera
        fields = '__all__'


class ActividadSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source='categoria.get_tipo_display', read_only=True)
    
    class Meta:
        model = Actividad
        fields = ['id', 'categoria', 'categoria_nombre', 'detalle', 'horas_semana', 
                  'horas_año', 'evidencias', 'orden']


class CategoriaFuncionSerializer(serializers.ModelSerializer):
    actividades = ActividadSerializer(many=True, read_only=True)
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    
    class Meta:
        model = CategoriaFuncion
        fields = ['id', 'fondo_tiempo', 'tipo', 'tipo_display', 'total_horas', 
                  'porcentaje', 'actividades']


class FondoTiempoSerializer(serializers.ModelSerializer):
    docente_nombre = serializers.CharField(source='docente.nombre_completo', read_only=True)
    carrera_nombre = serializers.CharField(source='carrera.nombre', read_only=True)
    categorias = CategoriaFuncionSerializer(many=True, read_only=True)
    porcentaje_completado = serializers.ReadOnlyField()
    horas_disponibles = serializers.ReadOnlyField()
    
    class Meta:
        model = FondoTiempo
        fields = '__all__'


class FondoTiempoListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listados"""
    docente_nombre = serializers.CharField(source='docente.nombre_completo', read_only=True)
    carrera_nombre = serializers.CharField(source='carrera.nombre', read_only=True)
    porcentaje_completado = serializers.ReadOnlyField()
    
    class Meta:
        model = FondoTiempo
        fields = ['id', 'docente', 'docente_nombre', 'carrera', 'carrera_nombre', 
                  'gestion', 'asignatura', 'total_asignado', 'horas_efectivas', 
                  'porcentaje_completado', 'estado']
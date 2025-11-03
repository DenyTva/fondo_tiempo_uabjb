from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Docente, Carrera, FondoTiempo, CategoriaFuncion, Actividad
from .serializers import (
    DocenteSerializer, CarreraSerializer, FondoTiempoSerializer,
    FondoTiempoListSerializer, CategoriaFuncionSerializer, ActividadSerializer
)
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth.models import User


class DocenteViewSet(viewsets.ModelViewSet):
    queryset = Docente.objects.all()
    serializer_class = DocenteSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombres', 'apellido_paterno', 'apellido_materno', 'ci']
    ordering_fields = ['apellido_paterno', 'nombres']
    ordering = ['apellido_paterno']


class CarreraViewSet(viewsets.ModelViewSet):
    queryset = Carrera.objects.filter(activo=True)
    serializer_class = CarreraSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nombre', 'codigo', 'facultad']


class FondoTiempoViewSet(viewsets.ModelViewSet):
    queryset = FondoTiempo.objects.select_related('docente', 'carrera').prefetch_related('categorias__actividades')
    serializer_class = FondoTiempoSerializer
    
    def get_serializer_class(self):
        if self.action == 'list':
            return FondoTiempoListSerializer
        return FondoTiempoSerializer
    
    @action(detail=False, methods=['get'])
    def comparar(self, request):
        """Endpoint para comparar fondos de tiempo entre gestiones"""
        docente_id = request.query_params.get('docente')
        gestion1 = request.query_params.get('gestion1')
        gestion2 = request.query_params.get('gestion2')
        
        if not all([docente_id, gestion1, gestion2]):
            return Response({
                'error': 'Se requieren los parámetros: docente, gestion1, gestion2'
            }, status=400)
        
        fondos = FondoTiempo.objects.filter(
            docente_id=docente_id,
            gestion__in=[gestion1, gestion2]
        ).select_related('docente', 'carrera').prefetch_related('categorias__actividades')
        
        serializer = self.get_serializer(fondos, many=True)
        return Response(serializer.data)


class CategoriaFuncionViewSet(viewsets.ModelViewSet):
    queryset = CategoriaFuncion.objects.all()
    serializer_class = CategoriaFuncionSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['fondo_tiempo', 'tipo']


class ActividadViewSet(viewsets.ModelViewSet):
    queryset = Actividad.objects.all()
    serializer_class = ActividadSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['categoria', 'categoria__fondo_tiempo']
    search_fields = ['detalle', 'evidencias']

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def usuario_actual(request):
    """Retorna la información del usuario actual"""
    user = request.user
    return Response({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'is_staff': user.is_staff,
    })
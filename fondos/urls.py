from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DocenteViewSet, CarreraViewSet, FondoTiempoViewSet,
    CategoriaFuncionViewSet, ActividadViewSet, usuario_actual
)

router = DefaultRouter()
router.register(r'docentes', DocenteViewSet)
router.register(r'carreras', CarreraViewSet)
router.register(r'fondos-tiempo', FondoTiempoViewSet, basename='fondo-tiempo')
router.register(r'categorias', CategoriaFuncionViewSet)
router.register(r'actividades', ActividadViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('usuario/', usuario_actual, name='usuario_actual'),
]
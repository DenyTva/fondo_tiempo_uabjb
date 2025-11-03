from django.contrib import admin
from .models import Docente, Carrera, FondoTiempo, CategoriaFuncion, Actividad

@admin.register(Docente)
class DocenteAdmin(admin.ModelAdmin):
    list_display = ['nombres', 'apellido_paterno', 'apellido_materno', 'ci', 'categoria', 'dedicacion', 'activo']
    list_filter = ['categoria', 'dedicacion', 'activo']
    search_fields = ['nombres', 'apellido_paterno', 'apellido_materno', 'ci']

@admin.register(Carrera)
class CarreraAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'codigo', 'facultad', 'activo']
    list_filter = ['facultad', 'activo']
    search_fields = ['nombre', 'codigo']

@admin.register(FondoTiempo)
class FondoTiempoAdmin(admin.ModelAdmin):
    list_display = ['docente', 'carrera', 'gestion', 'asignatura', 'total_asignado', 'estado']
    list_filter = ['gestion', 'estado', 'carrera']
    search_fields = ['docente__nombres', 'docente__apellido_paterno', 'asignatura']

@admin.register(CategoriaFuncion)
class CategoriaFuncionAdmin(admin.ModelAdmin):
    list_display = ['fondo_tiempo', 'tipo', 'total_horas', 'porcentaje']
    list_filter = ['tipo']

@admin.register(Actividad)
class ActividadAdmin(admin.ModelAdmin):
    list_display = ['detalle', 'categoria', 'horas_semana', 'horas_año']
    list_filter = ['categoria__tipo']
    search_fields = ['detalle']

from .models import PerfilUsuario

@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ['user', 'rol', 'carrera', 'docente', 'activo']
    list_filter = ['rol', 'activo', 'carrera']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']
    
    fieldsets = (
        ('Usuario', {
            'fields': ('user', 'rol', 'activo')
        }),
        ('Relaciones', {
            'fields': ('docente', 'carrera')
        }),
        ('Contacto', {
            'fields': ('telefono',)
        }),
    )
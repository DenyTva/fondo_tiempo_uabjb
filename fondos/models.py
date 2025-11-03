from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError

class Docente(models.Model):
    """Modelo para almacenar información de docentes"""
    
    CATEGORIA_CHOICES = [
        ('catedratico', 'Catedrático'),
        ('adjunto', 'Adjunto'),
        ('asistente', 'Asistente'),
    ]
    
    DEDICACION_CHOICES = [
        ('tiempo_completo', 'Tiempo Completo'),
        ('horario', 'Horario'),
        ('medio_tiempo', 'Medio Tiempo'),
    ]
    
    nombres = models.CharField(max_length=100)
    apellido_paterno = models.CharField(max_length=100)
    apellido_materno = models.CharField(max_length=100, blank=True)
    ci = models.CharField(max_length=20, unique=True, verbose_name="Cédula de Identidad")
    categoria = models.CharField(max_length=20, choices=CATEGORIA_CHOICES)
    dedicacion = models.CharField(max_length=20, choices=DEDICACION_CHOICES)
    email = models.EmailField(blank=True, null=True)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Docente"
        verbose_name_plural = "Docentes"
        verbose_name_plural = "Docentes"
        ordering = ['apellido_paterno', 'apellido_materno', 'nombres']
    
    def __str__(self):
        return f"{self.apellido_paterno} {self.apellido_materno} {self.nombres}"
    
    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellido_paterno} {self.apellido_materno}".strip()


class Carrera(models.Model):
    """Carreras de la universidad"""
    
    nombre = models.CharField(max_length=200, unique=True)
    codigo = models.CharField(max_length=20, unique=True)
    facultad = models.CharField(max_length=200)
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Carrera"
        verbose_name_plural = "Carreras"
        ordering = ['facultad', 'nombre']
    
    def __str__(self):
        return f"{self.nombre} - {self.facultad}"


class FondoTiempo(models.Model):
    """Modelo principal para el fondo de tiempo anual de un docente"""
    
    ESTADO_CHOICES = [
        ('borrador', 'Borrador'),
        ('revision', 'En Revisión'),
        ('validado', 'Validado'),
        ('aprobado', 'Aprobado'),
    ]
    
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE, related_name='fondos_tiempo')
    carrera = models.ForeignKey(Carrera, on_delete=models.CASCADE, related_name='fondos_tiempo')
    gestion = models.IntegerField(validators=[MinValueValidator(2020), MaxValueValidator(2100)])
    asignatura = models.CharField(max_length=200)
    
    # Configuración temporal
    semanas_año = models.IntegerField(default=52)
    horas_semana = models.IntegerField(default=40)
    horas_vacacion = models.IntegerField(default=120)
    horas_feriados = models.IntegerField(default=128)
    contrato_horas = models.IntegerField(default=2080)
    clases_aula_horas = models.IntegerField(default=240)
    funciones_sustantivas_horas = models.IntegerField(default=1124)
    horas_efectivas = models.IntegerField(default=1832)
    
    total_asignado = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='borrador')
    observaciones = models.TextField(blank=True)
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Fondo de Tiempo"
        verbose_name_plural = "Fondos de Tiempo"
        ordering = ['-gestion', 'docente']
        unique_together = ['docente', 'gestion', 'asignatura']
    
    def __str__(self):
        return f"{self.docente.nombre_completo} - {self.gestion} - {self.asignatura}"
    
    @property
    def porcentaje_completado(self):
        if self.horas_efectivas == 0:
            return 0
        return (float(self.total_asignado) / self.horas_efectivas) * 100
    
    @property
    def horas_disponibles(self):
        return self.horas_efectivas - float(self.total_asignado)


class CategoriaFuncion(models.Model):
    """Categorías de funciones sustantivas"""
    
    TIPO_CHOICES = [
        ('docente', 'Docente'),
        ('investigacion', 'Investigación'),
        ('extension', 'Extensión e Interacción Social'),
        ('asesorias', 'Asesorías y Tutorías'),
        ('tribunales', 'Tribunales'),
        ('administrativo', 'Administrativo'),
        ('vida_universitaria', 'Vida Universitaria'),
    ]
    
    fondo_tiempo = models.ForeignKey(FondoTiempo, on_delete=models.CASCADE, related_name='categorias')
    tipo = models.CharField(max_length=30, choices=TIPO_CHOICES)
    total_horas = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    porcentaje = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    class Meta:
        verbose_name = "Categoría de Función"
        verbose_name_plural = "Categorías de Funciones"
        ordering = ['fondo_tiempo', 'tipo']
        unique_together = ['fondo_tiempo', 'tipo']
    
    def __str__(self):
        return f"{self.get_tipo_display()} - {self.total_horas}h ({self.porcentaje}%)"


class Actividad(models.Model):
    """Actividades específicas dentro de cada categoría"""
    
    categoria = models.ForeignKey(CategoriaFuncion, on_delete=models.CASCADE, related_name='actividades')
    detalle = models.CharField(max_length=300)
    horas_semana = models.DecimalField(max_digits=5, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    horas_año = models.DecimalField(max_digits=6, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    evidencias = models.TextField(blank=True)
    orden = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = "Actividad"
        verbose_name_plural = "Actividades"
        ordering = ['categoria', 'orden', 'id']
    
    def __str__(self):
        return f"{self.detalle} - {self.horas_año}h/año"

from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class PerfilUsuario(models.Model):
    """Perfil extendido para usuarios del sistema"""
    
    ROLES = [
        ('admin', 'Administrador'),
        ('director', 'Director de Carrera'),
        ('docente', 'Docente'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    docente = models.OneToOneField(
        Docente, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='usuario',
        help_text="Relacionar con el registro de Docente si el usuario es docente"
    )
    rol = models.CharField(max_length=20, choices=ROLES, default='docente')
    carrera = models.ForeignKey(
        Carrera,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Carrera asignada (para directores)"
    )
    telefono = models.CharField(max_length=20, blank=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Perfil de Usuario"
        verbose_name_plural = "Perfiles de Usuarios"
    
    def __str__(self):
        return f"{self.user.username} - {self.get_rol_display()}"


# Signal para crear perfil automáticamente cuando se crea un usuario
@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    if created:
        PerfilUsuario.objects.create(user=instance, rol='docente')

@receiver(post_save, sender=User)
def guardar_perfil_usuario(sender, instance, **kwargs):
    if hasattr(instance, 'perfil'):
        instance.perfil.save()
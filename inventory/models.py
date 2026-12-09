from django.conf import settings
from django.db import models
import secrets

from django.core.validators import MinValueValidator, MaxValueValidator, MinLengthValidator

class Equipment(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    is_available = models.BooleanField(default=True)


class Usuario(models.Model):
    ADMINISTRADOR = "ADMINISTRADOR"
    RESIDENTE = "RESIDENTE"
    TRABAJADOR = "TRABAJADOR"
    OPERADOR = "OPERADOR"

    ROLES = [
        (ADMINISTRADOR, "Administrador"),
        (RESIDENTE, "Residente"),
        (TRABAJADOR, "Trabajador"),
        (OPERADOR, "Operador"),
    ]

    cuenta = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )
    rut = models.CharField(max_length=12, unique=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20)
    correo = models.EmailField(unique=True)
    estado = models.BooleanField(default=True)
    rol = models.CharField(
        max_length=20,
        choices=ROLES,
        default=RESIDENTE
    )

    def __str__(self):
        return f"{self.nombre} {self.apellido}"


class Terreno(models.Model):
    nombre = models.CharField(max_length=100)
    direccion = models.CharField(max_length=200)
    estado = models.BooleanField(default=True)

    administradores = models.ManyToManyField(
        Usuario,
        blank=True,
        related_name="terrenos_administrados"
    )

    operadores = models.ManyToManyField(
        Usuario,
        blank=True,
        related_name="terrenos_operados",
        limit_choices_to={"rol": "OPERADOR"}
    )

    duracion_invitacion = models.PositiveIntegerField(
        default=30,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(1440)
        ]
    )

    def __str__(self):
        return self.nombre


class Vivienda(models.Model):
    terreno = models.ForeignKey(
        Terreno,
        on_delete=models.PROTECT
    )
    numero = models.PositiveIntegerField()
    estado = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["terreno", "numero"],
                name="vivienda_unica_terreno"
            )
        ]

    def __str__(self):
        return f"{self.terreno} - Vivienda {self.numero}"


class PuntoAcceso(models.Model):
    terreno = models.ForeignKey(
        Terreno,
        on_delete=models.PROTECT
    )
    nombre = models.CharField(max_length=100)
    hora_desde = models.TimeField()
    hora_hasta = models.TimeField()
    estado = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Residente(models.Model):
    PROPIETARIO_ADMIN = "PROPIETARIO_ADMIN"
    PROPIETARIO = "PROPIETARIO"
    ARRENDATARIO = "ARRENDATARIO"

    TIPOS = [
        (PROPIETARIO_ADMIN, "Propietario administrador"),
        (PROPIETARIO, "Propietario"),
        (ARRENDATARIO, "Arrendatario"),
    ]

    vivienda = models.ForeignKey(
        Vivienda,
        on_delete=models.PROTECT
    )
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT
    )
    rol_residente = models.CharField(
        max_length=30,
        choices=TIPOS
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "vivienda"],
                name="residente_unico_vivienda"
            )
        ]

    def __str__(self):
        return f"{self.usuario} - {self.vivienda}"

class Credencial(models.Model):
    terreno = models.ForeignKey(
        Terreno,
        on_delete=models.PROTECT
    )

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT
    )

    uid_rfid = models.CharField(
        max_length=50,
        unique=True
    )

    estado = models.BooleanField(default=True)

    def __str__(self):
        return self.uid_rfid

class AutorizacionAcceso(models.Model):
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT
    )

    acceso = models.ForeignKey(
        PuntoAcceso,
        on_delete=models.PROTECT
    )

    estado = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "acceso"],
                name="autorizacion_unica_usuario_acceso"
            )
        ]

    def __str__(self):
        return f"{self.usuario} - {self.acceso}"

class RegistroAcceso(models.Model):
    RESULTADOS = [
        ("permitido", "Permitido"),
        ("denegado", "Denegado"),
    ]

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    credencial = models.ForeignKey(
        Credencial,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    acceso = models.ForeignKey(
        PuntoAcceso,
        on_delete=models.PROTECT
    )

    fecha_hora = models.DateTimeField(auto_now_add=True)

    medio_acceso = models.CharField(
        max_length=30,
        choices=[
            ("uid", "RFID"),
            ("movil", "Móvil"),
            ("qr", "Código QR"),
        ],
        default="movil"
    )

    resultado = models.CharField(
        max_length=10,
        choices=RESULTADOS
    )

    motivo = models.CharField(max_length=255)

    invitacion = models.ForeignKey(
        "Invitacion",
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    nombre_invitado = models.CharField(
        max_length=150,
        blank=True,
        default=""
    )

    solicitante = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="intentos_invitados"
    )

    def __str__(self):
        return f"{self.usuario} - {self.acceso} - {self.resultado}"

class LectorRFID(models.Model):
    nombre = models.CharField(max_length=100)

    acceso = models.ForeignKey(
        PuntoAcceso,
        on_delete=models.PROTECT
    )

    identificador = models.CharField(
        max_length=50,
        unique=True
    )

    clave_hash = models.CharField(max_length=255)

    estado = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

def generar_codigo_qr():
    return secrets.token_urlsafe(32)


class Invitacion(models.Model):

    solicitante = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name="invitaciones_creadas"
    )

    nombre_invitado = models.CharField(
        max_length=150,
        validators=[MinLengthValidator(3)]
    )

    acceso = models.ForeignKey(
        PuntoAcceso,
        on_delete=models.PROTECT
    )

    codigo_qr = models.CharField(
        max_length=100,
        unique=True,
        default=generar_codigo_qr,
        editable=False
    )

    fecha_emision = models.DateTimeField(
        auto_now_add=True
    )

    duracion_minutos = models.PositiveIntegerField(
        default=30,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(1440)
        ]
    )

    vence_en = models.DateTimeField()

    utilizada = models.BooleanField(default=False)

    fecha_utilizacion = models.DateTimeField(
        null=True,
        blank=True
    )

    revocada = models.BooleanField(default=False)

    def __str__(self):
        return self.nombre_invitado

class HistorialDuracionInvitacion(models.Model):

    terreno = models.ForeignKey(
        Terreno,
        on_delete=models.PROTECT
    )

    invitacion = models.ForeignKey(
        Invitacion,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    modificado_por = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT
    )

    duracion_anterior = models.PositiveIntegerField()

    duracion_nueva = models.PositiveIntegerField()

    fecha_hora = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f"{self.duracion_anterior} - "
            f"{self.duracion_nueva} minutos"
        )
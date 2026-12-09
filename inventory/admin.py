from django.contrib import admin
from .models import Credencial, AutorizacionAcceso, RegistroAcceso

from .models import (
    Equipment,
    Usuario,
    Terreno,
    Vivienda,
    PuntoAcceso,
    Residente
)


admin.site.register(Equipment)
admin.site.register(Usuario)

@admin.register(Terreno)
class TerrenoAdmin(admin.ModelAdmin):
    readonly_fields = ("duracion_invitacion",)

admin.site.register(Vivienda)
admin.site.register(PuntoAcceso)
admin.site.register(Residente)
admin.site.register(Credencial)
admin.site.register(AutorizacionAcceso)

@admin.register(RegistroAcceso)
class RegistroAccesoAdmin(admin.ModelAdmin):
    list_display = (
        "fecha_hora",
        "usuario",
        "acceso",
        "medio_acceso",
        "resultado"
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

from .models import LectorRFID

admin.site.register(LectorRFID)

from .models import Invitacion, HistorialDuracionInvitacion


@admin.register(Invitacion)
class InvitacionAdmin(admin.ModelAdmin):
    list_display = (
        "nombre_invitado",
        "solicitante",
        "acceso",
        "vence_en",
        "utilizada",
        "revocada"
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(HistorialDuracionInvitacion)
class HistorialDuracionAdmin(admin.ModelAdmin):
    list_display = (
        "terreno",
        "modificado_por",
        "duracion_anterior",
        "duracion_nueva",
        "fecha_hora"
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
from rest_framework import serializers

from .models import (
    Equipment,
    Usuario,
    Terreno,
    Vivienda,
    PuntoAcceso,
    Residente,
    Credencial, AutorizacionAcceso, RegistroAcceso,
)


class EquipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipment
        fields = ("id", "code", "name", "is_available")


class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        exclude = ["id"]
        read_only_fields = ("cuenta",)


class TerrenoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Terreno
        exclude = ["id"]


class ViviendaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vivienda
        exclude = ["id"]


class PuntoAccesoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PuntoAcceso
        exclude = ["id"]


class ResidenteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Residente
        exclude = ["id"]
        validators = []

    def validate(self, attrs):
        usuario = attrs.get("usuario")
        vivienda = attrs.get("vivienda")

        if not usuario.estado or not vivienda.estado or not vivienda.terreno.estado:
            raise serializers.ValidationError(
                "La persona, vivienda y terreno deben estar activos."
            )

        if Residente.objects.filter(
            usuario=usuario,
            vivienda=vivienda
        ).exists():
            raise serializers.ValidationError(
                "La persona ya está asignada a esta vivienda."
            )

        return attrs

class CredencialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Credencial
        fields = "__all__"


class AutorizacionAccesoSerializer(serializers.ModelSerializer):
    class Meta:
        model = AutorizacionAcceso
        fields = "__all__"


class RegistroAccesoSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistroAcceso
        fields = "__all__"
        read_only_fields = (
            "id",
            "usuario",
            "credencial",
            "fecha_hora",
            "medio_acceso",
            "resultado",
            "motivo",
        )
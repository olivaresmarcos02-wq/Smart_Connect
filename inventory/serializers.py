from rest_framework import serializers

from .models import (
    Equipment,
    Usuario,
    Terreno,
    Vivienda,
    PuntoAcceso,
    Residente,
    Credencial, AutorizacionAcceso, RegistroAcceso,Invitacion,
)


class EquipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipment
        fields = ("id", "code", "name", "is_available")
        extra_kwargs = {
            "name": {"min_length": 3},
        }


class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        exclude = ["id"]
        read_only_fields = ("cuenta",)
        extra_kwargs = {
            "nombre": {"min_length": 3},
            "apellido": {"min_length": 3},
        }


class TerrenoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Terreno
        exclude = ["id"]
        read_only_fields = ("duracion_invitacion",)
        extra_kwargs = {
            "nombre": {"min_length": 3},
        }

    def validate_administradores(self, administradores):
        if any(u.rol == Usuario.OPERADOR for u in administradores):
            raise serializers.ValidationError(
                "Un operador no puede administrar terrenos."
            )
        return administradores

    def validate_operadores(self, operadores):
        for operador in operadores:
            if operador.rol != Usuario.OPERADOR:
                raise serializers.ValidationError(
                    "La persona debe tener el rol Operador."
                )
        return operadores


class ViviendaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vivienda
        exclude = ["id"]

class PuntoAccesoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PuntoAcceso
        exclude = ["id"]
        extra_kwargs = {
            "nombre": {"min_length": 3},
        }


class ResidenteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Residente
        exclude = ["id"]
        validators = []

    def validate(self, attrs):
        usuario = attrs.get("usuario")
        vivienda = attrs.get("vivienda")
        if usuario.rol in (Usuario.OPERADOR, Usuario.TRABAJADOR):
            raise serializers.ValidationError(
                "Este perfil no admite asignación como residente."
            )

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
        read_only_fields = ("id",)

    def validate(self, attrs):
        if self.instance is not None:
            for campo in ("usuario", "acceso"):
                if (
                    campo in attrs
                    and attrs[campo].pk != getattr(
                        self.instance, campo + "_id"
                    )
                ):
                    raise serializers.ValidationError(
                        "No se puede cambiar el titular ni la puerta."
                    )
        return attrs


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
            "invitacion",
            "nombre_invitado",
            "solicitante",
        )
    def to_representation(self, instance):
        datos = super().to_representation(instance)
        request = self.context.get("request")

        if (
            instance.invitacion_id
            and instance.invitacion.acceso.terreno_id
            != instance.acceso.terreno_id
            and request is not None
            and not request.user.is_superuser
        ):
            datos.update(
                invitacion=None,
                nombre_invitado="",
                solicitante=None
            )

        return datos

class AccesoUIDSerializer(serializers.Serializer):
    uid_rfid = serializers.CharField(max_length=50)
    acceso = serializers.IntegerField(min_value=1)

class CrearInvitacionSerializer(serializers.Serializer):
    nombre_invitado = serializers.CharField(
        min_length=3,
        max_length=150
    )

    acceso = serializers.PrimaryKeyRelatedField(
        queryset=PuntoAcceso.objects.all()
    )

    def validate(self, attrs):
        if "duracion_minutos" in self.initial_data:
            raise serializers.ValidationError(
                "La duración es configurada por el administrador del terreno."
            )

        return attrs


class InvitacionSerializer(serializers.ModelSerializer):

    link_qr = serializers.SerializerMethodField()

    class Meta:
        model = Invitacion
        fields = (
            "id",
            "nombre_invitado",
            "acceso",
            "duracion_minutos",
            "fecha_emision",
            "vence_en",
            "link_qr",
            "codigo_qr",
            "utilizada",
            "revocada"
        )

        read_only_fields = fields

    def get_link_qr(self, obj):
        request = self.context.get("request")
        ruta = f"/api/invitaciones/{obj.pk}/qr/"

        if request:
            return request.build_absolute_uri(ruta)

        return ruta

class CanjeInvitacionSerializer(serializers.Serializer):
    codigo_qr = serializers.CharField(max_length=100)
    acceso = serializers.IntegerField(min_value=1)

class DuracionInvitacionSerializer(serializers.Serializer):
    duracion_minutos = serializers.IntegerField(
        min_value=1,
        max_value=1440
    )

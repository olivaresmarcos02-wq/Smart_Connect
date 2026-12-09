from django.db import IntegrityError, transaction
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.core.exceptions import ValidationError as DjangoValidationError
from django.contrib.auth.hashers import check_password
import io
import qrcode
from datetime import timedelta
from django.utils import timezone
from django.http import HttpResponse
from django.db import transaction

from rest_framework import mixins
from rest_framework.exceptions import PermissionDenied, ValidationError, NotFound
from rest_framework.viewsets import ModelViewSet, GenericViewSet

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny,IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.generics import get_object_or_404

from rest_framework.throttling import AnonRateThrottle
from django.db.models.functions import Now

from .models import (
    Equipment,
    Usuario,
    Terreno,
    Vivienda,
    PuntoAcceso,
    Residente,RegistroAcceso, AutorizacionAcceso,LectorRFID, Credencial,Invitacion,HistorialDuracionInvitacion
)

from .serializers import (
    EquipmentSerializer,
    UsuarioSerializer,
    TerrenoSerializer,
    ViviendaSerializer,
    PuntoAccesoSerializer,
    ResidenteSerializer,
    RegistroAccesoSerializer,
    AccesoUIDSerializer,CrearInvitacionSerializer, InvitacionSerializer,CanjeInvitacionSerializer,DuracionInvitacionSerializer,AutorizacionAccesoSerializer
)

def persona(request):
    return Usuario.objects.filter(
        cuenta=request.user,
        estado=True
    ).first()


def administrador(request):
    p = persona(request)

    if p and p.rol == Usuario.OPERADOR:
        return False

    return request.user.is_superuser or request.user.is_staff


def viviendas_administradas(request):
    p = persona(request)

    if p is None or p.rol == Usuario.OPERADOR:
        return Vivienda.objects.none()

    return Vivienda.objects.filter(
        estado=True,
        terreno__estado=True
    ).filter(
        Q(terreno__administradores=p) |
        Q(
            residente__usuario=p,
            residente__rol_residente=Residente.PROPIETARIO_ADMIN
        )
    ).distinct()


def viviendas_visibles(request):
    p = persona(request)

    if p is None:
        return Vivienda.objects.none()

    return Vivienda.objects.filter(
        estado=True,
        terreno__estado=True
    ).filter(
        Q(pk__in=viviendas_administradas(request)) |
        Q(residente__usuario=p)
    ).distinct()



class EquipmentViewSet(ModelViewSet):
    queryset = Equipment.objects.order_by("id")
    serializer_class = EquipmentSerializer
    ordering_fields = ["id", "code", "name"]
    ordering = ["id"]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)

        if not administrador(request):
            raise PermissionDenied(
                "Solo el administrador general puede gestionar equipos."
            )


class MaestroViewSet(ModelViewSet):

    def get_queryset(self):
        qs = super().get_queryset()

        if administrador(self.request) or self.action != "list":
            return qs

        return qs.filter(
            pk__in=self.visibles()
        ).distinct()

    def get_object(self):
        obj = super().get_object()

        if not administrador(self.request):
            if self.action != "retrieve" or not self.visibles().filter(pk=obj.pk).exists():
                raise PermissionDenied(
                    "No tiene permiso sobre este recurso."
                )

        return obj

    def create(self, request, *args, **kwargs):
        if not administrador(request):
            raise PermissionDenied(
                "Solo el administrador general puede crear maestros."
            )

        return super().create(request, *args, **kwargs)

    def perform_destroy(self, instance):
        try:
            instance.delete()

        except ProtectedError:
            raise ValidationError(
                "No se puede eliminar: existen registros relacionados."
            )


class UsuarioViewSet(MaestroViewSet):
    queryset = Usuario.objects.order_by("id")
    serializer_class = UsuarioSerializer
    ordering_fields = ["id", "nombre", "apellido", "rol"]
    ordering = ["id"]

    def visibles(self):
        p = persona(self.request)

        if p is None:
            return Usuario.objects.none()

        if p.rol == Usuario.OPERADOR:
            return Usuario.objects.filter(
                Q(pk=p.pk) |
                Q(residente__vivienda__terreno__operadores=p) |
                Q(autorizacionacceso__acceso__terreno__operadores=p) |
                Q(terrenos_administrados__operadores=p)
            ).distinct()

        return Usuario.objects.filter(
            Q(pk=p.pk) |
            Q(
                residente__vivienda__in=viviendas_administradas(
                    self.request
                )
            )
        ).distinct()


class TerrenoViewSet(MaestroViewSet):
    queryset = Terreno.objects.order_by("id")
    serializer_class = TerrenoSerializer
    ordering_fields = ["id", "nombre", "direccion"]
    ordering = ["id"]

    def visibles(self):
        p = persona(self.request)

        if p is None:
            return Terreno.objects.none()

        if p.rol == Usuario.OPERADOR:
            return Terreno.objects.filter(
                operadores=p,
                estado=True
            ).distinct()

        return Terreno.objects.filter(
            estado=True
        ).filter(
            Q(administradores=p) |
            Q(vivienda__in=viviendas_visibles(self.request))
        ).distinct()


class ViviendaViewSet(MaestroViewSet):
    queryset = Vivienda.objects.order_by("id")
    serializer_class = ViviendaSerializer
    ordering_fields = ["id", "numero", "terreno"]
    ordering = ["id"]

    def visibles(self):
        p = persona(self.request)

        if p and p.rol == Usuario.OPERADOR:
            return Vivienda.objects.filter(
                terreno__operadores=p,
                terreno__estado=True
            ).distinct()

        return viviendas_visibles(self.request)


class PuntoAccesoViewSet(MaestroViewSet):
    queryset = PuntoAcceso.objects.order_by("id")
    serializer_class = PuntoAccesoSerializer
    ordering_fields = ["id", "nombre", "hora_desde", "hora_hasta"]
    ordering = ["id"]

    def visibles(self):
        p = persona(self.request)

        if p is None:
            return PuntoAcceso.objects.none()

        if p.rol == Usuario.OPERADOR:
            return PuntoAcceso.objects.filter(
                terreno__operadores=p,
                terreno__estado=True
            ).distinct()

        return PuntoAcceso.objects.filter(
            terreno__estado=True
        ).filter(
            Q(terreno__administradores=p) |
            Q(
                terreno__vivienda__in=viviendas_visibles(
                    self.request
                )
            )
        ).distinct()


class ResidenteViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    GenericViewSet
):
    queryset = Residente.objects.order_by("id")
    serializer_class = ResidenteSerializer
    ordering_fields = ["id", "usuario", "vivienda", "rol_residente"]
    ordering = ["id"]

    def visibles(self):
        p = persona(self.request)

        if p is None:
            return Residente.objects.none()

        return Residente.objects.filter(
            Q(vivienda__in=viviendas_administradas(self.request)) |
            Q(
                usuario=p,
                vivienda__in=viviendas_visibles(self.request)
            )
        ).distinct()

    def get_queryset(self):
        if administrador(self.request) or self.action != "list":
            return self.queryset

        return self.visibles().order_by("id")

    def get_object(self):
        obj = super().get_object()

        if not administrador(self.request):
            if not self.visibles().filter(pk=obj.pk).exists():
                raise PermissionDenied(
                    "No tiene permiso sobre este residente."
                )

        return obj

    def create(self, request, *args, **kwargs):

        if not administrador(request):

            try:
                vivienda_id = int(request.data.get("vivienda"))

            except (TypeError, ValueError, OverflowError):
                raise ValidationError({
                    "vivienda": "Indique un identificador válido."
                })

            if not viviendas_administradas(request).filter(
                pk=vivienda_id
            ).exists():
                raise PermissionDenied(
                    "No administra esta vivienda."
                )

            if request.data.get("rol_residente") == Residente.PROPIETARIO_ADMIN:
                raise PermissionDenied(
                    "Solo el administrador general puede conceder este rol."
                )

        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        try:
            with transaction.atomic():
                serializer.save()

        except IntegrityError:
            raise ValidationError(
                "No se pudo guardar la asignación: compruebe que no esté duplicada."
            )



class RegistroAccesoViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    GenericViewSet
):
    queryset = RegistroAcceso.objects.all()
    serializer_class = RegistroAccesoSerializer
    ordering_fields = ["id", "fecha_hora", "resultado", "acceso"]
    ordering = ["-fecha_hora", "-id"]
    

    def perform_create(self, serializer):
        usuario = persona(self.request)

        if usuario is None:
            raise PermissionDenied(
                "No tiene una persona activa asociada."
            )

        acceso = serializer.validated_data["acceso"]

        autorizado = AutorizacionAcceso.objects.filter(
            usuario=usuario,
            acceso=acceso,
            estado=True
        ).exists()

        if not acceso.estado:
            resultado = "denegado"
            motivo = "Punto de acceso deshabilitado."

        elif not acceso.terreno.estado:
            resultado = "denegado"
            motivo = "Terreno deshabilitado."

        elif not autorizado:
            resultado = "denegado"
            motivo = "No tiene autorización para este acceso."

        else:
            resultado = "permitido"
            motivo = "Autorización vigente."

        serializer.save(
            usuario=usuario,
            resultado=resultado,
            motivo=motivo,
            medio_acceso="movil"
        )
    def create(self, request, *args, **kwargs):
        acceso_id = request.data.get("acceso")

        if acceso_id is not None:
            try:
                existe = PuntoAcceso.objects.filter(
                    pk=acceso_id
                ).exists()
            except (ValueError, TypeError):
                existe = True

            if not existe:
                raise NotFound("El punto de acceso no existe.")

        return super().create(request, *args, **kwargs)

    def get_queryset(self):
        if self.request.user.is_superuser:
            queryset = RegistroAcceso.objects.all()

        else:
            usuario = persona(self.request)

            if usuario is None:
                return RegistroAcceso.objects.none()

            alcance = Q(usuario=usuario)

            if usuario.rol != Usuario.OPERADOR:
                alcance |= Q(
                    acceso__terreno__administradores=usuario
                )

            queryset = RegistroAcceso.objects.filter(
                alcance
            ).distinct()

        params = self.request.query_params

        filtros = {
            "persona": "usuario_id",
            "acceso": "acceso_id",
            "resultado": "resultado",
            "desde": "fecha_hora__date__gte",
            "hasta": "fecha_hora__date__lte",
        }

        try:
            for parametro, campo in filtros.items():
                valor = params.get(parametro)

                if valor:
                    queryset = queryset.filter(**{campo: valor})

        except (ValueError, DjangoValidationError):
            raise ValidationError("Filtro inválido.")

        return queryset.order_by("-fecha_hora", "-id")

@api_view(["GET"])
@permission_classes([AllowAny])
def info(request):
    return Response({
        "autor": [
            "Marcos Olivares",
            "Lucas Godoy"
        ],
        "asignatura": "Programación Back End",
        "proyecto": "SmartConnect",
        "descripcion": "Sistema de gestión de terrenos, viviendas y control de accesos.",
        "version": "1.0"
    })

class AccesoUIDView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):

        identificador = request.headers.get("X-Lector-ID")
        clave = request.headers.get("X-Lector-Clave")

        if not identificador or not clave:
            return Response(
                {"detail": "Credenciales del lector requeridas."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        lector = LectorRFID.objects.filter(
            identificador=identificador,
            estado=True
        ).first()

        if lector is None or not check_password(
            clave, lector.clave_hash
        ):
            return Response(
                {"detail": "Credenciales del lector inválidas."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        serializer = AccesoUIDSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uid = serializer.validated_data["uid_rfid"]
        acceso_id = serializer.validated_data["acceso"]

        acceso = PuntoAcceso.objects.filter(
            pk=acceso_id
        ).first()

        if acceso is None:
            return Response(
                {"detail": "El punto de acceso no existe."},
                status=status.HTTP_404_NOT_FOUND
            )

        if lector.acceso_id != acceso.id:
            return Response(
                {"detail": "El lector no está autorizado para este acceso."},
                status=status.HTTP_403_FORBIDDEN
            )

        credencial = Credencial.objects.filter(
            uid_rfid=uid
        ).first()

        usuario = credencial.usuario if credencial else None

        resultado = "denegado"

        if credencial is None:
            motivo = "Credencial desconocida."

        elif not credencial.estado:
            motivo = "Credencial bloqueada."

        elif not usuario.estado:
            motivo = "Usuario deshabilitado."

        elif not acceso.estado:
            motivo = "Punto de acceso deshabilitado."

        elif not acceso.terreno.estado:
            motivo = "Terreno deshabilitado."

        elif credencial.terreno_id != acceso.terreno_id:
            motivo = "Credencial no pertenece al terreno."

        elif not AutorizacionAcceso.objects.filter(
            usuario=usuario,
            acceso=acceso,
            estado=True
        ).exists():
            motivo = "No tiene autorización para este acceso."

        else:
            resultado = "permitido"
            motivo = "Autorización vigente."

        registro = RegistroAcceso.objects.create(
            usuario=usuario,
            credencial=credencial,
            acceso=acceso,
            medio_acceso="uid",
            resultado=resultado,
            motivo=motivo
        )

        return Response(
            RegistroAccesoSerializer(registro).data,
            status=status.HTTP_201_CREATED
        )

class InvitacionView(APIView):

    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):

        usuario = persona(request)

        if usuario is None:
            raise PermissionDenied(
                "No tiene una persona activa asociada."
            )

        serializer = CrearInvitacionSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        acceso = serializer.validated_data["acceso"]

        propietario_autorizado = usuario.rol != Usuario.OPERADOR and Residente.objects.filter(
            usuario=usuario,
            vivienda__terreno=acceso.terreno,
            vivienda__estado=True,
            rol_residente="PROPIETARIO_ADMIN"
        ).exists()

        if not propietario_autorizado:
            raise PermissionDenied(
                "Solo un propietario administrador autorizado puede crear invitaciones."
            )

        if not acceso.estado or not acceso.terreno.estado:
            raise PermissionDenied(
                "El acceso o terreno está deshabilitado."
            )

        tiene_autorizacion = AutorizacionAcceso.objects.filter(
            usuario=usuario,
            acceso=acceso,
            estado=True
        ).exists()

        if not tiene_autorizacion:
            raise PermissionDenied(
                "No tiene autorización para invitar por este acceso."
            )

        duracion = acceso.terreno.duracion_invitacion

        invitacion = Invitacion.objects.create(
            solicitante=usuario,
            nombre_invitado=serializer.validated_data["nombre_invitado"],
            acceso=acceso,
            duracion_minutos=duracion,
            vence_en=timezone.now() + timedelta(
                minutes=duracion
            )
        )

        invitacion.vence_en = (
            invitacion.fecha_emision +
            timedelta(minutes=duracion)
        )

        invitacion.save(update_fields=["vence_en"])

        respuesta = InvitacionSerializer(
            invitacion,
            context={"request": request}
        )

        return Response(
            respuesta.data,
            status=status.HTTP_201_CREATED
        )

class InvitacionQRView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):

        usuario = persona(request)

        invitacion = get_object_or_404(
            Invitacion,
            pk=pk
        )

        if usuario is None:
            raise PermissionDenied(
                "No tiene una persona activa asociada."
            )

        es_solicitante = (
            invitacion.solicitante_id == usuario.id
        )

        es_administrador = es_administrador_terreno(
            usuario,
            invitacion.acceso.terreno
        )

        if not es_solicitante and not es_administrador:
            raise PermissionDenied(
                "No tiene permiso para consultar este QR."
            )

        imagen = qrcode.make(invitacion.codigo_qr)

        archivo = io.BytesIO()
        imagen.save(archivo, format="PNG")

        respuesta = HttpResponse(
            archivo.getvalue(),
            content_type="image/png"
        )

        respuesta["Cache-Control"] = "no-store"

        respuesta["Content-Disposition"] = (
            f'inline; filename="invitacion_{pk}.png"'
        )

        return respuesta

class LimiteCanjeQR(AnonRateThrottle):
    rate = "30/minute"


class CanjeInvitacionView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [LimiteCanjeQR]

    @transaction.atomic
    def post(self, request):

        serializer = CanjeInvitacionSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        codigo = serializer.validated_data["codigo_qr"]
        acceso_id = serializer.validated_data["acceso"]

        actualizado = Invitacion.objects.filter(
            codigo_qr=codigo,
            acceso_id=acceso_id,
            acceso__estado=True,
            acceso__terreno__estado=True,
            utilizada=False,
            revocada=False,
            vence_en__gt=Now()
        ).update(
            utilizada=True,
            fecha_utilizacion=Now()
        )

        acceso = get_object_or_404(
            PuntoAcceso,
            pk=acceso_id
        )

        invitacion = Invitacion.objects.filter(
            codigo_qr=codigo
        ).first()

        resultado = "denegado"

        if actualizado == 1:
            resultado = "permitido"
            motivo = "Invitación vigente."

        elif invitacion is None:
            motivo = "Código QR desconocido."

        elif invitacion.acceso_id != acceso.id:
            motivo = "Invitación no válida para este acceso."

        elif invitacion.revocada:
            motivo = "Invitación revocada."

        elif invitacion.utilizada:
            motivo = "Invitación ya utilizada."

        elif invitacion.vence_en <= timezone.now():
            motivo = "Invitación vencida."

        elif not acceso.estado:
            motivo = "Punto de acceso deshabilitado."

        elif not acceso.terreno.estado:
            motivo = "Terreno deshabilitado."

        else:
            motivo = "Invitación no disponible."

        registro = RegistroAcceso.objects.create(
            usuario=None,
            credencial=None,
            acceso=acceso,
            medio_acceso="qr",
            resultado=resultado,
            motivo=motivo,
            invitacion=invitacion,
            nombre_invitado=(
                invitacion.nombre_invitado
                if invitacion else ""
            ),
            solicitante=(
                invitacion.solicitante
                if invitacion else None
            )
        )

        respuesta = {
            "intento_id": registro.pk,
            "resultado": resultado,
            "motivo": motivo
        }

        if resultado == "permitido":
            respuesta["persona"] = {
                "nombre": invitacion.nombre_invitado,
                "tipo": "invitado"
            }

            respuesta["acceso"] = {
                "id": acceso.pk,
                "nombre": acceso.nombre
            }

            respuesta["invitacion_estado"] = "utilizada"

        return Response(
            respuesta,
            status=status.HTTP_201_CREATED
        )

def es_administrador_terreno(usuario, terreno):
    return (
        usuario is not None
        and usuario.rol != Usuario.OPERADOR
        and terreno.administradores.filter(
            pk=usuario.pk
        ).exists()
    )


class DuracionTerrenoView(APIView):

    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def patch(self, request, pk):

        usuario = persona(request)

        terreno = get_object_or_404(
            Terreno.objects.select_for_update(),
            pk=pk
        )

        if not es_administrador_terreno(usuario, terreno):
            raise PermissionDenied(
                "Solo el administrador del terreno puede modificar la duración."
            )

        serializer = DuracionInvitacionSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        anterior = terreno.duracion_invitacion
        nueva = serializer.validated_data["duracion_minutos"]

        terreno.duracion_invitacion = nueva
        terreno.save(update_fields=["duracion_invitacion"])

        HistorialDuracionInvitacion.objects.create(
            terreno=terreno,
            modificado_por=usuario,
            duracion_anterior=anterior,
            duracion_nueva=nueva
        )

        return Response({
            "terreno": terreno.pk,
            "duracion_anterior": anterior,
            "duracion_minutos": nueva,
            "mensaje": "Duración predeterminada actualizada."
        })


class DuracionInvitacionView(APIView):

    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def patch(self, request, pk):

        usuario = persona(request)

        invitacion = get_object_or_404(
            Invitacion.objects.select_for_update(),
            pk=pk
        )

        terreno = invitacion.acceso.terreno

        if not es_administrador_terreno(usuario, terreno):
            raise PermissionDenied(
                "No tiene permiso para modificar esta invitación."
            )

        if (
            invitacion.utilizada
            or invitacion.revocada
            or invitacion.vence_en <= timezone.now()
        ):
            return Response(
                {"detail": "La invitación ya no está vigente."},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = DuracionInvitacionSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        anterior = invitacion.duracion_minutos
        nueva = serializer.validated_data["duracion_minutos"]

        nuevo_vencimiento = (
            invitacion.fecha_emision
            + timedelta(minutes=nueva)
        )

        if nuevo_vencimiento <= timezone.now():
            return Response(
                {
                    "detail": "La nueva duración dejaría la invitación vencida."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        actualizado = Invitacion.objects.filter(
            pk=invitacion.pk,
            utilizada=False,
            revocada=False,
            vence_en__gt=Now()
        ).update(
            duracion_minutos=nueva,
            vence_en=nuevo_vencimiento
        )

        if actualizado != 1:
            return Response(
                {"detail": "La invitación ya no está disponible."},
                status=status.HTTP_400_BAD_REQUEST
            )

        HistorialDuracionInvitacion.objects.create(
            terreno=terreno,
            invitacion=invitacion,
            modificado_por=usuario,
            duracion_anterior=anterior,
            duracion_nueva=nueva
        )

        invitacion.refresh_from_db()

        return Response(
            InvitacionSerializer(
                invitacion,
                context={"request": request}
            ).data
        )


class RevocarInvitacionView(APIView):

    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, pk):

        usuario = persona(request)

        invitacion = get_object_or_404(
            Invitacion.objects.select_for_update(),
            pk=pk
        )

        if usuario is None:
            raise PermissionDenied(
                "No tiene una persona activa asociada."
            )

        es_solicitante = (
            invitacion.solicitante_id == usuario.pk
        )

        es_administrador = es_administrador_terreno(
            usuario,
            invitacion.acceso.terreno
        )

        if not es_solicitante and not es_administrador:
            raise PermissionDenied(
                "No tiene permiso para revocar esta invitación."
            )

        actualizado = Invitacion.objects.filter(
            pk=invitacion.pk,
            utilizada=False,
            revocada=False,
            vence_en__gt=Now()
        ).update(revocada=True)

        if actualizado != 1:
            return Response(
                {"detail": "La invitación ya no está vigente."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response({
            "id": invitacion.pk,
            "revocada": True,
            "mensaje": "Invitación revocada correctamente."
        })

class AutorizacionAccesoViewSet(ModelViewSet):
    queryset = AutorizacionAcceso.objects.all()
    serializer_class = AutorizacionAccesoSerializer
    ordering_fields = ["id", "usuario", "acceso", "estado"]
    ordering = ["id"]

    def get_queryset(self):
        qs = super().get_queryset()

        if administrador(self.request):
            return qs

        usuario = persona(self.request)

        if usuario is None or usuario.rol == Usuario.OPERADOR:
            return qs.none()

        return qs.filter(
            acceso__terreno__administradores=usuario
        ).distinct()

    def create(self, request, *args, **kwargs):
        usuario = persona(request)

        if not administrador(request) and (
            usuario is None
            or usuario.rol == Usuario.OPERADOR
            or not usuario.terrenos_administrados.exists()
        ):
            raise PermissionDenied(
                "Solo un administrador puede gestionar autorizaciones."
            )

        return super().create(request, *args, **kwargs)

    def comprobar_acceso(self, acceso):
        if not administrador(self.request) and not es_administrador_terreno(
            persona(self.request),
            acceso.terreno
        ):
            raise PermissionDenied(
                "No administra el terreno de este acceso."
            )

    def perform_create(self, serializer):
        acceso = serializer.validated_data["acceso"]
        usuario = serializer.validated_data["usuario"]

        self.comprobar_acceso(acceso)

        if not usuario.estado or not acceso.estado or not acceso.terreno.estado:
            raise ValidationError(
                "La persona, el acceso y el terreno deben estar activos."
            )

        try:
            with transaction.atomic():
                serializer.save()

        except IntegrityError:
            raise ValidationError(
                "Ya existe una autorización para esta persona y acceso."
            )

    def perform_update(self, serializer):
        acceso = serializer.instance.acceso

        self.comprobar_acceso(acceso)

        if serializer.validated_data.get(
            "estado", serializer.instance.estado
        ) and not (
            serializer.instance.usuario.estado
            and acceso.estado
            and acceso.terreno.estado
        ):
            raise ValidationError(
                "No se puede activar una autorización con recursos inactivos."
            )

        serializer.save()

    def perform_destroy(self, instance):
        self.comprobar_acceso(instance.acceso)

        instance.estado = False
        instance.save(update_fields=["estado"])
    
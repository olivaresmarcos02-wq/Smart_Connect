from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from inventory.views import AccesoUIDView,InvitacionView, InvitacionQRView,CanjeInvitacionView,DuracionTerrenoView,DuracionInvitacionView,RevocarInvitacionView

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView
)

from inventory.views import (
    EquipmentViewSet,
    UsuarioViewSet,
    TerrenoViewSet,
    ViviendaViewSet,
    PuntoAccesoViewSet,
    ResidenteViewSet,RegistroAccesoViewSet,info,AutorizacionAccesoViewSet,
)

router = DefaultRouter()

router.register("equipos", EquipmentViewSet, basename="equipment")
router.register("usuarios", UsuarioViewSet)
router.register("terrenos", TerrenoViewSet)
router.register("viviendas", ViviendaViewSet)
router.register("puntos-acceso", PuntoAccesoViewSet)
router.register("residentes", ResidenteViewSet)
router.register("intentos-acceso", RegistroAccesoViewSet)
router.register("autorizaciones", AutorizacionAccesoViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/info/", info),
    path("api/", include(router.urls)),
    path("api/token/", TokenObtainPairView.as_view()),
    path("api/token/refresh/", TokenRefreshView.as_view()),
    path(
        "api/accesos/movil/",
        RegistroAccesoViewSet.as_view({"post": "create"})
    ),
    path("api/accesos/uid/", AccesoUIDView.as_view()),
    path(
        "api/invitaciones/",
        InvitacionView.as_view()
    ),

    path(
        "api/invitaciones/<int:pk>/qr/",
        InvitacionQRView.as_view()
    ),
    path(
        "api/accesos/invitacion/",
        CanjeInvitacionView.as_view()
    ),
    path(
        "api/terrenos/<int:pk>/duracion-invitacion/",
        DuracionTerrenoView.as_view()
    ),

    path(
        "api/invitaciones/<int:pk>/duracion/",
        DuracionInvitacionView.as_view()
    ),

    path(
        "api/invitaciones/<int:pk>/revocar/",
        RevocarInvitacionView.as_view()
    ),
]

handler404 = "inventory.errors.error_404"
handler500 = "inventory.errors.error_500"
handler403 = "inventory.errors.error_403"
handler400 = "inventory.errors.error_400"

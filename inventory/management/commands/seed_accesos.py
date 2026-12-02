from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction

from inventory.models import (
    Usuario,
    Terreno,
    Vivienda,
    PuntoAcceso,
    Residente,
    Credencial,
    AutorizacionAcceso,
    RegistroAcceso,
)


class Command(BaseCommand):
    help = "Genera escenarios de prueba de acceso"

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()

        personas = [
            ("residente_demo", "RESIDENTE", "90000001-4"),
            ("sin_permiso_demo", "RESIDENTE", "90000002-2"),
            ("trabajador_demo", "TRABAJADOR", "90000003-0"),
            ("administrador_demo", "ADMINISTRADOR", "90000004-9"),
        ]

        for username, rol, rut in personas:

            cuenta, creada = User.objects.get_or_create(
                username=username
            )

            if creada:
                cuenta.set_password("SmartDemo2026!")
                cuenta.save()

            Usuario.objects.get_or_create(
                rut=rut,
                defaults={
                    "cuenta": cuenta,
                    "nombre": username,
                    "apellido": "Demo",
                    "telefono": "900000000",
                    "correo": f"{username}@example.com",
                    "estado": True,
                    "rol": rol,
                }
            )
        residente = Usuario.objects.get(
            rut="90000001-4"
        )

        sin_permiso = Usuario.objects.get(
            rut="90000002-2"
        )

        trabajador = Usuario.objects.get(
            rut="90000003-0"
        )

        administrador = Usuario.objects.get(
            rut="90000004-9"
        )

        vivienda = Vivienda.objects.filter(
            estado=True,
            terreno__estado=True
        ).order_by("id").first()

        if vivienda is None:
            self.stdout.write(
                self.style.ERROR("No existen viviendas activas.")
            )
            return

        terreno = vivienda.terreno

        Residente.objects.get_or_create(
            usuario=residente,
            vivienda=vivienda,
            defaults={
                "rol_residente": Residente.PROPIETARIO
            }
        )

        Residente.objects.get_or_create(
            usuario=sin_permiso,
            vivienda=vivienda,
            defaults={
                "rol_residente": Residente.ARRENDATARIO
            }
        )

        terreno.administradores.add(administrador)

        acceso = PuntoAcceso.objects.filter(
            terreno=terreno,
            estado=True
        ).order_by("id").first()

        if acceso is None:
            self.stdout.write(
                self.style.ERROR("No existen accesos activos.")
            )
            return

        AutorizacionAcceso.objects.update_or_create(
            usuario=residente,
            acceso=acceso,
            defaults={"estado": True}
        )

        AutorizacionAcceso.objects.update_or_create(
            usuario=trabajador,
            acceso=acceso,
            defaults={"estado": True}
        )

        AutorizacionAcceso.objects.update_or_create(
            usuario=sin_permiso,
            acceso=acceso,
            defaults={"estado": False}
        )

        Credencial.objects.get_or_create(
            uid_rfid="RFID-DEMO-001",
            defaults={
                "usuario": residente,
                "terreno": terreno,
                "estado": True
            }
        )

        Credencial.objects.get_or_create(
            uid_rfid="RFID-DEMO-002",
            defaults={
                "usuario": trabajador,
                "terreno": terreno,
                "estado": True
            }
        )

        self.stdout.write(f"ID del acceso de prueba: {acceso.id}")
        self.stdout.write(f"ID del terreno de prueba: {terreno.id}")

        self.stdout.write(
            self.style.SUCCESS("Semillas de acceso funcionando")
        )
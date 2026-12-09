from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction
import os
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from inventory.models import LectorRFID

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
            # Propietario administrador autorizado para invitaciones
        Residente.objects.filter(
            usuario=residente,
            vivienda=vivienda
        ).update(
            rol_residente="PROPIETARIO_ADMIN"
        )
        # Terreno de demostración
        terreno_demo = terreno
        acceso_demo = acceso

        # Segunda puerta del mismo terreno
        segundo_acceso, _ = PuntoAcceso.objects.get_or_create(
            terreno=terreno_demo,
            nombre="Puerta peatonal demo",
            defaults={
                "hora_desde": acceso_demo.hora_desde,
                "hora_hasta": acceso_demo.hora_hasta,
                "estado": True
            }
        )

        AutorizacionAcceso.objects.get_or_create(
            usuario=residente,
            acceso=segundo_acceso,
            defaults={"estado": False}
        )

        for numero in range(1, 13):
            RegistroAcceso.objects.get_or_create(
                usuario=residente,
                acceso=acceso_demo,
                medio_acceso="movil",
                motivo=f"Semilla demo {numero:02d}",
                defaults={
                    "resultado": "permitido"
                }
            )

        # Cuenta de operador
        cuenta_operador, creada = User.objects.get_or_create(
            username="operador_demo"
        )

        if creada:
            cuenta_operador.set_password(
                os.environ.get(
                    "DEMO_PASSWORD",
                    "SmartDemo2026!"
                )
            )
            cuenta_operador.save()

        operador, _ = Usuario.objects.update_or_create(
            rut="90000005-7",
            defaults={
                "cuenta": cuenta_operador,
                "nombre": "Operador",
                "apellido": "Demo",
                "telefono": "900000000",
                "correo": "operador_demo@example.com",
                "estado": True,
                "rol": Usuario.OPERADOR
            }
        )

        terreno_demo.operadores.add(operador)

        # Lector RFID simulado
        LectorRFID.objects.get_or_create(
            identificador="LECTOR-001",
            defaults={
                "nombre": "Lector principal",
                "acceso": acceso_demo,
                "clave_hash": make_password(
                    os.environ.get(
                        "DEMO_LECTOR_CLAVE",
                        "LectorDemo2026!"
                    )
                ),
                "estado": True
            }
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Escenarios finales preparados correctamente."
            )
        )

        self.stdout.write(
            f"Primer acceso: {acceso_demo.pk}"
        )

        self.stdout.write(
            f"Segundo acceso: {segundo_acceso.pk}"
        )
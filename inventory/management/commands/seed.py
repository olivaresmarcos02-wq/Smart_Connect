"""Carga reproducible de las cuatro tablas maestras de SmartConnect."""
from collections import Counter
from datetime import time

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from inventory.models import Usuario, Terreno, Vivienda, PuntoAcceso

CANTIDAD = 100


def rut_demo(numero):
    cuerpo = 99_900_000 + numero
    suma = sum(int(digito) * (2 + i % 6)
               for i, digito in enumerate(reversed(str(cuerpo))))
    valor = 11 - suma % 11
    dv = "0" if valor == 11 else "K" if valor == 10 else str(valor)
    return f"{cuerpo}-{dv}"


class Command(BaseCommand):
    help = "Carga 100 registros ficticios por cada una de las cuatro tablas maestras."

    @transaction.atomic
    def handle(self, *args, **options):
        creados = Counter()
        reutilizados = Counter()

        def contar(modelo, nuevo):
            (creados if nuevo else reutilizados)[modelo] += 1

        for numero in range(1, CANTIDAD + 1):
            codigo = f"{numero:03d}"
            # Identificadores estables, compatibles con las versiones anteriores.
            correo = f"sc_seed_{codigo}@example.invalid"
            usuario, nuevo = Usuario.objects.get_or_create(
                rut=rut_demo(numero),
                defaults={
                    "nombre": "Persona",
                    "apellido": f"Demo {codigo}",
                    "telefono": f"+5600000{numero:04d}",
                    "correo": correo,
                    "estado": True,
                },
            )
            if usuario.correo != correo:
                raise CommandError(f"El RUT {usuario.rut} pertenece a otro registro.")
            contar("Usuario", nuevo)

            terreno, nuevo = Terreno.objects.get_or_create(
                nombre=f"SC-DEMO Terreno {codigo}",
                defaults={"direccion": f"Calle Ficticia {numero}", "estado": True},
            )
            contar("Terreno", nuevo)

            vivienda, nuevo = Vivienda.objects.get_or_create(
                terreno=terreno,
                numero=100 + numero,
                defaults={"estado": True},
            )
            contar("Vivienda", nuevo)

            acceso, nuevo = PuntoAcceso.objects.get_or_create(
                terreno=terreno,
                nombre=f"SC-DEMO Acceso {codigo}",
                defaults={"hora_desde": time(8, 0), "hora_hasta": time(22, 0)},
            )
            contar("PuntoAcceso", nuevo)

        for modelo in ("Usuario", "Terreno", "Vivienda", "PuntoAcceso"):
            self.stdout.write(
                f"{modelo}: {creados[modelo]} nuevos, {reutilizados[modelo]} reutilizados"
            )
        self.stdout.write(self.style.SUCCESS("Carga de tablas maestras finalizada."))

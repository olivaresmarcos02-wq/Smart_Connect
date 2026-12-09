from rest_framework.filters import OrderingFilter


class OrdenamientoEstable(OrderingFilter):

    def get_ordering(self, request, queryset, view):
        ordering = super().get_ordering(
            request, queryset, view
        )

        ordering = list(ordering or ["id"])

        if not any(campo.lstrip("-") == "id" for campo in ordering):
            ordering.append("id")

        return ordering
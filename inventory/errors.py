from django.http import JsonResponse


def error_404(request, exception):
    return JsonResponse(
        {"detail": "El recurso solicitado no existe."},
        status=404
    )


def error_500(request):
    return JsonResponse(
        {"detail": "Error interno del servidor."},
        status=500
    )


def error_403(request, exception):
    return JsonResponse(
        {"detail": "No tiene permiso para realizar esta operación."},
        status=403
    )


def error_400(request, exception):
    return JsonResponse(
        {"detail": "Solicitud inválida."},
        status=400
    )
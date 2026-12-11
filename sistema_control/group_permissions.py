from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission


def permisos_asignables(usuario):
    permisos = Permission.objects.filter(
        content_type__app_label='sistema_control',
        content_type__model__in=['proyecto', 'tarea', 'actividad'],
    ).select_related('content_type').order_by('content_type__model', 'codename')

    if usuario.is_superuser:
        return permisos

    autorizados = usuario.get_all_permissions()
    ids = [
        permiso.pk for permiso in permisos
        if f'{permiso.content_type.app_label}.{permiso.codename}' in autorizados
    ]
    return permisos.filter(pk__in=ids)


def usuarios_asignables(usuario):
    usuarios = get_user_model().objects.order_by('username')
    if usuario.is_superuser:
        return usuarios
    return usuarios.filter(is_staff=False, is_superuser=False).exclude(pk=usuario.pk)


def grupo_gestionable(usuario, grupo):
    """Limita las modificaciones a grupos con permisos delegables."""
    return (
        not grupo.permissions.exclude(pk__in=permisos_asignables(usuario)).exists()
        and not grupo.user_set.exclude(pk__in=usuarios_asignables(usuario)).exists()
    )

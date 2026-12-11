from rest_framework.permissions import DjangoModelPermissions


class CrudModelPermissions(DjangoModelPermissions):
    """Exige los permisos de Django correspondientes a cada método HTTP."""

    perms_map = {
        **DjangoModelPermissions.perms_map,
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': ['%(app_label)s.view_%(model_name)s'],
    }

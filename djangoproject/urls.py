from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.urls import include, path, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework.permissions import IsAuthenticated


vista_esquema = get_schema_view(
    openapi.Info(
        title='Sistema de Control de Tareas API',
        default_version='v1.0.0',
        description=(
            'API REST para gestionar proyectos, tareas y actividades. '
            'Las operaciones requieren autenticación y los permisos correspondientes.'
        ),
    ),
    public=True,
    permission_classes=(IsAuthenticated,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    re_path(
        r'^swagger(?P<format>\.json|\.yaml)$',
        vista_esquema.without_ui(cache_timeout=0),
        name='schema-json',
    ),
    path('swagger/', login_required(vista_esquema.with_ui('swagger', cache_timeout=0)), name='swagger'),
    path('redoc/', login_required(vista_esquema.with_ui('redoc', cache_timeout=0)), name='redoc'),
    path('', include('sistema_control.urls')),
]

handler403 = 'sistema_control.views.error_403'
handler404 = 'sistema_control.views.error_404'

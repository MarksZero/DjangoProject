from django.urls import include, path
from rest_framework.routers import DefaultRouter
from . import views, web_views

router = DefaultRouter()
router.register('proyectos', views.ProyectoViewSet)
router.register('tareas', views.TareaViewSet)
router.register('actividades', views.ActividadViewSet)

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('proyectos/', web_views.ProyectoListView.as_view(), name='proyecto-lista'),
    path('proyectos/nuevo/', web_views.ProyectoCreateView.as_view(), name='proyecto-crear'),
    path('proyectos/<int:pk>/', web_views.ProyectoDetailView.as_view(), name='proyecto-detalle'),
    path('proyectos/<int:pk>/editar/', web_views.ProyectoUpdateView.as_view(), name='proyecto-editar'),
    path('proyectos/<int:pk>/eliminar/', web_views.ProyectoDeleteView.as_view(), name='proyecto-eliminar'),
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
]

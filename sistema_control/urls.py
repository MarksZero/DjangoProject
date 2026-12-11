from django.urls import include, path
from rest_framework.routers import DefaultRouter
from . import group_views, views, web_views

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
    path('tareas/', web_views.TareaListView.as_view(), name='tarea-lista'),
    path('tareas/nueva/', web_views.TareaCreateView.as_view(), name='tarea-crear'),
    path('tareas/<int:pk>/', web_views.TareaDetailView.as_view(), name='tarea-detalle'),
    path('tareas/<int:pk>/editar/', web_views.TareaUpdateView.as_view(), name='tarea-editar'),
    path('tareas/<int:pk>/eliminar/', web_views.TareaDeleteView.as_view(), name='tarea-eliminar'),
    path('proyectos/<int:proyecto_pk>/tareas/', web_views.TareaListView.as_view(), name='proyecto-tareas'),
    path('proyectos/<int:proyecto_pk>/tareas/nueva/', web_views.TareaCreateView.as_view(), name='proyecto-tarea-crear'),
    path('actividades/', web_views.ActividadListView.as_view(), name='actividad-lista'),
    path('actividades/nueva/', web_views.ActividadCreateView.as_view(), name='actividad-crear'),
    path('actividades/<int:pk>/', web_views.ActividadDetailView.as_view(), name='actividad-detalle'),
    path('actividades/<int:pk>/editar/', web_views.ActividadUpdateView.as_view(), name='actividad-editar'),
    path('actividades/<int:pk>/eliminar/', web_views.ActividadDeleteView.as_view(), name='actividad-eliminar'),
    path('tareas/<int:tarea_pk>/actividades/', web_views.ActividadListView.as_view(), name='tarea-actividades'),
    path('tareas/<int:tarea_pk>/actividades/nueva/', web_views.ActividadCreateView.as_view(), name='tarea-actividad-crear'),
    path('grupos/', group_views.GrupoListView.as_view(), name='grupo-lista'),
    path('grupos/nuevo/', group_views.GrupoCreateView.as_view(), name='grupo-crear'),
    path('grupos/<int:pk>/', group_views.GrupoDetailView.as_view(), name='grupo-detalle'),
    path('grupos/<int:pk>/editar/', group_views.GrupoUpdateView.as_view(), name='grupo-editar'),
    path('grupos/<int:pk>/eliminar/', group_views.GrupoDeleteView.as_view(), name='grupo-eliminar'),
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
]

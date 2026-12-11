from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Actividad, Proyecto, Tarea


class PermisosCrudTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user('sin_permisos')
        cls.lector = get_user_model().objects.create_user('lector')
        cls.lector.user_permissions.set(Permission.objects.filter(
            content_type__app_label='sistema_control', codename__startswith='view_'
        ))
        cls.proyecto = Proyecto.objects.create(nombre='Proyecto', fecha_inicio='2026-01-01')
        cls.tarea = Tarea.objects.create(proyecto=cls.proyecto, titulo='Tarea')
        cls.actividad = Actividad.objects.create(tarea=cls.tarea, descripcion='Avance')

    def test_web_sin_permisos_y_solo_lectura(self):
        for usuario, esperado in [(self.usuario, 403), (self.lector, 200)]:
            self.client.force_login(usuario)
            for modelo, objeto in [('proyecto', self.proyecto), ('tarea', self.tarea), ('actividad', self.actividad)]:
                with self.subTest(usuario=usuario.username, modelo=modelo):
                    self.assertEqual(self.client.get(reverse(f'{modelo}-lista')).status_code, esperado)
                    detalle = self.client.get(reverse(f'{modelo}-detalle', args=[objeto.pk]))
                    self.assertEqual(detalle.status_code, esperado)
                    if esperado == 403:
                        self.assertTemplateUsed(detalle, '403.html')
                    else:
                        self.assertNotContains(detalle, f'Editar {modelo}')
                        self.assertNotContains(detalle, f'Eliminar {modelo}')
                    for accion in ['crear', 'editar', 'eliminar']:
                        url = reverse(f'{modelo}-{accion}', args=[] if accion == 'crear' else [objeto.pk])
                        self.assertEqual(self.client.get(url).status_code, 403)
                        self.assertEqual(self.client.post(url, {}).status_code, 403)

    def test_api_sin_permisos_y_solo_lectura(self):
        client = APIClient()
        for usuario, esperado in [(self.usuario, 403), (self.lector, 200)]:
            client.force_authenticate(usuario)
            for recurso, objeto in [('proyectos', self.proyecto), ('tareas', self.tarea), ('actividades', self.actividad)]:
                with self.subTest(usuario=usuario.username, recurso=recurso):
                    lista = f'/api/{recurso}/'
                    detalle = f'{lista}{objeto.pk}/'
                    self.assertEqual(client.get(lista).status_code, esperado)
                    self.assertEqual(client.get(detalle).status_code, esperado)
                    self.assertEqual(client.post(lista, {}, format='json').status_code, 403)
                    self.assertEqual(client.put(detalle, {}, format='json').status_code, 403)
                    self.assertEqual(client.patch(detalle, {}, format='json').status_code, 403)
                    self.assertEqual(client.delete(detalle).status_code, 403)

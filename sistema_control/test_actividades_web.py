from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import Client, TestCase
from django.urls import reverse

from .models import Actividad, Proyecto, Tarea


class ActividadWebTests(TestCase):
    def test_flujo_desde_tarea(self):
        proyecto = Proyecto.objects.create(nombre='Proyecto', fecha_inicio='2026-11-27')
        tarea = Tarea.objects.create(proyecto=proyecto, titulo='Tarea principal')
        otra = Tarea.objects.create(proyecto=proyecto, titulo='Otra tarea')
        Actividad.objects.create(tarea=otra, descripcion='Avance ajeno a la tarea')
        lista = reverse('tarea-actividades', args=[tarea.pk])
        crear = reverse('tarea-actividad-crear', args=[tarea.pk])

        self.assertRedirects(self.client.get(lista), f'/login/?next={lista}')
        client = Client(enforce_csrf_checks=True)
        usuario = get_user_model().objects.create_user('revisor_actividades')
        usuario.user_permissions.set(Permission.objects.filter(content_type__app_label='sistema_control'))
        client.force_login(usuario)
        self.assertContains(client.get(reverse('tarea-detalle', args=[tarea.pk])), lista)
        self.assertNotContains(client.get(lista), 'Avance ajeno a la tarea')
        self.assertContains(client.get(reverse('actividad-lista')), 'Avance ajeno a la tarea')
        self.assertEqual(client.get(crear).context['form'].initial['tarea'], tarea.pk)
        csrf = {'csrfmiddlewaretoken': client.cookies['csrftoken'].value}

        datos = {'tarea': tarea.pk, 'descripcion': 'Primer avance', **csrf}
        response = client.post(crear, datos)
        actividad = Actividad.objects.get(tarea=tarea)
        detalle = reverse('actividad-detalle', args=[actividad.pk])
        self.assertRedirects(response, detalle)
        self.assertContains(client.get(lista), 'Primer avance')

        editar = reverse('actividad-editar', args=[actividad.pk])
        self.assertEqual(client.get(editar).status_code, 200)
        self.assertRedirects(client.post(editar, {**datos, 'descripcion': 'Avance corregido'}), detalle)
        self.assertContains(client.get(detalle), 'Avance corregido')

        eliminar = reverse('actividad-eliminar', args=[actividad.pk])
        self.assertContains(client.get(eliminar), 'Confirmar eliminación')
        self.assertEqual(client.post(eliminar).status_code, 403)
        self.assertTrue(Actividad.objects.filter(pk=actividad.pk).exists())
        self.assertRedirects(client.post(eliminar, csrf), lista)
        self.assertFalse(Actividad.objects.filter(pk=actividad.pk).exists())

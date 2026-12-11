from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from .models import Proyecto, Tarea


class TareaWebTests(TestCase):
    def test_flujo_desde_proyecto(self):
        proyecto = Proyecto.objects.create(nombre='Proyecto principal', fecha_inicio='2026-11-27')
        otro = Proyecto.objects.create(nombre='Otro proyecto', fecha_inicio='2026-11-27')
        Tarea.objects.create(proyecto=otro, titulo='Tarea de otro proyecto')
        lista = reverse('proyecto-tareas', args=[proyecto.pk])
        crear = reverse('proyecto-tarea-crear', args=[proyecto.pk])

        self.assertRedirects(self.client.get(lista), f'/login/?next={lista}')
        usuario = get_user_model().objects.create_user('revisor_tareas')
        usuario.user_permissions.set(Permission.objects.filter(content_type__app_label='sistema_control'))
        self.client.force_login(usuario)
        self.assertContains(self.client.get(reverse('proyecto-detalle', args=[proyecto.pk])), lista)
        self.assertNotContains(self.client.get(lista), 'Tarea de otro proyecto')
        self.assertEqual(self.client.get(crear).context['form'].initial['proyecto'], proyecto.pk)

        datos = {'proyecto': proyecto.pk, 'titulo': 'Revisar el avance', 'estado': 'pendiente', 'prioridad': 'media'}
        response = self.client.post(crear, datos)
        tarea = Tarea.objects.get(proyecto=proyecto)
        detalle = reverse('tarea-detalle', args=[tarea.pk])
        self.assertRedirects(response, detalle)
        self.assertContains(self.client.get(detalle), 'Revisar el avance')
        self.assertContains(self.client.get(lista), 'Revisar el avance')
        self.assertContains(self.client.get(reverse('tarea-lista')), 'Tarea de otro proyecto')

        editar = reverse('tarea-editar', args=[tarea.pk])
        self.assertRedirects(self.client.post(editar, {**datos, 'estado': 'completada'}), detalle)
        self.assertContains(self.client.get(detalle), 'Completada')
        eliminar = reverse('tarea-eliminar', args=[tarea.pk])
        self.assertContains(self.client.get(eliminar), 'Confirmar eliminación')
        self.assertTrue(Tarea.objects.filter(pk=tarea.pk).exists())
        self.assertRedirects(self.client.post(eliminar), lista)
        self.assertFalse(Tarea.objects.filter(pk=tarea.pk).exists())

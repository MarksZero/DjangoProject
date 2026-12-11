from django.conf import settings
from django.contrib.auth import SESSION_KEY, get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import Client, TestCase
from django.urls import reverse


class AutenticacionSesionesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.clave = 'Clave-local-evaluacion-827!'
        cls.usuario = get_user_model().objects.create_user(
            username='usuario_sesion', password=cls.clave
        )
        cls.usuario.user_permissions.add(Permission.objects.get(
            content_type__app_label='sistema_control', codename='view_proyecto'
        ))

    def test_recurso_protegido_redirige_al_login(self):
        url = reverse('proyecto-lista')
        self.assertRedirects(self.client.get(url), reverse('login') + '?next=' + url)

    def test_login_invalido_no_crea_sesion(self):
        respuesta = self.client.post(reverse('login'), {
            'username': self.usuario.username, 'password': 'incorrecta',
        })
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_login_valido_y_expiracion_de_sesion(self):
        destino = reverse('proyecto-lista')
        respuesta = self.client.post(reverse('login'), {
            'username': self.usuario.username, 'password': self.clave,
            'next': destino,
        })
        self.assertRedirects(respuesta, destino)
        self.assertEqual(str(self.client.session[SESSION_KEY]), str(self.usuario.pk))
        self.assertEqual(settings.SESSION_COOKIE_AGE, 3600)
        self.assertTrue(self.client.session.get_expire_at_browser_close())
        self.assertEqual(self.client.get(destino).status_code, 200)

    def test_logout_post_con_csrf_y_recurso_protegido(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.get(reverse('login'))
        respuesta = cliente.post(reverse('login'), {
            'username': self.usuario.username, 'password': self.clave,
            'csrfmiddlewaretoken': cliente.cookies['csrftoken'].value,
        })
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(SESSION_KEY, cliente.session)
        self.assertEqual(cliente.get(reverse('logout')).status_code, 405)
        self.assertEqual(cliente.post(reverse('logout')).status_code, 403)
        respuesta = cliente.post(reverse('logout'), {
            'csrfmiddlewaretoken': cliente.cookies['csrftoken'].value,
        })
        self.assertRedirects(respuesta, reverse('inicio'))
        self.assertNotIn(SESSION_KEY, cliente.session)
        destino = reverse('proyecto-lista')
        self.assertRedirects(cliente.get(destino), reverse('login') + '?next=' + destino)


class GruposPermisosTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        usuarios = get_user_model()
        cls.admin = usuarios.objects.create_superuser('admin_grupos', password='Clave-admin-827!')
        cls.lector = usuarios.objects.create_user('lector_grupos')
        cls.delegado = usuarios.objects.create_user('delegado_grupos')
        cls.ver = Permission.objects.get(
            content_type__app_label='sistema_control', codename='view_proyecto'
        )
        cls.crear = Permission.objects.get(
            content_type__app_label='sistema_control', codename='add_proyecto'
        )
        cls.delegado.user_permissions.add(cls.ver, *Permission.objects.filter(
            content_type__app_label='auth', content_type__model='group',
            codename__in=['view_group', 'add_group', 'change_group', 'delete_group'],
        ))

    def test_usuario_sin_permisos_no_administra_grupos(self):
        self.client.force_login(self.lector)
        for nombre in ('grupo-lista', 'grupo-crear'):
            self.assertEqual(self.client.get(reverse(nombre)).status_code, 403)
        self.assertEqual(self.client.post(reverse('grupo-crear'), {
            'name': 'No autorizado', 'permissions': [self.ver.pk],
        }).status_code, 403)
        self.assertFalse(Group.objects.filter(name='No autorizado').exists())

    def test_crear_editar_y_eliminar_grupo_desde_web(self):
        self.client.force_login(self.admin)
        respuesta = self.client.post(reverse('grupo-crear'), {
            'name': 'Lectores', 'permissions': [self.ver.pk], 'usuarios': [self.lector.pk],
        })
        self.assertRedirects(respuesta, reverse('grupo-lista'))
        grupo = Group.objects.get(name='Lectores')
        self.assertEqual(set(grupo.permissions.values_list('pk', flat=True)), {self.ver.pk})
        self.assertTrue(grupo.user_set.filter(pk=self.lector.pk).exists())
        self.assertEqual(self.client.get(reverse('grupo-detalle', args=[grupo.pk])).status_code, 200)

        self.client.force_login(self.lector)
        self.assertEqual(self.client.get(reverse('proyecto-lista')).status_code, 200)
        self.assertEqual(self.client.get(reverse('proyecto-crear')).status_code, 403)
        self.assertEqual(self.client.get('/api/proyectos/').status_code, 200)
        self.assertEqual(self.client.post('/api/proyectos/', {}).status_code, 403)

        self.client.force_login(self.admin)
        respuesta = self.client.post(reverse('grupo-editar', args=[grupo.pk]), {
            'name': 'Gestores', 'permissions': [self.ver.pk, self.crear.pk],
            'usuarios': [self.lector.pk],
        })
        self.assertRedirects(respuesta, reverse('grupo-lista'))
        grupo.refresh_from_db()
        self.assertEqual(grupo.name, 'Gestores')
        self.assertEqual(set(grupo.permissions.values_list('pk', flat=True)), {self.ver.pk, self.crear.pk})

        self.client.force_login(self.lector)
        self.assertEqual(self.client.get(reverse('proyecto-crear')).status_code, 200)

        self.client.force_login(self.admin)
        respuesta = self.client.post(reverse('grupo-eliminar', args=[grupo.pk]))
        self.assertRedirects(respuesta, reverse('grupo-lista'))
        self.assertFalse(Group.objects.filter(pk=grupo.pk).exists())
        self.assertTrue(get_user_model().objects.filter(pk=self.lector.pk).exists())
        self.client.force_login(self.lector)
        self.assertEqual(self.client.get(reverse('proyecto-lista')).status_code, 403)

    def test_gestor_delegado_no_puede_escalar_privilegios(self):
        self.client.force_login(self.delegado)
        url = reverse('grupo-crear')
        self.assertEqual(self.client.get(url).status_code, 200)
        for nombre, permisos, usuarios in [
            ('Permiso ajeno', [self.crear.pk], [self.lector.pk]),
            ('Usuario privilegiado', [self.ver.pk], [self.admin.pk]),
            ('Autoasignacion', [self.ver.pk], [self.delegado.pk]),
        ]:
            with self.subTest(nombre=nombre):
                respuesta = self.client.post(url, {
                    'name': nombre, 'permissions': permisos, 'usuarios': usuarios,
                })
                self.assertEqual(respuesta.status_code, 200)
                self.assertTrue(respuesta.context['form'].errors)
                self.assertFalse(Group.objects.filter(name=nombre).exists())

        grupo = Group.objects.create(name='Grupo restringido')
        grupo.permissions.add(self.crear)
        self.assertEqual(self.client.get(reverse('grupo-editar', args=[grupo.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse('grupo-eliminar', args=[grupo.pk])).status_code, 403)
        self.assertTrue(Group.objects.filter(pk=grupo.pk).exists())


class DocumentacionApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user('usuario_documentacion')

    def test_documentacion_requiere_autenticacion(self):
        for nombre in ('swagger', 'redoc'):
            url = reverse(nombre)
            self.assertRedirects(self.client.get(url), reverse('login') + '?next=' + url)
        self.assertEqual(self.client.get('/swagger.json').status_code, 403)

    def test_swagger_redoc_y_esquema_autenticados(self):
        self.client.force_login(self.usuario)
        self.assertContains(self.client.get(reverse('swagger')), 'swagger-ui')
        self.assertContains(self.client.get(reverse('redoc')), 'redoc')
        respuesta = self.client.get('/swagger.json', HTTP_ACCEPT='application/json')
        self.assertEqual(respuesta.status_code, 200)
        esquema = respuesta.json()
        self.assertEqual(esquema['swagger'], '2.0')
        for recurso in ('proyectos', 'tareas', 'actividades'):
            with self.subTest(recurso=recurso):
                self.assertTrue(any(ruta.endswith('/' + recurso + '/') for ruta in esquema['paths']))
        self.assertEqual(self.client.get('/api/proyectos/').status_code, 403)

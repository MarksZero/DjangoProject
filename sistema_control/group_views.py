from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import FormularioGrupo
from .group_permissions import grupo_gestionable


class GrupoBaseMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = Group
    login_url = 'login'

    def get_success_url(self):
        if self.request.user.has_perm('auth.view_group'):
            return reverse('grupo-lista')
        return reverse('inicio')


class GrupoListView(GrupoBaseMixin, ListView):
    permission_required = 'auth.view_group'
    template_name = 'sistema_control/grupo_list.html'
    queryset = Group.objects.order_by('name')
    paginate_by = 20


class GrupoDetailView(GrupoBaseMixin, DetailView):
    permission_required = 'auth.view_group'
    template_name = 'sistema_control/grupo_detail.html'
    queryset = Group.objects.prefetch_related('permissions__content_type', 'user_set')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['gestionable'] = grupo_gestionable(self.request.user, self.object)
        return context


class GrupoGestionableMixin:
    def get_object(self, queryset=None):
        grupo = super().get_object(queryset)
        if not grupo_gestionable(self.request.user, grupo):
            raise PermissionDenied
        return grupo


class GrupoFormMixin(GrupoBaseMixin):
    form_class = FormularioGrupo
    template_name = 'sistema_control/grupo_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['usuario'] = self.request.user
        return kwargs


class GrupoCreateView(GrupoFormMixin, CreateView):
    permission_required = 'auth.add_group'
    extra_context = {'titulo': 'Crear grupo'}


class GrupoUpdateView(GrupoGestionableMixin, GrupoFormMixin, UpdateView):
    permission_required = 'auth.change_group'
    extra_context = {'titulo': 'Editar grupo'}


class GrupoDeleteView(GrupoGestionableMixin, GrupoBaseMixin, DeleteView):
    permission_required = 'auth.delete_group'
    template_name = 'sistema_control/grupo_confirm_delete.html'
    http_method_names = ['get', 'post', 'head', 'options']

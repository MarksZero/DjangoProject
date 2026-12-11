from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import ActividadForm, ProyectoForm, TareaForm
from .models import Actividad, Proyecto, Tarea


class ProyectoWebMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = Proyecto
    login_url = 'login'


class ProyectoListView(ProyectoWebMixin, ListView):
    permission_required = 'sistema_control.view_proyecto'
    paginate_by = 20


class ProyectoDetailView(ProyectoWebMixin, DetailView):
    permission_required = 'sistema_control.view_proyecto'


class ProyectoFormMixin(ProyectoWebMixin):
    form_class = ProyectoForm

    def get_success_url(self):
        if self.request.user.has_perm('sistema_control.view_proyecto'):
            return reverse('proyecto-detalle', args=[self.object.pk])
        return reverse('inicio')


class ProyectoCreateView(ProyectoFormMixin, CreateView):
    permission_required = 'sistema_control.add_proyecto'
    extra_context = {'titulo': 'Crear proyecto'}


class ProyectoUpdateView(ProyectoFormMixin, UpdateView):
    permission_required = 'sistema_control.change_proyecto'
    extra_context = {'titulo': 'Editar proyecto'}


class ProyectoDeleteView(ProyectoWebMixin, DeleteView):
    permission_required = 'sistema_control.delete_proyecto'
    def get_success_url(self):
        if self.request.user.has_perm('sistema_control.view_proyecto'):
            return reverse('proyecto-lista')
        return reverse('inicio')
    http_method_names = ['get', 'post', 'head', 'options']


class TareaWebMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = Tarea
    login_url = 'login'


class TareaListView(TareaWebMixin, ListView):
    permission_required = 'sistema_control.view_tarea'
    paginate_by = 20

    def get_queryset(self):
        tareas = super().get_queryset().select_related('proyecto')
        self.proyecto = None
        if 'proyecto_pk' in self.kwargs:
            self.proyecto = get_object_or_404(Proyecto, pk=self.kwargs['proyecto_pk'])
            tareas = tareas.filter(proyecto=self.proyecto)
        return tareas

    def get_context_data(self, **kwargs):
        return super().get_context_data(proyecto=self.proyecto, **kwargs)


class TareaDetailView(TareaWebMixin, DetailView):
    permission_required = 'sistema_control.view_tarea'
    queryset = Tarea.objects.select_related('proyecto')


class TareaFormMixin(TareaWebMixin):
    form_class = TareaForm
    template_name = 'sistema_control/proyecto_form.html'

    def get_success_url(self):
        if self.request.user.has_perm('sistema_control.view_tarea'):
            return reverse('tarea-detalle', args=[self.object.pk])
        return reverse('inicio')

    def get_context_data(self, **kwargs):
        cancelar = reverse('tarea-detalle', args=[self.object.pk]) if self.object else reverse('tarea-lista')
        if 'proyecto_pk' in self.kwargs:
            cancelar = reverse('proyecto-tareas', args=[self.kwargs['proyecto_pk']])
        return super().get_context_data(cancelar=cancelar, **kwargs)


class TareaCreateView(TareaFormMixin, CreateView):
    permission_required = 'sistema_control.add_tarea'
    extra_context = {'titulo': 'Crear tarea'}

    def get_initial(self):
        initial = super().get_initial()
        if 'proyecto_pk' in self.kwargs:
            initial['proyecto'] = get_object_or_404(Proyecto, pk=self.kwargs['proyecto_pk']).pk
        return initial


class TareaUpdateView(TareaFormMixin, UpdateView):
    permission_required = 'sistema_control.change_tarea'
    extra_context = {'titulo': 'Editar tarea'}


class TareaDeleteView(TareaWebMixin, DeleteView):
    permission_required = 'sistema_control.delete_tarea'
    http_method_names = ['get', 'post', 'head', 'options']

    def get_success_url(self):
        if self.request.user.has_perm('sistema_control.view_tarea'):
            return reverse('proyecto-tareas', args=[self.object.proyecto_id])
        return reverse('inicio')


class ActividadWebMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = Actividad
    login_url = 'login'


class ActividadListView(ActividadWebMixin, ListView):
    permission_required = 'sistema_control.view_actividad'
    paginate_by = 20

    def get_queryset(self):
        actividades = super().get_queryset().select_related('tarea')
        self.tarea = None
        if 'tarea_pk' in self.kwargs:
            self.tarea = get_object_or_404(Tarea, pk=self.kwargs['tarea_pk'])
            actividades = actividades.filter(tarea=self.tarea)
        return actividades

    def get_context_data(self, **kwargs):
        return super().get_context_data(tarea=self.tarea, **kwargs)


class ActividadDetailView(ActividadWebMixin, DetailView):
    permission_required = 'sistema_control.view_actividad'
    queryset = Actividad.objects.select_related('tarea')


class ActividadFormMixin(ActividadWebMixin):
    form_class = ActividadForm
    template_name = 'sistema_control/proyecto_form.html'

    def get_success_url(self):
        if self.request.user.has_perm('sistema_control.view_actividad'):
            return reverse('actividad-detalle', args=[self.object.pk])
        return reverse('inicio')

    def get_context_data(self, **kwargs):
        if self.object:
            cancelar = reverse('actividad-detalle', args=[self.object.pk])
        elif 'tarea_pk' in self.kwargs:
            cancelar = reverse('tarea-actividades', args=[self.kwargs['tarea_pk']])
        else:
            cancelar = reverse('actividad-lista')
        return super().get_context_data(cancelar=cancelar, **kwargs)


class ActividadCreateView(ActividadFormMixin, CreateView):
    permission_required = 'sistema_control.add_actividad'
    extra_context = {'titulo': 'Crear actividad'}

    def get_initial(self):
        initial = super().get_initial()
        if 'tarea_pk' in self.kwargs:
            initial['tarea'] = get_object_or_404(Tarea, pk=self.kwargs['tarea_pk']).pk
        return initial


class ActividadUpdateView(ActividadFormMixin, UpdateView):
    permission_required = 'sistema_control.change_actividad'
    extra_context = {'titulo': 'Editar actividad'}


class ActividadDeleteView(ActividadWebMixin, DeleteView):
    permission_required = 'sistema_control.delete_actividad'
    http_method_names = ['get', 'post', 'head', 'options']

    def get_success_url(self):
        if self.request.user.has_perm('sistema_control.view_actividad'):
            return reverse('tarea-actividades', args=[self.object.tarea_id])
        return reverse('inicio')

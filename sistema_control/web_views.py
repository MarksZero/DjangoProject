from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import ActividadForm, ProyectoForm, TareaForm
from .models import Actividad, Proyecto, Tarea


class ProyectoWebMixin(LoginRequiredMixin):
    model = Proyecto
    login_url = 'rest_framework:login'


class ProyectoListView(ProyectoWebMixin, ListView):
    paginate_by = 20


class ProyectoDetailView(ProyectoWebMixin, DetailView):
    pass


class ProyectoFormMixin(ProyectoWebMixin):
    form_class = ProyectoForm

    def get_success_url(self):
        return reverse('proyecto-detalle', args=[self.object.pk])


class ProyectoCreateView(ProyectoFormMixin, CreateView):
    extra_context = {'titulo': 'Crear proyecto'}


class ProyectoUpdateView(ProyectoFormMixin, UpdateView):
    extra_context = {'titulo': 'Editar proyecto'}


class ProyectoDeleteView(ProyectoWebMixin, DeleteView):
    success_url = reverse_lazy('proyecto-lista')
    http_method_names = ['get', 'post', 'head', 'options']


class TareaWebMixin(LoginRequiredMixin):
    model = Tarea
    login_url = 'rest_framework:login'


class TareaListView(TareaWebMixin, ListView):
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
    queryset = Tarea.objects.select_related('proyecto')


class TareaFormMixin(TareaWebMixin):
    form_class = TareaForm
    template_name = 'sistema_control/proyecto_form.html'

    def get_success_url(self):
        return reverse('tarea-detalle', args=[self.object.pk])

    def get_context_data(self, **kwargs):
        cancelar = reverse('tarea-detalle', args=[self.object.pk]) if self.object else reverse('tarea-lista')
        if 'proyecto_pk' in self.kwargs:
            cancelar = reverse('proyecto-tareas', args=[self.kwargs['proyecto_pk']])
        return super().get_context_data(cancelar=cancelar, **kwargs)


class TareaCreateView(TareaFormMixin, CreateView):
    extra_context = {'titulo': 'Crear tarea'}

    def get_initial(self):
        initial = super().get_initial()
        if 'proyecto_pk' in self.kwargs:
            initial['proyecto'] = get_object_or_404(Proyecto, pk=self.kwargs['proyecto_pk']).pk
        return initial


class TareaUpdateView(TareaFormMixin, UpdateView):
    extra_context = {'titulo': 'Editar tarea'}


class TareaDeleteView(TareaWebMixin, DeleteView):
    http_method_names = ['get', 'post', 'head', 'options']

    def get_success_url(self):
        return reverse('proyecto-tareas', args=[self.object.proyecto_id])


class ActividadWebMixin(LoginRequiredMixin):
    model = Actividad
    login_url = 'rest_framework:login'


class ActividadListView(ActividadWebMixin, ListView):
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
    queryset = Actividad.objects.select_related('tarea')


class ActividadFormMixin(ActividadWebMixin):
    form_class = ActividadForm
    template_name = 'sistema_control/proyecto_form.html'

    def get_success_url(self):
        return reverse('actividad-detalle', args=[self.object.pk])

    def get_context_data(self, **kwargs):
        if self.object:
            cancelar = reverse('actividad-detalle', args=[self.object.pk])
        elif 'tarea_pk' in self.kwargs:
            cancelar = reverse('tarea-actividades', args=[self.kwargs['tarea_pk']])
        else:
            cancelar = reverse('actividad-lista')
        return super().get_context_data(cancelar=cancelar, **kwargs)


class ActividadCreateView(ActividadFormMixin, CreateView):
    extra_context = {'titulo': 'Crear actividad'}

    def get_initial(self):
        initial = super().get_initial()
        if 'tarea_pk' in self.kwargs:
            initial['tarea'] = get_object_or_404(Tarea, pk=self.kwargs['tarea_pk']).pk
        return initial


class ActividadUpdateView(ActividadFormMixin, UpdateView):
    extra_context = {'titulo': 'Editar actividad'}


class ActividadDeleteView(ActividadWebMixin, DeleteView):
    http_method_names = ['get', 'post', 'head', 'options']

    def get_success_url(self):
        return reverse('tarea-actividades', args=[self.object.tarea_id])

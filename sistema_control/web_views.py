from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import ProyectoForm, TareaForm
from .models import Proyecto, Tarea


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

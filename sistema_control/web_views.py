from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import ProyectoForm
from .models import Proyecto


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

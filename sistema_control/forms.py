from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.db import transaction

from .group_permissions import permisos_asignables, usuarios_asignables

from .models import Actividad, Proyecto, Tarea


class ProyectoForm(forms.ModelForm):
    class Meta:
        model = Proyecto
        fields = ['nombre', 'descripcion', 'fecha_inicio', 'fecha_fin']
        labels = {'descripcion': 'Descripción'}
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'control', 'placeholder': 'Nombre del proyecto'}),
            'descripcion': forms.Textarea(attrs={'class': 'control', 'rows': 4}),
            'fecha_inicio': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'control', 'type': 'date'}),
            'fecha_fin': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'control', 'type': 'date'}),
        }

    def clean(self):
        datos = super().clean()
        inicio, fin = datos.get('fecha_inicio'), datos.get('fecha_fin')
        if inicio and fin and fin < inicio:
            self.add_error('fecha_fin', 'La fecha de término debe ser igual o posterior al inicio.')
        return datos


class TareaForm(forms.ModelForm):
    class Meta:
        model = Tarea
        fields = ['proyecto', 'titulo', 'descripcion', 'estado', 'prioridad', 'fecha_limite']
        labels = {'titulo': 'Título', 'descripcion': 'Descripción', 'fecha_limite': 'Fecha límite'}
        widgets = {
            'proyecto': forms.Select(attrs={'class': 'control'}),
            'titulo': forms.TextInput(attrs={'class': 'control', 'placeholder': 'Título de la tarea'}),
            'descripcion': forms.Textarea(attrs={'class': 'control', 'rows': 4}),
            'estado': forms.Select(attrs={'class': 'control'}),
            'prioridad': forms.Select(attrs={'class': 'control'}),
            'fecha_limite': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'control', 'type': 'date'}),
        }


class ActividadForm(forms.ModelForm):
    class Meta:
        model = Actividad
        fields = ['tarea', 'descripcion']
        labels = {'descripcion': 'Descripción'}
        widgets = {
            'tarea': forms.Select(attrs={'class': 'control'}),
            'descripcion': forms.Textarea(attrs={
                'class': 'control', 'rows': 4, 'placeholder': 'Describe el avance de la tarea',
            }),
        }


class FormularioGrupo(forms.ModelForm):
    permissions = forms.ModelMultipleChoiceField(
        label='Permisos',
        queryset=Permission.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    usuarios = forms.ModelMultipleChoiceField(
        label='Usuarios',
        queryset=get_user_model().objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Group
        fields = ['name', 'permissions']
        labels = {'name': 'Nombre del grupo'}
        widgets = {'name': forms.TextInput(attrs={'class': 'control'})}

    def __init__(self, *args, usuario, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['permissions'].queryset = permisos_asignables(usuario)
        self.fields['usuarios'].queryset = usuarios_asignables(usuario)
        if self.instance.pk:
            self.fields['usuarios'].initial = self.instance.user_set.all()

    @transaction.atomic
    def save(self, commit=True):
        grupo = super().save(commit=commit)
        if commit:
            grupo.user_set.set(self.cleaned_data['usuarios'])
        return grupo

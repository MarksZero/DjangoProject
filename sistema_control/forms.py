from django import forms

from .models import Proyecto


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

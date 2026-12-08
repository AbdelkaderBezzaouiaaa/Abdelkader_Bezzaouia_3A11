from django import forms

from .models import Appointment

DATETIME_WIDGET = forms.DateTimeInput(
    attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'
)


class AppointmentForm(forms.ModelForm):
    """Formulaire de prise de rendez-vous (le patient vient de l'URL)."""

    class Meta:
        model = Appointment
        fields = ['doctor', 'appointment_date', 'reason']
        widgets = {
            'appointment_date': DATETIME_WIDGET,
            'reason': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'doctor': 'Médecin',
            'appointment_date': 'Date du rendez-vous',
            'reason': 'Motif',
        }


class AppointmentUpdateForm(AppointmentForm):
    """Modification par le patient : date et motif uniquement (pas le statut)."""

    class Meta(AppointmentForm.Meta):
        fields = ['appointment_date', 'reason']

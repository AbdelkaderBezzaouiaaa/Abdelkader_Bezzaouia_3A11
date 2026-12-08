from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import DeleteView, ListView, UpdateView

from AppointmentApp.forms import AppointmentUpdateForm
from AppointmentApp.models import Appointment

from .models import Doctor, Patient


def accueil(request):
    return render(request, 'AccountApp/accueil.html')


# ---------------------------------------------------------------------------
# IV. Function-Based Views
# ---------------------------------------------------------------------------
def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}")


def list_medecin(request):
    """ListMedecin (version fonction) : médecins triés par username."""
    doctors = Doctor.objects.all().order_by('username').prefetch_related('specialties')
    context = {'doctors': doctors}
    return render(request, 'AccountApp/list_medecin.html', context)


def detail_medecin(request, doctor_id):
    """DetailMedecin : infos, spécialités, rendez-vous et patients (404 sinon)."""
    doctor = get_object_or_404(Doctor, pk=doctor_id)
    appointments = doctor.appointments.select_related('patient').order_by('appointment_date')
    return render(request, 'AccountApp/detail_medecin.html', {
        'doctor': doctor,
        'appointments': appointments,
    })


# ---------------------------------------------------------------------------
# V. Vues génériques
# ---------------------------------------------------------------------------
class ListMedecin(ListView):
    """ListMedecin réécrite avec ListView (réutilise le gabarit de la partie IV)."""
    queryset = Doctor.objects.order_by('username').prefetch_related('specialties')
    template_name = 'AccountApp/list_medecin.html'
    context_object_name = 'doctors'


class ListPatient(ListView):
    model = Patient
    template_name = 'AccountApp/list_patient.html'
    context_object_name = 'patients'
    ordering = ['last_name', 'first_name']


def mes_rdv(request, patient_id):
    """MesRdv : tous les rendez-vous du patient, triés par date."""
    patient = get_object_or_404(Patient, pk=patient_id)
    rdvs = (Appointment.objects.filter(patient=patient)
            .select_related('doctor').order_by('appointment_date'))
    return render(request, 'AccountApp/mes_rdv.html', {'patient': patient, 'rdvs': rdvs})


class PatientRdvMixin:
    """Limite les rendez-vous à ceux du patient présent dans l'URL."""

    def get_queryset(self):
        return Appointment.objects.filter(patient_id=self.kwargs['patient_id'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patient'] = get_object_or_404(Patient, pk=self.kwargs['patient_id'])
        return context


class UpdateRdv(PatientRdvMixin, UpdateView):
    """Modification de la date et du motif, seulement si le RDV est « En attente »."""
    form_class = AppointmentUpdateForm  # fields = appointment_date, reason (pas le statut)
    template_name = 'AccountApp/update_rdv.html'
    context_object_name = 'rdv'

    def get_queryset(self):
        return super().get_queryset().filter(status=Appointment.Status.PENDING)

    def get_success_url(self):
        messages.success(self.request, 'Rendez-vous modifié.')
        return reverse('mes_rdv', kwargs={'patient_id': self.kwargs['patient_id']})


@require_POST
def annuler_rdv(request, patient_id, pk):
    """Bouton « Annuler » (POST) : le statut passe à « Annulé »."""
    rdv = get_object_or_404(Appointment, pk=pk, patient_id=patient_id)
    if rdv.status != Appointment.Status.CANCELLED:
        rdv.status = Appointment.Status.CANCELLED
        rdv.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'Rendez-vous annulé.')
    return redirect('mes_rdv', patient_id=patient_id)


class DeleteRdv(PatientRdvMixin, DeleteView):
    template_name = 'AccountApp/delete_rdv.html'
    context_object_name = 'rdv'
    success_url = reverse_lazy('list_patient')

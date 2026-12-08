from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.views.generic import CreateView, DetailView, ListView

from AccountApp.models import Patient

from .forms import AppointmentForm
from .models import Appointment

# Correspondance segment d'URL -> valeur du statut en base
STATUS_FROM_URL = {
    'en-attente': Appointment.Status.PENDING,
    'confirme': Appointment.Status.CONFIRMED,
    'annule': Appointment.Status.CANCELLED,
}


# ---------------------------------------------------------------------------
# IV. Function-Based Views
# ---------------------------------------------------------------------------
def rdv_par_statut(request, status):
    """Liste des RDV selon le statut (route déclarée avec re_path)."""
    value = STATUS_FROM_URL[status]
    rdvs = (Appointment.objects.filter(status=value)
            .select_related('doctor', 'patient').order_by('appointment_date'))
    return render(request, 'AppointmentApp/rdv_par_statut.html', {
        'rdvs': rdvs,
        'status_label': Appointment.Status(value).label,
    })


def detail_rdv(request, patient_id, rdv_id):
    """DetailRdv : 404 si le RDV n'existe pas ou n'appartient pas au patient."""
    patient = get_object_or_404(Patient, pk=patient_id)
    try:
        rdv = Appointment.objects.select_related('doctor').get(pk=rdv_id, patient=patient)
    except Appointment.DoesNotExist:
        raise Http404("Ce rendez-vous n'existe pas pour ce patient.")
    return render(request, 'AppointmentApp/detail_rdv.html', {'patient': patient, 'rdv': rdv})


# ---------------------------------------------------------------------------
# V. Vues génériques
# ---------------------------------------------------------------------------
class ListRdv(ListView):
    queryset = Appointment.objects.select_related('doctor', 'patient').order_by('appointment_date')
    template_name = 'AppointmentApp/appointment_list.html'
    context_object_name = 'rdvs'


class RdvDetail(DetailView):
    model = Appointment
    template_name = 'AppointmentApp/appointment_detail.html'
    context_object_name = 'rdv'


class PrendreRdv(CreateView):
    """Prise de RDV : le patient vient de l'URL, le statut est « En attente »."""
    form_class = AppointmentForm  # fields = doctor, appointment_date, reason
    template_name = 'AppointmentApp/prendre_rdv.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_id'])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patient'] = self.patient
        return context

    def form_valid(self, form):
        form.instance.patient = self.patient
        form.instance.status = Appointment.Status.PENDING
        return super().form_valid(form)  # redirige vers get_absolute_url()

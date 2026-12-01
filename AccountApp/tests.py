from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from AccountApp.models import User
from AppointmentApp.models import Appointment


class AdminSmokeTests(TestCase):
    """Vérifie que toutes les pages du Dashboard Admin s'affichent."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_cabinet', stdout=open('nul' if __import__('os').name == 'nt' else '/dev/null', 'w'))
        cls.admin = User.objects.create_superuser('admin_test', 'a@test.local', 'x')

    def setUp(self):
        self.client.force_login(self.admin)

    def test_list_add_change_pages(self):
        for model in ['AccountApp_user', 'AccountApp_specialty', 'AccountApp_doctor',
                      'AccountApp_patient', 'AppointmentApp_appointment']:
            self.assertEqual(self.client.get(reverse(f'admin:{model}_changelist')).status_code, 200, model)
            self.assertEqual(self.client.get(reverse(f'admin:{model}_add')).status_code, 200, model)
        appt = Appointment.objects.first()
        self.assertEqual(self.client.get(reverse('admin:AppointmentApp_appointment_change', args=[appt.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:AccountApp_patient_change', args=[appt.patient.pk])).status_code, 200)

    def test_filters_and_search(self):
        url = reverse('admin:AppointmentApp_appointment_changelist')
        for q in ['?periode=today', '?periode=week', '?periode=upcoming', '?status__exact=PENDING', '?q=Saidi']:
            self.assertEqual(self.client.get(url + q).status_code, 200, q)

    def test_bulk_actions(self):
        url = reverse('admin:AppointmentApp_appointment_changelist')
        ids = list(Appointment.objects.values_list('pk', flat=True)[:2])
        self.client.post(url, {'action': 'mark_as_confirmed', '_selected_action': ids})
        self.assertEqual(Appointment.objects.filter(pk__in=ids, status='CONFIRMED').count(), 2)
        self.client.post(url, {'action': 'mark_as_cancelled', '_selected_action': ids})
        self.assertEqual(Appointment.objects.filter(pk__in=ids, status='CANCELLED').count(), 2)

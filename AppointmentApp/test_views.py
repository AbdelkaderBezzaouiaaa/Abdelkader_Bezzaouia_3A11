from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty
from .models import Appointment


class FrontOfficeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.spec = Specialty.objects.create(name='Cardiologie')
        cls.doctor = Doctor.objects.create(username='zdoc', first_name='Sami', last_name='Ben Ali',
                                           license_number='123456', phone='12345678')
        cls.doctor.specialties.add(cls.spec)
        cls.doctor2 = Doctor.objects.create(username='adoc', last_name='Gharbi',
                                            license_number='654321', phone='12345678')
        cls.patient = Patient.objects.create(username='pat', first_name='Nour', last_name='Saidi',
                                             national_id='12345678', phone='87654321',
                                             birth_date=date(1990, 1, 1))
        cls.other = Patient.objects.create(username='pat2', national_id='87654321',
                                           phone='87654321', birth_date=date(1990, 1, 1))
        cls.future = timezone.now() + timedelta(days=2)
        cls.rdv = Appointment.objects.create(doctor=cls.doctor, patient=cls.patient,
                                             reason='Contrôle', appointment_date=cls.future)

    # --- Partie IV ---------------------------------------------------------
    def test_bonjour(self):
        self.assertContains(self.client.get('/bonjour/3A11/'), 'Bonjour 3A11')

    def test_list_medecin_fbv_and_cbv_ordered_by_username(self):
        for name in ['list_medecin_fbv', 'list_medecin']:
            r = self.client.get(reverse(name))
            self.assertEqual([d.username for d in r.context['doctors']], ['adoc', 'zdoc'])
            self.assertContains(r, 'Cardiologie')

    def test_detail_medecin(self):
        r = self.client.get(reverse('detail_medecin', args=[self.doctor.pk]))
        self.assertContains(r, 'Saidi')
        self.assertEqual(self.client.get(reverse('detail_medecin', args=[9999])).status_code, 404)

    def test_rdv_par_statut_regex(self):
        self.assertContains(self.client.get('/rdv/rendez-vous/en-attente/'), 'Ben Ali')
        self.assertEqual(self.client.get('/rdv/rendez-vous/confirme/').status_code, 200)
        for bad in ['inconnu/', 'confirme/extra/', 'Confirme/', 'confirmetruc/']:
            self.assertEqual(self.client.get('/rdv/rendez-vous/' + bad).status_code, 404, bad)

    def test_detail_rdv(self):
        r = self.client.get(reverse('detail_rdv', args=[self.patient.pk, self.rdv.pk]))
        self.assertContains(r, 'Aucune ordonnance')
        # RDV d'un autre patient -> 404
        self.assertEqual(self.client.get(reverse('detail_rdv', args=[self.other.pk, self.rdv.pk])).status_code, 404)

    # --- Partie V : CRUD patient -----------------------------------------
    def test_list_patient_and_mes_rdv(self):
        self.assertContains(self.client.get(reverse('list_patient')), reverse('mes_rdv', args=[self.patient.pk]))
        r = self.client.get(reverse('mes_rdv', args=[self.patient.pk]))
        self.assertContains(r, 'En attente')
        self.assertContains(r, timezone.localtime(self.future).strftime('%d/%m/%Y %H:%M'))
        self.assertEqual(self.client.get(reverse('mes_rdv', args=[9999])).status_code, 404)

    def test_update_only_pending_and_no_status(self):
        url = reverse('update_rdv', args=[self.patient.pk, self.rdv.pk])
        new_date = (timezone.localtime() + timedelta(days=5)).strftime('%Y-%m-%dT%H:%M')
        r = self.client.post(url, {'appointment_date': new_date, 'reason': 'Nouveau', 'status': 'CONFIRMED'})
        self.assertRedirects(r, reverse('mes_rdv', args=[self.patient.pk]))
        self.rdv.refresh_from_db()
        self.assertEqual((self.rdv.reason, self.rdv.status), ('Nouveau', 'PENDING'))
        Appointment.objects.filter(pk=self.rdv.pk).update(status='CONFIRMED')
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_annuler(self):
        url = reverse('annuler_rdv', args=[self.patient.pk, self.rdv.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.rdv.refresh_from_db()
        self.assertEqual(self.rdv.status, 'CANCELLED')
        self.assertContains(self.client.get(reverse('mes_rdv', args=[self.patient.pk])), 'disabled')

    def test_delete(self):
        url = reverse('delete_rdv', args=[self.patient.pk, self.rdv.pk])
        self.assertContains(self.client.get(url), 'Oui, supprimer')
        self.assertRedirects(self.client.post(url), reverse('list_patient'))
        self.assertFalse(Appointment.objects.exists())

    # --- Partie V : CRUD AppointmentApp ----------------------------------
    def test_list_and_detail_views(self):
        self.assertContains(self.client.get(reverse('list_rdv')), 'Saidi')
        self.assertContains(self.client.get(reverse('rdv_detail', args=[self.rdv.pk])), 'Contrôle')

    def test_prendre_rdv(self):
        url = reverse('prendre_rdv', args=[self.other.pk])
        when = (timezone.localtime() + timedelta(days=3)).replace(second=0, microsecond=0)
        r = self.client.post(url, {'doctor': self.doctor2.pk, 'reason': 'Fièvre',
                                   'appointment_date': when.strftime('%Y-%m-%dT%H:%M')})
        rdv = Appointment.objects.get(patient=self.other)
        self.assertRedirects(r, rdv.get_absolute_url())
        self.assertEqual(rdv.status, 'PENDING')
        # date passée refusée par clean()
        past = (timezone.localtime() - timedelta(days=1)).strftime('%Y-%m-%dT%H:%M')
        r = self.client.post(url, {'doctor': self.doctor2.pk, 'reason': 'x', 'appointment_date': past})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.context['form'].errors)

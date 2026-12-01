from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase
from django.utils import timezone

from AccountApp.models import Doctor, Patient
from .models import Appointment


class AppointmentValidationTests(TestCase):
    def setUp(self):
        self.doctor = Doctor.objects.create(username='doc', license_number='123456', phone='12345678')
        self.patient = Patient.objects.create(username='pat', national_id='12345678',
                                              phone='87654321', birth_date=date(1990, 1, 1))

    def make(self, when, **kw):
        return Appointment(doctor=self.doctor, patient=self.patient,
                           reason='Test', appointment_date=when, **kw)

    def test_past_date_refused_on_creation(self):
        with self.assertRaises(ValidationError):
            self.make(timezone.now() - timedelta(days=1)).full_clean()

    def test_future_date_accepted(self):
        self.make(timezone.now() + timedelta(days=1)).full_clean()

    def test_old_appointment_status_still_editable(self):
        appt = self.make(timezone.now() - timedelta(days=2))
        appt.save()  # save() ne lance pas clean()
        appt.status = Appointment.Status.CONFIRMED
        appt.full_clean()  # date inchangée -> accepté

    def test_unique_doctor_date(self):
        when = timezone.now() + timedelta(days=3)
        self.make(when).save()
        with self.assertRaises(IntegrityError):
            self.make(when).save()


class PatientValidationTests(TestCase):
    def test_birth_date_today_refused(self):
        p = Patient(username='x', national_id='11112222', phone='12345678',
                    birth_date=timezone.localdate())
        p.set_unusable_password()
        with self.assertRaises(ValidationError):
            p.full_clean()

    def test_bad_cin_refused(self):
        p = Patient(username='y', national_id='12AB', phone='12345678', birth_date=date(1990, 1, 1))
        p.set_unusable_password()
        with self.assertRaises(ValidationError):
            p.full_clean()

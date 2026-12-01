"""Remplit la base avec des données de test et crée le groupe « Secrétaires ».

Usage : python manage.py seed_cabinet
"""
from datetime import date, timedelta

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment

SPECIALTIES = ['Cardiologie', 'Dermatologie', 'Pédiatrie', 'Neurologie', 'Ophtalmologie']

DOCTORS = [
    ('dr.benali', 'Sami', 'Ben Ali', '100001', '20000001', ['Cardiologie']),
    ('dr.trabelsi', 'Amel', 'Trabelsi', '100002', '20000002', ['Dermatologie']),
    ('dr.gharbi', 'Karim', 'Gharbi', '100003', '20000003', ['Pédiatrie', 'Neurologie']),
    ('dr.jaziri', 'Leila', 'Jaziri', '100004', '20000004', ['Ophtalmologie']),
    ('dr.mansour', 'Hedi', 'Mansour', '100005', '20000005', ['Cardiologie', 'Neurologie']),
]

PATIENTS = [
    ('p.saidi', 'Yassine', 'Saidi', '12345601', '50000001', date(1990, 3, 12)),
    ('p.khalfi', 'Nour', 'Khalfi', '12345602', '50000002', date(1985, 7, 25)),
    ('p.hammami', 'Omar', 'Hammami', '12345603', '50000003', date(2001, 1, 5)),
    ('p.bouzid', 'Ines', 'Bouzid', '12345604', '50000004', date(1978, 11, 30)),
    ('p.chebbi', 'Rania', 'Chebbi', '12345605', '50000005', date(1995, 5, 18)),
]

REASONS = ['Consultation de contrôle', 'Douleurs thoraciques', 'Éruption cutanée',
           'Vaccination', 'Migraines', 'Baisse de la vue', 'Suivi tension',
           'Bilan annuel', 'Fièvre persistante', 'Renouvellement ordonnance']


class Command(BaseCommand):
    help = 'Ajoute 5 spécialités, 5 médecins, 5 patients, 10 rendez-vous et le groupe Secrétaires.'

    def handle(self, *args, **options):
        specs = {name: Specialty.objects.get_or_create(name=name)[0] for name in SPECIALTIES}

        doctors = []
        for username, first, last, lic, phone, spec_names in DOCTORS:
            doc, _ = Doctor.objects.get_or_create(
                username=username,
                defaults=dict(first_name=first, last_name=last, license_number=lic, phone=phone),
            )
            doc.specialties.set([specs[s] for s in spec_names])
            doctors.append(doc)

        patients = []
        for username, first, last, cin, phone, birth in PATIENTS:
            pat, _ = Patient.objects.get_or_create(
                username=username,
                defaults=dict(first_name=first, last_name=last, national_id=cin,
                              phone=phone, birth_date=birth),
            )
            patients.append(pat)

        # 10 rendez-vous à venir (créneaux à 9h, 10h, ... à partir de demain)
        base = (timezone.localtime() + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
        created = 0
        for i in range(10):
            appt_date = base + timedelta(days=i // 3, hours=i % 3)
            _, was_created = Appointment.objects.get_or_create(
                doctor=doctors[i % 5],
                appointment_date=appt_date,
                defaults=dict(patient=patients[(i * 2) % 5], reason=REASONS[i]),
            )
            created += was_created

        # Groupe Secrétaires : view/add/change sur Appointment, view sur le reste
        group, _ = Group.objects.get_or_create(name='Secrétaires')
        codenames = ['view_appointment', 'add_appointment', 'change_appointment',
                     'view_doctor', 'view_patient', 'view_specialty']
        group.permissions.set(Permission.objects.filter(codename__in=codenames))

        self.stdout.write(self.style.SUCCESS(
            f'OK : {Specialty.objects.count()} spécialités, {Doctor.objects.count()} médecins, '
            f'{Patient.objects.count()} patients, {Appointment.objects.count()} RDV '
            f'({created} créés), groupe « Secrétaires » prêt.'
        ))

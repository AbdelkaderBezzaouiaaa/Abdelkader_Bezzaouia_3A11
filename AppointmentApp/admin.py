from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

from .models import Appointment


# ---------------------------------------------------------------------------
# Filtre personnalisé : selon la date du rendez-vous
# ---------------------------------------------------------------------------
class DateRangeFilter(admin.SimpleListFilter):
    title = 'Date du rendez-vous'
    parameter_name = 'periode'

    def lookups(self, request, model_admin):
        return (
            ('today', "Aujourd'hui"),
            ('week', 'Cette semaine'),
            ('upcoming', 'À venir'),
        )

    def queryset(self, request, queryset):
        today = timezone.localdate()
        if self.value() == 'today':
            return queryset.filter(appointment_date__date=today)
        if self.value() == 'week':
            start = today - timedelta(days=today.weekday())  # lundi
            end = start + timedelta(days=6)                  # dimanche
            return queryset.filter(appointment_date__date__range=(start, end))
        if self.value() == 'upcoming':
            return queryset.filter(appointment_date__gte=timezone.now())
        return queryset


# ---------------------------------------------------------------------------
# Actions en masse
# ---------------------------------------------------------------------------
@admin.action(description='Confirmer les rendez-vous sélectionnés', permissions=['change'])
def mark_as_confirmed(modeladmin, request, queryset):
    updated = queryset.update(status=Appointment.Status.CONFIRMED)
    modeladmin.message_user(request, f"{updated} rendez-vous confirmé(s).")


@admin.action(description='Annuler les rendez-vous sélectionnés', permissions=['change'])
def mark_as_cancelled(modeladmin, request, queryset):
    updated = queryset.update(status=Appointment.Status.CANCELLED)
    modeladmin.message_user(request, f"{updated} rendez-vous annulé(s).")


# ---------------------------------------------------------------------------
# Inline : historique des rendez-vous dans la fiche du patient
# ---------------------------------------------------------------------------
class AppointmentInline(admin.StackedInline):
    model = Appointment
    extra = 0
    fields = ('doctor', 'appointment_date', 'duration_minutes', 'status', 'reason', 'prescription')
    ordering = ('-appointment_date',)


# ---------------------------------------------------------------------------
# ModelAdmin
# ---------------------------------------------------------------------------
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('appointment_date', 'doctor', 'patient', 'duration_minutes', 'status')
    list_filter = ('status', 'doctor', DateRangeFilter)
    list_editable = ('status',)
    search_fields = (
        'patient__last_name',
        'patient__national_id',
        'doctor__last_name',
        'doctor__license_number',
    )
    ordering = ('-appointment_date',)
    list_per_page = 10
    autocomplete_fields = ('doctor', 'patient')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Participants', {'fields': ('doctor', 'patient')}),
        ('Planification', {'fields': ('appointment_date', 'duration_minutes', 'status')}),
        ('Dossier', {'fields': ('reason', 'prescription')}),
        ('Suivi', {'fields': ('created_at', 'updated_at')}),
    )
    actions = [mark_as_confirmed, mark_as_cancelled]

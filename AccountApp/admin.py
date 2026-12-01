from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from AppointmentApp.admin import AppointmentInline

from .models import Doctor, Patient, Specialty, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    # UserAdmin garantit que le mot de passe est toujours haché.
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations personnelles', {
            'classes': ('wide',),
            'fields': ('first_name', 'last_name', 'email'),
        }),
    )


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'license_number', 'phone')
    list_filter = ('specialties',)
    search_fields = ('license_number', 'last_name', 'first_name')
    ordering = ('last_name',)
    filter_horizontal = ('specialties',)
    fieldsets = (
        ('Compte', {'fields': ('username', 'first_name', 'last_name', 'email')}),
        ('Médecin', {'fields': ('license_number', 'phone', 'specialties')}),
    )

    def get_readonly_fields(self, request, obj=None):
        # Identifiant métier non modifiable après la création
        return ('license_number',) if obj else ()


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'national_id', 'phone', 'birth_date')
    search_fields = ('last_name', 'first_name', 'national_id')
    ordering = ('last_name',)
    inlines = [AppointmentInline]
    fieldsets = (
        ('Compte', {'fields': ('username', 'first_name', 'last_name', 'email')}),
        ('Patient', {'fields': ('national_id', 'phone', 'birth_date')}),
    )

    def get_readonly_fields(self, request, obj=None):
        # Identifiant métier non modifiable après la création
        return ('national_id',) if obj else ()

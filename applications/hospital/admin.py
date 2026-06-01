from django.contrib import admin
from .models import Clinique, Specialite, Medecin, Patient, Personnel, RendezVous, Consultation


@admin.register(Clinique)
class CliniqueAdmin(admin.ModelAdmin):
    list_display  = ('nom', 'telephone', 'email', 'actif')
    list_filter   = ('actif',)
    search_fields = ('nom', 'adresse')


@admin.register(Specialite)
class SpecialiteAdmin(admin.ModelAdmin):
    list_display  = ('nom',)
    search_fields = ('nom',)


@admin.register(Medecin)
class MedecinAdmin(admin.ModelAdmin):
    list_display  = ('matricule', 'utilisateur', 'specialite', 'clinique', 'disponible')
    list_filter   = ('specialite', 'clinique', 'disponible')
    search_fields = ('matricule', 'utilisateur__first_name', 'utilisateur__last_name')


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display  = ('numero_dossier', 'utilisateur', 'sexe', 'groupe_sanguin', 'actif')
    list_filter   = ('sexe', 'groupe_sanguin', 'actif')
    search_fields = ('numero_dossier', 'utilisateur__first_name', 'utilisateur__last_name')


@admin.register(Personnel)
class PersonnelAdmin(admin.ModelAdmin):
    list_display  = ('matricule', 'utilisateur', 'poste', 'clinique', 'actif')
    list_filter   = ('poste', 'clinique', 'actif')
    search_fields = ('matricule', 'utilisateur__first_name', 'utilisateur__last_name')


@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display  = ('patient', 'medecin', 'date_heure', 'statut', 'urgence')
    list_filter   = ('statut', 'urgence', 'clinique')
    search_fields = ('patient__numero_dossier', 'medecin__matricule')
    date_hierarchy = 'date_heure'


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display  = ('rendez_vous', 'tension', 'temperature', 'date_creation')
    search_fields = ('diagnostic', 'rendez_vous__patient__numero_dossier')

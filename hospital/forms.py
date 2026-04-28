from django import forms
from .models import Clinique, Specialite, Medecin, Patient, Personnel, RendezVous, Consultation


WIDGET_INPUT  = lambda ph='': forms.TextInput(attrs={'class': 'form-control', 'placeholder': ph})
WIDGET_TEXT   = lambda ph='': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': ph})
WIDGET_DATE   = lambda: forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
WIDGET_DTIME  = lambda: forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'})
WIDGET_SELECT = lambda: forms.Select(attrs={'class': 'form-select'})
WIDGET_EMAIL  = lambda: forms.EmailInput(attrs={'class': 'form-control'})
WIDGET_CHECK  = lambda: forms.CheckboxInput(attrs={'class': 'form-check-input'})


class CliniqueForm(forms.ModelForm):
    class Meta:
        model   = Clinique
        fields  = ['nom', 'adresse', 'telephone', 'email', 'description', 'actif']
        widgets = {
            'nom':         WIDGET_INPUT('Nom de la clinique'),
            'adresse':     WIDGET_TEXT('Adresse complète'),
            'telephone':   WIDGET_INPUT('+509 XXXX XXXX'),
            'email':       WIDGET_EMAIL(),
            'description': WIDGET_TEXT('Description de la clinique'),
            'actif':       WIDGET_CHECK(),
        }
        labels = {
            'nom': 'Nom', 'adresse': 'Adresse', 'telephone': 'Téléphone',
            'email': 'E-mail', 'description': 'Description', 'actif': 'Active',
        }


class SpecialiteForm(forms.ModelForm):
    class Meta:
        model   = Specialite
        fields  = ['nom', 'description']
        widgets = {
            'nom':         WIDGET_INPUT('Ex : Cardiologie'),
            'description': WIDGET_TEXT(),
        }


class MedecinForm(forms.ModelForm):
    class Meta:
        model   = Medecin
        fields  = ['matricule', 'specialite', 'clinique', 'telephone',
                   'disponible', 'date_embauche', 'biographie']
        widgets = {
            'matricule':     WIDGET_INPUT('MED-0001'),
            'specialite':    WIDGET_SELECT(),
            'clinique':      WIDGET_SELECT(),
            'telephone':     WIDGET_INPUT('+509 XXXX XXXX'),
            'disponible':    WIDGET_CHECK(),
            'date_embauche': WIDGET_DATE(),
            'biographie':    WIDGET_TEXT('Biographie du médecin'),
        }
        labels = {
            'matricule': 'Matricule', 'specialite': 'Spécialité',
            'clinique': 'Clinique', 'telephone': 'Téléphone',
            'disponible': 'Disponible', 'date_embauche': 'Date d\'embauche',
            'biographie': 'Biographie',
        }


class PatientForm(forms.ModelForm):
    class Meta:
        model   = Patient
        fields  = [
            'numero_dossier', 'date_naissance', 'sexe', 'groupe_sanguin',
            'adresse', 'telephone', 'contact_urgence_nom', 'contact_urgence_tel',
            'allergies', 'antecedents', 'actif'
        ]
        widgets = {
            'numero_dossier':     WIDGET_INPUT('PAT-0001'),
            'date_naissance':     WIDGET_DATE(),
            'sexe':               WIDGET_SELECT(),
            'groupe_sanguin':     WIDGET_SELECT(),
            'adresse':            WIDGET_TEXT('Adresse du patient'),
            'telephone':          WIDGET_INPUT('+509 XXXX XXXX'),
            'contact_urgence_nom':WIDGET_INPUT('Nom du contact'),
            'contact_urgence_tel':WIDGET_INPUT('+509 XXXX XXXX'),
            'allergies':          WIDGET_TEXT('Allergies connues'),
            'antecedents':        WIDGET_TEXT('Antécédents médicaux'),
            'actif':              WIDGET_CHECK(),
        }
        labels = {
            'numero_dossier': 'N° Dossier', 'date_naissance': 'Date de naissance',
            'sexe': 'Sexe', 'groupe_sanguin': 'Groupe sanguin',
            'adresse': 'Adresse', 'telephone': 'Téléphone',
            'contact_urgence_nom': 'Contact urgence (nom)',
            'contact_urgence_tel': 'Contact urgence (tél)',
            'allergies': 'Allergies', 'antecedents': 'Antécédents médicaux',
            'actif': 'Actif',
        }


class PersonnelForm(forms.ModelForm):
    class Meta:
        model   = Personnel
        fields  = ['matricule', 'poste', 'clinique', 'telephone', 'date_embauche', 'actif']
        widgets = {
            'matricule':     WIDGET_INPUT('PER-0001'),
            'poste':         WIDGET_SELECT(),
            'clinique':      WIDGET_SELECT(),
            'telephone':     WIDGET_INPUT('+509 XXXX XXXX'),
            'date_embauche': WIDGET_DATE(),
            'actif':         WIDGET_CHECK(),
        }
        labels = {
            'matricule': 'Matricule', 'poste': 'Poste',
            'clinique': 'Clinique', 'telephone': 'Téléphone',
            'date_embauche': 'Date d\'embauche', 'actif': 'Actif',
        }


class RendezVousForm(forms.ModelForm):
    class Meta:
        model   = RendezVous
        fields  = ['patient', 'medecin', 'clinique', 'date_heure', 'motif', 'statut', 'urgence', 'notes']
        widgets = {
            'patient':    WIDGET_SELECT(),
            'medecin':    WIDGET_SELECT(),
            'clinique':   WIDGET_SELECT(),
            'date_heure': WIDGET_DTIME(),
            'motif':      WIDGET_TEXT('Motif de la consultation'),
            'statut':     WIDGET_SELECT(),
            'urgence':    WIDGET_SELECT(),
            'notes':      WIDGET_TEXT('Notes supplémentaires'),
        }
        labels = {
            'patient': 'Patient', 'medecin': 'Médecin',
            'clinique': 'Clinique', 'date_heure': 'Date et heure',
            'motif': 'Motif', 'statut': 'Statut', 'urgence': 'Niveau d\'urgence',
            'notes': 'Notes',
        }


class ConsultationForm(forms.ModelForm):
    class Meta:
        model   = Consultation
        fields  = ['diagnostic', 'traitement', 'ordonnance', 'tension', 'temperature', 'poids', 'taille']
        widgets = {
            'diagnostic':   WIDGET_TEXT('Diagnostic établi'),
            'traitement':   WIDGET_TEXT('Traitement prescrit'),
            'ordonnance':   WIDGET_TEXT('Médicaments et posologie'),
            'tension':      WIDGET_INPUT('Ex : 120/80'),
            'temperature':  forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'poids':        forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'taille':       forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
        }
        labels = {
            'diagnostic': 'Diagnostic', 'traitement': 'Traitement',
            'ordonnance': 'Ordonnance', 'tension': 'Tension artérielle',
            'temperature': 'Température (°C)', 'poids': 'Poids (kg)', 'taille': 'Taille (cm)',
        }

"""Formulaires clients - Pharmacie Pro"""
from django import forms
from .models import Client, Ordonnance

W = {'class':'form-control'}
WS = {'class':'form-select'}

class FormulaireClient(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['prenom','nom','type_client','sexe','date_naissance','telephone','telephone_2',
                  'email','adresse','ville','groupe_sanguin','allergies','antecedents',
                  'medecin_traitant','numero_assurance','compagnie_assurance','taux_couverture',
                  'remise_client','notes']
        widgets = {
            'prenom': forms.TextInput(attrs=W),
            'nom': forms.TextInput(attrs=W),
            'type_client': forms.Select(attrs=WS),
            'sexe': forms.Select(attrs=WS),
            'date_naissance': forms.DateInput(attrs={**W,'type':'date'}),
            'telephone': forms.TextInput(attrs=W),
            'telephone_2': forms.TextInput(attrs=W),
            'email': forms.EmailInput(attrs=W),
            'adresse': forms.Textarea(attrs={**W,'rows':2}),
            'ville': forms.TextInput(attrs=W),
            'groupe_sanguin': forms.TextInput(attrs=W),
            'allergies': forms.Textarea(attrs={**W,'rows':2}),
            'antecedents': forms.Textarea(attrs={**W,'rows':2}),
            'medecin_traitant': forms.TextInput(attrs=W),
            'numero_assurance': forms.TextInput(attrs=W),
            'compagnie_assurance': forms.TextInput(attrs=W),
            'taux_couverture': forms.NumberInput(attrs={**W,'step':'0.01','min':'0','max':'100'}),
            'remise_client': forms.NumberInput(attrs={**W,'step':'0.01','min':'0','max':'100'}),
            'notes': forms.Textarea(attrs={**W,'rows':2}),
        }

class FormulaireOrdonnance(forms.ModelForm):
    class Meta:
        model = Ordonnance
        fields = ['client','medecin','specialite_medecin','date_prescription',
                  'date_expiration','diagnostic','image','notes']
        widgets = {
            'client': forms.Select(attrs=WS),
            'medecin': forms.TextInput(attrs=W),
            'specialite_medecin': forms.TextInput(attrs=W),
            'date_prescription': forms.DateInput(attrs={**W,'type':'date'}),
            'date_expiration': forms.DateInput(attrs={**W,'type':'date'}),
            'diagnostic': forms.Textarea(attrs={**W,'rows':2}),
            'notes': forms.Textarea(attrs={**W,'rows':2}),
        }

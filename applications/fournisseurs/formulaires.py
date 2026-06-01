"""Formulaires fournisseurs - Pharmacie Pro"""
from django import forms
from .models import Fournisseur

W = {'class':'form-control'}
WS = {'class':'form-select'}

class FormulaireFournisseur(forms.ModelForm):
    class Meta:
        model = Fournisseur
        fields = ['nom','type_fournisseur','contact_principal','email','telephone','telephone_2',
                  'adresse','ville','pays','numero_registre','numero_nif',
                  'delai_livraison','remise_habituelle','credit_max','conditions_paiement',
                  'mode_paiement','note','actif','notes']
        widgets = {
            'nom': forms.TextInput(attrs=W),
            'type_fournisseur': forms.Select(attrs=WS),
            'contact_principal': forms.TextInput(attrs=W),
            'email': forms.EmailInput(attrs=W),
            'telephone': forms.TextInput(attrs=W),
            'telephone_2': forms.TextInput(attrs=W),
            'adresse': forms.Textarea(attrs={**W,'rows':2}),
            'ville': forms.TextInput(attrs=W),
            'pays': forms.TextInput(attrs=W),
            'numero_registre': forms.TextInput(attrs=W),
            'numero_nif': forms.TextInput(attrs=W),
            'delai_livraison': forms.NumberInput(attrs={**W,'min':'0'}),
            'remise_habituelle': forms.NumberInput(attrs={**W,'step':'0.01','min':'0','max':'100'}),
            'credit_max': forms.NumberInput(attrs={**W,'step':'0.01','min':'0'}),
            'conditions_paiement': forms.TextInput(attrs=W),
            'mode_paiement': forms.TextInput(attrs=W),
            'note': forms.NumberInput(attrs={**W,'min':'1','max':'5'}),
            'notes': forms.Textarea(attrs={**W,'rows':2}),
            'actif': forms.CheckboxInput(attrs={'class':'form-check-input'}),
        }

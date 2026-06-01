"""
Formulaires des médicaments - Pharmacie Pro
"""

from django import forms
from .models import Medicament, CategoriesMedicament, FormePharmaceutique

WIDGET_INPUT = {'class': 'form-control'}
WIDGET_SELECT = {'class': 'form-select'}
WIDGET_TEXTAREA = {'class': 'form-control', 'rows': 3}
WIDGET_CHECKBOX = {'class': 'form-check-input'}


class FormulaireMedicament(forms.ModelForm):
    class Meta:
        model = Medicament
        fields = [
            'code', 'code_barre', 'denomination', 'dci', 'numero_amm',
            'categorie', 'forme', 'type_prescription', 'dosage', 'conditionnement',
            'composition', 'indication', 'contre_indication', 'effets_secondaires',
            'posologie', 'conservation', 'prix_achat', 'prix_vente', 'taux_tva',
            'seuil_alerte', 'stock_minimum', 'unite_stock', 'image',
            'est_generique', 'actif', 'notes'
        ]
        widgets = {
            'code': forms.TextInput(attrs=WIDGET_INPUT),
            'code_barre': forms.TextInput(attrs=WIDGET_INPUT),
            'denomination': forms.TextInput(attrs=WIDGET_INPUT),
            'dci': forms.TextInput(attrs=WIDGET_INPUT),
            'numero_amm': forms.TextInput(attrs=WIDGET_INPUT),
            'categorie': forms.Select(attrs=WIDGET_SELECT),
            'forme': forms.Select(attrs=WIDGET_SELECT),
            'type_prescription': forms.Select(attrs=WIDGET_SELECT),
            'dosage': forms.TextInput(attrs=WIDGET_INPUT),
            'conditionnement': forms.TextInput(attrs=WIDGET_INPUT),
            'composition': forms.Textarea(attrs=WIDGET_TEXTAREA),
            'indication': forms.Textarea(attrs=WIDGET_TEXTAREA),
            'contre_indication': forms.Textarea(attrs=WIDGET_TEXTAREA),
            'effets_secondaires': forms.Textarea(attrs=WIDGET_TEXTAREA),
            'posologie': forms.Textarea(attrs=WIDGET_TEXTAREA),
            'conservation': forms.TextInput(attrs=WIDGET_INPUT),
            'prix_achat': forms.NumberInput(attrs={**WIDGET_INPUT, 'step': '0.01', 'min': '0'}),
            'prix_vente': forms.NumberInput(attrs={**WIDGET_INPUT, 'step': '0.01', 'min': '0'}),
            'taux_tva': forms.NumberInput(attrs={**WIDGET_INPUT, 'step': '0.01', 'min': '0'}),
            'seuil_alerte': forms.NumberInput(attrs={**WIDGET_INPUT, 'min': '0'}),
            'stock_minimum': forms.NumberInput(attrs={**WIDGET_INPUT, 'min': '0'}),
            'unite_stock': forms.TextInput(attrs=WIDGET_INPUT),
            'notes': forms.Textarea(attrs=WIDGET_TEXTAREA),
            'est_generique': forms.CheckboxInput(attrs=WIDGET_CHECKBOX),
            'actif': forms.CheckboxInput(attrs=WIDGET_CHECKBOX),
        }


class FormulaireCategorie(forms.ModelForm):
    class Meta:
        model = CategoriesMedicament
        fields = ['nom', 'code', 'description', 'couleur', 'icone', 'actif']
        widgets = {
            'nom': forms.TextInput(attrs=WIDGET_INPUT),
            'code': forms.TextInput(attrs=WIDGET_INPUT),
            'description': forms.Textarea(attrs=WIDGET_TEXTAREA),
            'couleur': forms.TextInput(attrs={**WIDGET_INPUT, 'type': 'color'}),
            'icone': forms.TextInput(attrs=WIDGET_INPUT),
            'actif': forms.CheckboxInput(attrs=WIDGET_CHECKBOX),
        }


class FormulaireFormePharmaceutique(forms.ModelForm):
    class Meta:
        model = FormePharmaceutique
        fields = ['nom', 'code', 'description', 'unite_mesure']
        widgets = {
            'nom': forms.TextInput(attrs=WIDGET_INPUT),
            'code': forms.TextInput(attrs=WIDGET_INPUT),
            'description': forms.Textarea(attrs=WIDGET_TEXTAREA),
            'unite_mesure': forms.TextInput(attrs=WIDGET_INPUT),
        }

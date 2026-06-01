"""Formulaires stock - Pharmacie Pro"""
from django import forms
from .models import Lot

class FormulaireAjoutLot(forms.ModelForm):
    class Meta:
        model = Lot
        fields = ['medicament','numero_lot','date_fabrication','date_expiration',
                  'quantite_initiale','prix_achat_unitaire','emplacement','fournisseur','notes']
        widgets = {
            'medicament': forms.Select(attrs={'class':'form-select'}),
            'numero_lot': forms.TextInput(attrs={'class':'form-control'}),
            'date_fabrication': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'date_expiration': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'quantite_initiale': forms.NumberInput(attrs={'class':'form-control','min':'1'}),
            'prix_achat_unitaire': forms.NumberInput(attrs={'class':'form-control','step':'0.01','min':'0'}),
            'emplacement': forms.TextInput(attrs={'class':'form-control'}),
            'fournisseur': forms.Select(attrs={'class':'form-select'}),
            'notes': forms.Textarea(attrs={'class':'form-control','rows':2}),
        }

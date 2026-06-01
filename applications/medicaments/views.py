"""
Vues des médicaments - Pharmacie Pro
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Sum
from django.core.paginator import Paginator

from .models import Medicament, CategoriesMedicament, FormePharmaceutique
from .formulaires import (
    FormulaireMedicament,
    FormulaireCategorie,
    FormulaireFormePharmaceutique,
)
from applications.accounts.decorateurs import permission_requise
from applications.accounts.models import JournalActivite


@login_required
def liste_medicaments(request):
    """Liste des médicaments."""
    medicaments = Medicament.objects.select_related("categorie", "forme").filter(
        actif=True
    )

    q = request.GET.get("q", "")
    categorie_id = request.GET.get("categorie", "")
    type_prescription = request.GET.get("prescription", "")
    statut_stock = request.GET.get("stock", "")

    if q:
        medicaments = medicaments.filter(
            Q(denomination__icontains=q)
            | Q(dci__icontains=q)
            | Q(code__icontains=q)
            | Q(code_barre__icontains=q)
        )
    if categorie_id:
        medicaments = medicaments.filter(categorie__id=categorie_id)
    if type_prescription:
        medicaments = medicaments.filter(type_prescription=type_prescription)

    # Ajouter infos stock
    medicaments_avec_stock = []
    for med in medicaments:
        stock = med.stock_actuel
        if statut_stock == "rupture" and stock > 0:
            continue
        if statut_stock == "faible" and (stock == 0 or stock > med.seuil_alerte):
            continue
        if statut_stock == "ok" and stock <= med.seuil_alerte:
            continue
        medicaments_avec_stock.append((med, stock))

    paginator = Paginator(medicaments_avec_stock, 25)
    page = paginator.get_page(request.GET.get("page"))
    categories = CategoriesMedicament.objects.filter(actif=True)

    return render(
        request,
        "medicaments/liste.html",
        {
            "medicaments": page,
            "categories": categories,
            "types_prescription": Medicament.TYPES_PRESCRIPTION,
            "q": q,
            "categorie_id": categorie_id,
            "type_prescription": type_prescription,
            "statut_stock": statut_stock,
        },
    )


@login_required
def detail_medicament(request, pk):
    """Détail d'un médicament."""
    medicament = get_object_or_404(
        Medicament.objects.select_related("categorie", "forme"), pk=pk
    )
    lots = medicament.get_lots_disponibles()
    from applications.ventes.models import LigneVente
    from django.utils import timezone

    historique_ventes = (
        LigneVente.objects.filter(medicament=medicament, vente__statut="validee")
        .select_related("vente")
        .order_by("-vente__date_vente")[:10]
    )

    return render(
        request,
        "medicaments/detail.html",
        {
            "medicament": medicament,
            "lots": lots,
            "historique_ventes": historique_ventes,
        },
    )


@login_required
@permission_requise("peut_gerer_stock")
def creer_medicament(request):
    """Créer un médicament."""
    if request.method == "POST":
        formulaire = FormulaireMedicament(request.POST, request.FILES)
        if formulaire.is_valid():
            med = formulaire.save(commit=False)
            med.cree_par = request.user.username
            med.save()
            JournalActivite.objects.create(
                utilisateur=request.user,
                type_action="creation",
                module="Médicaments",
                description=f"Création médicament: {med.denomination}",
                objet_type="Medicament",
                objet_id=med.pk,
            )
            messages.success(
                request, f'Médicament "{med.denomination}" créé avec succès.'
            )
            return redirect("medicaments:detail", pk=med.pk)
    else:
        formulaire = FormulaireMedicament()

    return render(
        request,
        "medicaments/formulaire.html",
        {
            "formulaire": formulaire,
            "titre": "Ajouter un médicament",
            "bouton": "Enregistrer",
        },
    )


@login_required
@permission_requise("peut_gerer_stock")
def modifier_medicament(request, pk):
    """Modifier un médicament."""
    medicament = get_object_or_404(Medicament, pk=pk)
    if request.method == "POST":
        formulaire = FormulaireMedicament(
            request.POST, request.FILES, instance=medicament
        )
        if formulaire.is_valid():
            formulaire.save()
            messages.success(request, "Médicament modifié avec succès.")
            return redirect("medicaments:detail", pk=pk)
    else:
        formulaire = FormulaireMedicament(instance=medicament)

    return render(
        request,
        "medicaments/formulaire.html",
        {
            "formulaire": formulaire,
            "medicament": medicament,
            "titre": "Modifier le médicament",
            "bouton": "Enregistrer",
        },
    )


@login_required
@permission_requise("peut_gerer_stock")
def supprimer_medicament(request, pk):
    """Désactiver un médicament (suppression logique)."""
    medicament = get_object_or_404(Medicament, pk=pk)
    if request.method == "POST":
        medicament.actif = False
        medicament.save()
        messages.success(request, f'Médicament "{medicament.denomination}" désactivé.')
        return redirect("medicaments:liste")
    return render(
        request, "medicaments/confirmer_suppression.html", {"medicament": medicament}
    )


@login_required
def liste_categories(request):
    """Liste des catégories."""
    categories = CategoriesMedicament.objects.all()
    return render(request, "medicaments/categories.html", {"categories": categories})


@login_required
@permission_requise("peut_gerer_stock")
def creer_categorie(request):
    if request.method == "POST":
        f = FormulaireCategorie(request.POST)
        if f.is_valid():
            cat = f.save()
            messages.success(request, f'Catégorie "{cat.nom}" créée.')
            return redirect("medicaments:categories")
    else:
        f = FormulaireCategorie()
    return render(
        request,
        "medicaments/formulaire_categorie.html",
        {"formulaire": f, "titre": "Nouvelle catégorie"},
    )


@login_required
@permission_requise("peut_gerer_stock")
def modifier_categorie(request, pk):
    cat = get_object_or_404(CategoriesMedicament, pk=pk)
    if request.method == "POST":
        f = FormulaireCategorie(request.POST, instance=cat)
        if f.is_valid():
            f.save()
            messages.success(request, "Catégorie modifiée.")
            return redirect("medicaments:categories")
    else:
        f = FormulaireCategorie(instance=cat)
    return render(
        request,
        "medicaments/formulaire_categorie.html",
        {"formulaire": f, "titre": "Modifier catégorie", "categorie": cat},
    )


def api_medicament_info(request, pk):
    """API JSON pour les infos d'un médicament."""
    med = get_object_or_404(Medicament, pk=pk)
    lots = list(
        med.get_lots_disponibles().values(
            "id", "numero_lot", "quantite_disponible", "date_expiration"
        )
    )
    for lot in lots:
        lot["date_expiration"] = lot["date_expiration"].strftime("%d/%m/%Y")
    return JsonResponse(
        {
            "id": med.pk,
            "denomination": med.denomination,
            "prix_vente": float(med.prix_vente),
            "stock": med.stock_actuel,
            "lots": lots,
        }
    )

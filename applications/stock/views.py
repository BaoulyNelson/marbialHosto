"""
Vues du stock - Pharmacie Pro
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import timedelta

from .models import Lot, MouvementStock, AlerteStock, Inventaire, LigneInventaire
from applications.medicaments.models import Medicament
from applications.accounts.decorateurs import permission_requise
from applications.accounts.models import JournalActivite


@login_required
@permission_requise("peut_gerer_stock")
def tableau_stock(request):
    """Vue principale du stock."""
    today = timezone.now().date()
    date_alerte = today + timedelta(days=90)

    # Statistiques
    total_medicaments = Medicament.objects.filter(actif=True).count()
    medicaments_avec_stock = []
    ruptures = 0
    sous_seuil = 0
    for med in Medicament.objects.filter(actif=True):
        stock = med.stock_actuel
        if stock == 0:
            ruptures += 1
        elif stock <= med.seuil_alerte:
            sous_seuil += 1
        medicaments_avec_stock.append(med)

    lots_expiration = Lot.objects.filter(
        actif=True,
        quantite_disponible__gt=0,
        date_expiration__lte=date_alerte,
        date_expiration__gte=today,
    ).count()
    lots_expires = Lot.objects.filter(
        actif=True, quantite_disponible__gt=0, date_expiration__lt=today
    ).count()

    valeur_stock = (
        Lot.objects.filter(actif=True, quantite_disponible__gt=0).aggregate(
            total=Sum("quantite_disponible")
        )["total"]
        or 0
    )

    alertes_non_lues = AlerteStock.objects.filter(est_resolue=False).count()

    return render(
        request,
        "stock/tableau.html",
        {
            "total_medicaments": total_medicaments,
            "ruptures": ruptures,
            "sous_seuil": sous_seuil,
            "lots_expiration": lots_expiration,
            "lots_expires": lots_expires,
            "alertes_non_lues": alertes_non_lues,
        },
    )


@login_required
@permission_requise("peut_gerer_stock")
def liste_lots(request):
    """Liste de tous les lots."""
    lots = Lot.objects.select_related("medicament", "fournisseur").filter(actif=True)

    q = request.GET.get("q", "")
    filtre_expiration = request.GET.get("expiration", "")
    medicament_id = request.GET.get("medicament", "")

    if q:
        lots = lots.filter(
            Q(numero_lot__icontains=q)
            | Q(medicament__denomination__icontains=q)
            | Q(medicament__code__icontains=q)
        )
    if medicament_id:
        lots = lots.filter(medicament__id=medicament_id)

    today = timezone.now().date()
    if filtre_expiration == "expire":
        lots = lots.filter(date_expiration__lt=today)
    elif filtre_expiration == "critique":
        lots = lots.filter(
            date_expiration__gte=today, date_expiration__lte=today + timedelta(days=30)
        )
    elif filtre_expiration == "attention":
        lots = lots.filter(
            date_expiration__gte=today + timedelta(days=30),
            date_expiration__lte=today + timedelta(days=90),
        )

    paginator = Paginator(lots.order_by("date_expiration"), 25)
    page = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "stock/lots.html",
        {"lots": page, "q": q, "filtre_expiration": filtre_expiration},
    )


@login_required
@permission_requise("peut_gerer_stock")
def ajouter_lot(request):
    """Ajouter un lot directement (ajustement de stock)."""
    from .formulaires import FormulaireAjoutLot

    if request.method == "POST":
        formulaire = FormulaireAjoutLot(request.POST)
        if formulaire.is_valid():
            lot = formulaire.save(commit=False)
            lot.cree_par = request.user
            lot.quantite_disponible = lot.quantite_initiale
            lot.save()

            MouvementStock.objects.create(
                lot=lot,
                type_mouvement="entree_ajustement",
                quantite=lot.quantite_initiale,
                quantite_avant=0,
                quantite_apres=lot.quantite_initiale,
                prix_unitaire=lot.prix_achat_unitaire,
                reference=f"AJOUT-{lot.numero_lot}",
                utilisateur=request.user,
                motif="Ajout manuel de lot",
            )

            JournalActivite.objects.create(
                utilisateur=request.user,
                type_action="stock",
                module="Stock",
                description=f"Lot ajouté: {lot.medicament.denomination} - Lot {lot.numero_lot} - Qté: {lot.quantite_initiale}",
            )
            messages.success(request, f"Lot {lot.numero_lot} ajouté avec succès.")
            return redirect("stock:lots")
    else:
        formulaire = FormulaireAjoutLot()

    return render(
        request,
        "stock/formulaire_lot.html",
        {"formulaire": formulaire, "titre": "Ajouter un lot"},
    )


@login_required
@permission_requise("peut_gerer_stock")
def mouvements_stock(request):
    """Historique des mouvements de stock."""
    mouvements = MouvementStock.objects.select_related(
        "lot__medicament", "utilisateur"
    ).order_by("-date_mouvement")

    q = request.GET.get("q", "")
    type_filtre = request.GET.get("type", "")
    date_debut = request.GET.get("date_debut", "")
    date_fin = request.GET.get("date_fin", "")

    if q:
        mouvements = mouvements.filter(
            Q(lot__medicament__denomination__icontains=q)
            | Q(reference__icontains=q)
            | Q(lot__numero_lot__icontains=q)
        )
    if type_filtre:
        mouvements = mouvements.filter(type_mouvement=type_filtre)
    if date_debut:
        mouvements = mouvements.filter(date_mouvement__date__gte=date_debut)
    if date_fin:
        mouvements = mouvements.filter(date_mouvement__date__lte=date_fin)

    paginator = Paginator(mouvements, 30)
    page = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "stock/mouvements.html",
        {
            "mouvements": page,
            "types": MouvementStock.TYPES_MOUVEMENT,
            "q": q,
            "type_filtre": type_filtre,
        },
    )


@login_required
@permission_requise("peut_gerer_stock")
def alertes_stock(request):
    """Alertes de stock."""
    alertes = AlerteStock.objects.select_related("medicament", "lot").filter(
        est_resolue=False
    )
    paginator = Paginator(alertes, 25)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "stock/alertes.html", {"alertes": page})


@login_required
@permission_requise("peut_gerer_stock")
def resoudre_alerte(request, pk):
    """Marquer une alerte comme résolue."""
    alerte = get_object_or_404(AlerteStock, pk=pk)
    alerte.est_resolue = True
    alerte.est_lue = True
    alerte.date_lecture = timezone.now()
    alerte.lue_par = request.user
    alerte.save()
    messages.success(request, "Alerte marquée comme résolue.")
    return redirect("stock:alertes")


@login_required
@permission_requise("peut_gerer_stock")
def inventaire_liste(request):
    """Liste des inventaires."""
    inventaires = Inventaire.objects.select_related("responsable").order_by(
        "-date_debut"
    )
    paginator = Paginator(inventaires, 20)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "stock/inventaires.html", {"inventaires": page})


@login_required
@permission_requise("peut_gerer_stock")
def nouvel_inventaire(request):
    """Démarrer un nouvel inventaire."""
    if request.method == "POST":
        description = request.POST.get("description", "")
        inventaire = Inventaire.objects.create(
            description=description,
            responsable=request.user,
        )
        # Pré-remplir avec tous les lots actifs
        for lot in Lot.objects.filter(actif=True):
            LigneInventaire.objects.create(
                inventaire=inventaire,
                lot=lot,
                quantite_theorique=lot.quantite_disponible,
            )
        messages.success(request, f"Inventaire {inventaire.reference} démarré.")
        return redirect("stock:inventaire_detail", pk=inventaire.pk)
    return render(request, "stock/nouvel_inventaire.html")


@login_required
@permission_requise("peut_gerer_stock")
def inventaire_detail(request, pk):
    """Détail d'un inventaire."""
    inventaire = get_object_or_404(Inventaire, pk=pk)
    lignes = inventaire.lignes.select_related("lot__medicament").all()

    if request.method == "POST" and inventaire.statut == "en_cours":
        # Sauvegarder les comptages
        for ligne in lignes:
            valeur = request.POST.get(f"qte_{ligne.pk}", "")
            if valeur:
                ligne.quantite_comptee = int(valeur)
                ligne.save()
        messages.success(request, "Comptages sauvegardés.")
        return redirect("stock:inventaire_detail", pk=pk)

    return render(
        request,
        "stock/inventaire_detail.html",
        {"inventaire": inventaire, "lignes": lignes},
    )

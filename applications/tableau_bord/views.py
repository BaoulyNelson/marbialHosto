"""
Vues du tableau de bord - Pharmacie Pro
"""

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q, Avg
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone
from django.http import JsonResponse
import json
from datetime import timedelta, date

from applications.medicaments.models import Medicament
from applications.stock.models import Lot, AlerteStock, MouvementStock
from applications.ventes.models import Vente, LigneVente
from applications.achats.models import CommandeAchat
from applications.clients.models import Client
from applications.fournisseurs.models import Fournisseur
from applications.caisse.models import SessionCaisse
from django.db import models


@login_required
def accueil(request):
    """Tableau de bord principal."""
    today = timezone.now().date()
    debut_mois = today.replace(day=1)
    hier = today - timedelta(days=1)

    # === STATISTIQUES DU JOUR ===
    ventes_aujourd_hui = Vente.objects.filter(
        statut='validee',
        date_vente__date=today
    )
    ca_aujourd_hui = ventes_aujourd_hui.aggregate(
        total=Sum('montant_total')
    )['total'] or 0
    nb_ventes_aujourd_hui = ventes_aujourd_hui.count()

    # CA hier pour comparaison
    ca_hier = Vente.objects.filter(
        statut='validee', date_vente__date=hier
    ).aggregate(total=Sum('montant_total'))['total'] or 0

    variation_ca = 0
    if ca_hier > 0:
        variation_ca = ((ca_aujourd_hui - ca_hier) / ca_hier) * 100

    # === STATISTIQUES DU MOIS ===
    ventes_mois = Vente.objects.filter(
        statut='validee',
        date_vente__date__gte=debut_mois
    )
    ca_mois = ventes_mois.aggregate(total=Sum('montant_total'))['total'] or 0
    nb_ventes_mois = ventes_mois.count()

    # === STOCK ===
    nb_medicaments = Medicament.objects.filter(actif=True).count()
    nb_ruptures = sum(1 for m in Medicament.objects.filter(actif=True) if m.est_en_rupture)
    nb_sous_seuil = sum(1 for m in Medicament.objects.filter(actif=True) if m.est_sous_seuil)

    # Lots expirant bientôt (90 jours)
    date_alerte = today + timedelta(days=90)
    lots_expiration = Lot.objects.filter(
        actif=True,
        quantite_disponible__gt=0,
        date_expiration__lte=date_alerte,
        date_expiration__gte=today
    ).count()
    lots_expires = Lot.objects.filter(
        actif=True,
        quantite_disponible__gt=0,
        date_expiration__lt=today
    ).count()

    # Valeur totale du stock
    valeur_stock = Lot.objects.filter(
        actif=True, quantite_disponible__gt=0
    ).aggregate(
        total=Sum(
            models.ExpressionWrapper(
                models.F('quantite_disponible') * models.F('prix_achat_unitaire'),
                output_field=models.DecimalField()
            )
        )
    )['total'] or 0

    # === CLIENTS ===
    nb_clients = Client.objects.filter(actif=True).count()
    nouveaux_clients_mois = Client.objects.filter(
        date_creation__date__gte=debut_mois
    ).count()

    # === FOURNISSEURS ===
    nb_fournisseurs = Fournisseur.objects.filter(actif=True).count()
    commandes_en_cours = CommandeAchat.objects.filter(
        statut__in=['envoyee', 'partiellement_recue']
    ).count()

    # === GRAPHIQUE VENTES 7 JOURS ===
    ventes_7j = []
    labels_7j = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        total = Vente.objects.filter(
            statut='validee', date_vente__date=d
        ).aggregate(total=Sum('montant_total'))['total'] or 0
        ventes_7j.append(float(total))
        labels_7j.append(d.strftime('%d/%m'))

    # === GRAPHIQUE VENTES 6 MOIS ===
    ventes_6m = []
    labels_6m = []
    for i in range(5, -1, -1):
        annee = today.year
        mois = today.month - i
        while mois <= 0:
            mois += 12
            annee -= 1
        debut = date(annee, mois, 1)
        if mois == 12:
            fin = date(annee + 1, 1, 1)
        else:
            fin = date(annee, mois + 1, 1)
        total = Vente.objects.filter(
            statut='validee',
            date_vente__date__gte=debut,
            date_vente__date__lt=fin
        ).aggregate(total=Sum('montant_total'))['total'] or 0
        ventes_6m.append(float(total))
        labels_6m.append(debut.strftime('%b %Y'))

    # === TOP 5 MÉDICAMENTS DU MOIS ===
    top_medicaments = LigneVente.objects.filter(
        vente__statut='validee',
        vente__date_vente__date__gte=debut_mois
    ).values(
        'medicament__denomination'
    ).annotate(
        total_vendu=Sum('quantite'),
        ca=Sum('montant_total')
    ).order_by('-total_vendu')[:5]

    # === DERNIÈRES VENTES ===
    dernieres_ventes = Vente.objects.select_related(
        'client', 'vendeur'
    ).filter(statut='validee').order_by('-date_vente')[:8]

    # === ALERTES ACTIVES ===
    alertes_actives = AlerteStock.objects.filter(
        est_resolue=False
    ).select_related('medicament').order_by('-date_creation')[:5]

    # === SESSION CAISSE ACTIVE ===
    session_caisse = SessionCaisse.objects.filter(
        caissier=request.user, statut='ouverte'
    ).first()

    contexte = {
        # Ventes
        'ca_aujourd_hui': ca_aujourd_hui,
        'nb_ventes_aujourd_hui': nb_ventes_aujourd_hui,
        'ca_hier': ca_hier,
        'variation_ca': variation_ca,
        'ca_mois': ca_mois,
        'nb_ventes_mois': nb_ventes_mois,

        # Stock
        'nb_medicaments': nb_medicaments,
        'nb_ruptures': nb_ruptures,
        'nb_sous_seuil': nb_sous_seuil,
        'lots_expiration': lots_expiration,
        'lots_expires': lots_expires,
        'valeur_stock': valeur_stock,

        # Clients/Fournisseurs
        'nb_clients': nb_clients,
        'nouveaux_clients_mois': nouveaux_clients_mois,
        'nb_fournisseurs': nb_fournisseurs,
        'commandes_en_cours': commandes_en_cours,

        # Graphiques
        'ventes_7j_json': json.dumps(ventes_7j),
        'labels_7j_json': json.dumps(labels_7j),
        'ventes_6m_json': json.dumps(ventes_6m),
        'labels_6m_json': json.dumps(labels_6m),

        # Listes
        'top_medicaments': top_medicaments,
        'dernieres_ventes': dernieres_ventes,
        'alertes_actives': alertes_actives,
        'session_caisse': session_caisse,

        'today': today,
    }

    return render(request, 'tableau_bord/accueil.html', contexte)


@login_required
def donnees_graphique(request):
    """API AJAX pour les données des graphiques."""
    periode = request.GET.get('periode', '7j')
    today = timezone.now().date()
    donnees = []
    labels = []

    if periode == '7j':
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            total = Vente.objects.filter(
                statut='validee', date_vente__date=d
            ).aggregate(total=Sum('montant_total'))['total'] or 0
            donnees.append(float(total))
            labels.append(d.strftime('%d/%m'))
    elif periode == '30j':
        for i in range(29, -1, -1):
            d = today - timedelta(days=i)
            total = Vente.objects.filter(
                statut='validee', date_vente__date=d
            ).aggregate(total=Sum('montant_total'))['total'] or 0
            donnees.append(float(total))
            labels.append(d.strftime('%d/%m'))

    return JsonResponse({'donnees': donnees, 'labels': labels})



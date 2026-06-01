"""Vues de caisse - Pharmacie Pro"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.core.paginator import Paginator
from django.utils import timezone
from .models import SessionCaisse, TransactionCaisse
from applications.accounts.decorateurs import permission_requise
from decimal import Decimal, InvalidOperation


@login_required
@permission_requise("peut_voir_caisse")
def tableau_caisse(request):
    session_active = SessionCaisse.objects.filter(
        caissier=request.user, statut="ouverte"
    ).first()
    sessions_recentes = SessionCaisse.objects.filter(caissier=request.user).order_by(
        "-date_ouverture"
    )[:5]
    return render(
        request,
        "caisse/tableau.html",
        {
            "session_active": session_active,
            "sessions_recentes": sessions_recentes,
        },
    )


@login_required
@permission_requise("peut_voir_caisse")
def ouvrir_session(request):
    session_existante = SessionCaisse.objects.filter(
        caissier=request.user, statut="ouverte"
    ).first()
    if session_existante:
        messages.warning(request, "Vous avez deja une session de caisse ouverte.")
        return redirect("caisse:tableau")

    if request.method == "POST":
        fond = request.POST.get("fond_ouverture", 0)
        session = SessionCaisse.objects.create(
            caissier=request.user,
            fond_ouverture=fond,
            statut="ouverte",
        )
        messages.success(request, f"Session {session.numero} ouverte.")
        return redirect("caisse:tableau")
    return render(request, "caisse/ouvrir.html")


@login_required
@permission_requise("peut_voir_caisse")
def fermer_session(request, pk):
    session = get_object_or_404(SessionCaisse, pk=pk, caissier=request.user)
    if request.method == "POST":

        try:
            fond_fermeture = Decimal(request.POST.get("fond_fermeture", "0").strip())
        except (InvalidOperation, AttributeError):
            fond_fermeture = Decimal("0")

        session.fond_fermeture = fond_fermeture
        session.notes_fermeture = request.POST.get("notes", "").strip()

        session.calculer_ecart()

        session.statut = "fermee"
        session.date_fermeture = timezone.now()

        session.save()

        messages.success(
            request, f"Session {session.numero} fermee. Ecart: {session.ecart} HTG"
        )

        return redirect("caisse:sessions")

    return render(request, "caisse/fermer.html", {"session": session})


@login_required
@permission_requise("peut_voir_caisse")
def historique_sessions(request):
    sessions = SessionCaisse.objects.select_related("caissier").order_by(
        "-date_ouverture"
    )
    paginator = Paginator(sessions, 20)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "caisse/sessions.html", {"sessions": page})


@login_required
@permission_requise("peut_voir_caisse")
def detail_session(request, pk):
    session = get_object_or_404(SessionCaisse, pk=pk)
    transactions = session.transactions.order_by("-date_transaction")
    from applications.ventes.models import Vente

    ventes = Vente.objects.filter(session_caisse=session).order_by("-date_vente")
    return render(
        request,
        "caisse/detail_session.html",
        {
            "session": session,
            "transactions": transactions,
            "ventes": ventes,
        },
    )

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta

from .models import (
    Clinique,
    Specialite,
    Medecin,
    Patient,
    Personnel,
    RendezVous,
    Consultation,
)
from .forms import (
    CliniqueForm,
    SpecialiteForm,
    MedecinForm,
    PatientForm,
    PersonnelForm,
    RendezVousForm,
    ConsultationForm,
)
from .decorators import admin_requis, medecin_ou_admin, personnel_ou_plus


# ══════════════════════════════════════════════════════════════
#  PAGE D'ACCUEIL PUBLIQUE (aucune connexion requise)
# ══════════════════════════════════════════════════════════════
def accueil(request):
    """
    Vitrine publique d'marbialHosto — accessible sans compte.
    Si l'utilisateur est connecté, il peut quand même visiter.
    """
    ctx = {
        "total_patients": Patient.objects.filter(actif=True).count(),
        "total_medecins": Medecin.objects.filter(disponible=True).count(),
        "total_cliniques": Clinique.objects.filter(actif=True).count(),
        "cliniques": Clinique.objects.filter(actif=True)[:3],
        "medecins": Medecin.objects.filter(disponible=True).select_related(
            "utilisateur", "specialite"
        )[:4],
    }
    return render(request, "public/accueil.html", ctx)


# ══════════════════════════════════════════════════════════════
#  DASHBOARD
# ══════════════════════════════════════════════════════════════
@login_required
def dashboard(request):
    user = request.user
    ctx = {
        "total_patients": Patient.objects.filter(actif=True).count(),
        "total_medecins": Medecin.objects.count(),
        "total_cliniques": Clinique.objects.filter(actif=True).count(),
        "total_personnel": Personnel.objects.filter(actif=True).count(),
    }

    # Activités mensuelles (12 derniers mois)
    from django.db.models.functions import TruncMonth

    maintenant = timezone.now()
    debut = maintenant - timedelta(days=365)
    rdv_par_mois = (
        RendezVous.objects.filter(date_heure__gte=debut)
        .annotate(mois=TruncMonth("date_heure"))
        .values("mois")
        .annotate(total=Count("id"))
        .order_by("mois")
    )

    mois_labels = []
    mois_data = []
    MOIS_FR = [
        "Jan",
        "Fév",
        "Mar",
        "Avr",
        "Mai",
        "Juin",
        "Juil",
        "Août",
        "Sep",
        "Oct",
        "Nov",
        "Déc",
    ]
    for item in rdv_par_mois:
        mois_labels.append(MOIS_FR[item["mois"].month - 1])
        mois_data.append(item["total"])

    # Stats urgences pour donut
    urgences = RendezVous.objects.values("urgence").annotate(total=Count("id"))
    urg_data = {u["urgence"]: u["total"] for u in urgences}

    # Maladies simulées (via diagnostics avec mots-clés)
    ctx.update(
        {
            "mois_labels": mois_labels
            or ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août"],
            "mois_data": mois_data or [5, 8, 12, 7, 14, 10, 16, 9],
            "urg_normal": urg_data.get("normal", 40),
            "urg_urgent": urg_data.get("urgent", 25),
            "urg_urgence": urg_data.get("urgence", 20),
            "urg_reanimation": urg_data.get("reanimation", 15),
            "rdv_recents": RendezVous.objects.select_related(
                "patient__utilisateur", "medecin__utilisateur"
            ).order_by("-date_creation")[:5],
        }
    )

    # Vue spécifique selon le rôle
    if user.is_medecin_role:
        try:
            medecin = user.medecin
            ctx["mes_rdv_aujourd_hui"] = RendezVous.objects.filter(
                medecin=medecin,
                date_heure__date=timezone.now().date(),
                statut__in=["en_attente", "confirme"],
            ).count()
        except Exception:
            pass

    if user.is_patient_role:
        try:
            ctx["mes_rdv"] = RendezVous.objects.filter(patient=user.patient).order_by(
                "-date_heure"
            )[:5]
        except Exception:
            pass

    return render(request, "hospital/dashboard.html", ctx)


# ══════════════════════════════════════════════════════════════
#  PATIENTS
# ══════════════════════════════════════════════════════════════
@login_required
@personnel_ou_plus
def patient_liste(request):
    q = request.GET.get("q", "")
    patients = Patient.objects.select_related("utilisateur").filter(actif=True)
    if q:
        patients = patients.filter(
            Q(numero_dossier__icontains=q)
            | Q(utilisateur__first_name__icontains=q)
            | Q(utilisateur__last_name__icontains=q)
            | Q(telephone__icontains=q)
        )
    return render(
        request, "hospital/patients/liste.html", {"patients": patients, "q": q}
    )


@login_required
@personnel_ou_plus
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    rdv = patient.rendez_vous.select_related("medecin__utilisateur").order_by(
        "-date_heure"
    )[:10]
    return render(
        request, "hospital/patients/detail.html", {"patient": patient, "rdv": rdv}
    )


@login_required
@personnel_ou_plus
def patient_creer(request):
    if request.method == "POST":
        form = PatientForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Patient ajouté avec succès !")
            return redirect("hospital:patient_liste")
    else:
        form = PatientForm()
    return render(
        request,
        "hospital/patients/form.html",
        {"form": form, "titre": "Nouveau patient"},
    )


@login_required
@personnel_ou_plus
def patient_modifier(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == "POST":
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, "Patient modifié avec succès !")
            return redirect("hospital:patient_detail", pk=pk)
    else:
        form = PatientForm(instance=patient)
    return render(
        request,
        "hospital/patients/form.html",
        {"form": form, "titre": "Modifier patient", "patient": patient},
    )


@login_required
@admin_requis
def patient_supprimer(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == "POST":
        patient.actif = False
        patient.save()
        messages.success(request, "Patient archivé avec succès.")
        return redirect("hospital:patient_liste")
    return render(request, "hospital/patients/supprimer.html", {"patient": patient})


# ══════════════════════════════════════════════════════════════
#  MÉDECINS
# ══════════════════════════════════════════════════════════════
@login_required
@personnel_ou_plus
def medecin_liste(request):
    q = request.GET.get("q", "")
    medecins = Medecin.objects.select_related("utilisateur", "specialite", "clinique")
    if q:
        medecins = medecins.filter(
            Q(matricule__icontains=q)
            | Q(utilisateur__first_name__icontains=q)
            | Q(utilisateur__last_name__icontains=q)
            | Q(specialite__nom__icontains=q)
        )
    return render(
        request, "hospital/medecins/liste.html", {"medecins": medecins, "q": q}
    )


@login_required
@personnel_ou_plus
def medecin_detail(request, pk):
    medecin = get_object_or_404(Medecin, pk=pk)
    rdv = medecin.rendez_vous.select_related("patient__utilisateur").order_by(
        "-date_heure"
    )[:10]
    return render(
        request, "hospital/medecins/detail.html", {"medecin": medecin, "rdv": rdv}
    )


@login_required
@admin_requis
def medecin_creer(request):
    if request.method == "POST":
        form = MedecinForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Médecin ajouté avec succès !")
            return redirect("hospital:medecin_liste")
    else:
        form = MedecinForm()
    return render(
        request,
        "hospital/medecins/form.html",
        {"form": form, "titre": "Nouveau médecin"},
    )


@login_required
@admin_requis
def medecin_modifier(request, pk):
    medecin = get_object_or_404(Medecin, pk=pk)
    if request.method == "POST":
        form = MedecinForm(request.POST, instance=medecin)
        if form.is_valid():
            form.save()
            messages.success(request, "Médecin modifié avec succès !")
            return redirect("hospital:medecin_detail", pk=pk)
    else:
        form = MedecinForm(instance=medecin)
    return render(
        request,
        "hospital/medecins/form.html",
        {"form": form, "titre": "Modifier médecin", "medecin": medecin},
    )


# ══════════════════════════════════════════════════════════════
#  CLINIQUES
# ══════════════════════════════════════════════════════════════
@login_required
@personnel_ou_plus
def clinique_liste(request):
    cliniques = Clinique.objects.filter(actif=True)
    return render(request, "hospital/cliniques/liste.html", {"cliniques": cliniques})


@login_required
@admin_requis
def clinique_creer(request):
    if request.method == "POST":
        form = CliniqueForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Clinique créée avec succès !")
            return redirect("hospital:clinique_liste")
    else:
        form = CliniqueForm()
    return render(
        request,
        "hospital/cliniques/form.html",
        {"form": form, "titre": "Nouvelle clinique"},
    )


@login_required
@admin_requis
def clinique_modifier(request, pk):
    clinique = get_object_or_404(Clinique, pk=pk)
    if request.method == "POST":
        form = CliniqueForm(request.POST, instance=clinique)
        if form.is_valid():
            form.save()
            messages.success(request, "Clinique modifiée !")
            return redirect("hospital:clinique_liste")
    else:
        form = CliniqueForm(instance=clinique)
    return render(
        request,
        "hospital/cliniques/form.html",
        {"form": form, "titre": "Modifier clinique", "clinique": clinique},
    )


# ══════════════════════════════════════════════════════════════
#  RENDEZ-VOUS
# ══════════════════════════════════════════════════════════════


@login_required
def rdv_liste(request):
    user = request.user
    rdv = RendezVous.objects.select_related(
        "patient__utilisateur", "medecin__utilisateur", "clinique"
    )

    # Superuser et admin voient tout
    if not user.is_superuser and not user.is_admin_role:
        if user.is_patient_role:
            try:
                rdv = rdv.filter(patient=user.patient)
            except:
                rdv = rdv.none()
        elif user.is_medecin_role:
            try:
                rdv = rdv.filter(medecin=user.medecin)
            except:
                rdv = rdv.none()

    statut = request.GET.get("statut", "")
    if statut:
        rdv = rdv.filter(statut=statut)

    return render(
        request,
        "hospital/rendezvous/liste.html",
        {
            "rdv_list": rdv.order_by("-date_heure"),
            "statut_filtre": statut,
        },
    )


@login_required
def rdv_creer(request):
    if request.method == "POST":
        form = RendezVousForm(request.POST)
        if form.is_valid():
            rdv = form.save(commit=False)
            rdv.cree_par = request.user
            rdv.save()
            messages.success(request, "Rendez-vous créé avec succès !")
            return redirect("hospital:rdv_liste")
    else:
        form = RendezVousForm()
    return render(
        request,
        "hospital/rendezvous/form.html",
        {"form": form, "titre": "Nouveau rendez-vous"},
    )


@login_required
def rdv_detail(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    consultation = getattr(rdv, "consultation", None)
    form_consultation = None

    if (
        request.user.is_medecin_role
        or request.user.is_admin_role
        or request.user.is_superuser
    ):
        if not consultation and request.method == "POST":
            form_consultation = ConsultationForm(request.POST)
            if form_consultation.is_valid():
                c = form_consultation.save(commit=False)
                c.rendez_vous = rdv
                c.save()
                rdv.statut = "termine"
                rdv.save()
                messages.success(request, "Consultation enregistrée !")
                return redirect("hospital:rdv_detail", pk=pk)
        elif not consultation:
            form_consultation = ConsultationForm()

    return render(
        request,
        "hospital/rendezvous/detail.html",
        {
            "rdv": rdv,
            "consultation": consultation,
            "form_consultation": form_consultation,
        },
    )


@login_required
def rdv_modifier(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    if request.method == "POST":
        form = RendezVousForm(request.POST, instance=rdv)
        if form.is_valid():
            form.save()
            messages.success(request, "Rendez-vous modifié !")
            return redirect("hospital:rdv_liste")
    else:
        form = RendezVousForm(instance=rdv)
    return render(
        request,
        "hospital/rendezvous/form.html",
        {"form": form, "titre": "Modifier rendez-vous", "rdv": rdv},
    )


# ══════════════════════════════════════════════════════════════
#  PERSONNEL
# ══════════════════════════════════════════════════════════════
@login_required
@personnel_ou_plus
def personnel_liste(request):
    q = request.GET.get("q", "")
    qs = Personnel.objects.select_related("utilisateur", "clinique").filter(actif=True)
    if q:
        qs = qs.filter(
            Q(matricule__icontains=q)
            | Q(utilisateur__first_name__icontains=q)
            | Q(utilisateur__last_name__icontains=q)
            | Q(poste__icontains=q)
        )
    return render(
        request, "hospital/personnel/liste.html", {"personnel_list": qs, "q": q}
    )


@login_required
@admin_requis
def personnel_creer(request):
    if request.method == "POST":
        form = PersonnelForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Personnel ajouté avec succès !")
            return redirect("hospital:personnel_liste")
    else:
        form = PersonnelForm()
    return render(
        request,
        "hospital/personnel/form.html",
        {"form": form, "titre": "Ajouter du personnel"},
    )


@login_required
@admin_requis
def personnel_modifier(request, pk):
    p = get_object_or_404(Personnel, pk=pk)
    if request.method == "POST":
        form = PersonnelForm(request.POST, instance=p)
        if form.is_valid():
            form.save()
            messages.success(request, "Personnel modifié !")
            return redirect("hospital:personnel_liste")
    else:
        form = PersonnelForm(instance=p)
    return render(
        request,
        "hospital/personnel/form.html",
        {"form": form, "titre": "Modifier personnel", "obj": p},
    )


# ══════════════════════════════════════════════════════════════
#  PANEL ADMIN
# ══════════════════════════════════════════════════════════════
@login_required
@admin_requis
def admin_panel(request):
    from accounts.models import CustomUser

    ctx = {
        "total_users": CustomUser.objects.count(),
        "total_patients": Patient.objects.count(),
        "total_medecins": Medecin.objects.count(),
        "total_cliniques": Clinique.objects.count(),
        "total_personnel": Personnel.objects.count(),
        "total_specialites": Specialite.objects.count(),
        "users_recents": CustomUser.objects.order_by("-date_joined")[:10],
        "rdv_recents": RendezVous.objects.select_related(
            "patient__utilisateur", "medecin__utilisateur"
        ).order_by("-date_creation")[:10],
    }
    return render(request, "hospital/admin/panel.html", ctx)


# ══════════════════════════════════════════════════════════════
#  MÉDECINS — suppression manquante
# ══════════════════════════════════════════════════════════════
@login_required
@admin_requis
def medecin_supprimer(request, pk):
    medecin = get_object_or_404(Medecin, pk=pk)
    if request.method == "POST":
        medecin.disponible = False  # ou medecin.delete() selon ton choix
        medecin.save()
        messages.success(request, "Médecin archivé avec succès.")
        return redirect("hospital:medecin_liste")
    return render(request, "hospital/medecins/supprimer.html", {"medecin": medecin})


# ══════════════════════════════════════════════════════════════
#  CLINIQUES — détail + suppression manquants
# ══════════════════════════════════════════════════════════════
@login_required
@personnel_ou_plus
def clinique_detail(request, pk):
    clinique = get_object_or_404(Clinique, pk=pk, actif=True)
    medecins = clinique.medecin_set.select_related("utilisateur", "specialite")
    personnel = clinique.personnel_set.select_related("utilisateur").filter(actif=True)
    return render(
        request,
        "hospital/cliniques/detail.html",
        {
            "clinique": clinique,
            "medecins": medecins,
            "personnel": personnel,
        },
    )


@login_required
@admin_requis
def clinique_supprimer(request, pk):
    clinique = get_object_or_404(Clinique, pk=pk)
    if request.method == "POST":
        clinique.actif = False
        clinique.save()
        messages.success(request, "Clinique archivée avec succès.")
        return redirect("hospital:clinique_liste")
    return render(request, "hospital/cliniques/supprimer.html", {"clinique": clinique})


# ══════════════════════════════════════════════════════════════
#  RENDEZ-VOUS — suppression manquante
# ══════════════════════════════════════════════════════════════
@login_required
@admin_requis
def rdv_supprimer(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    if request.method == "POST":
        rdv.statut = "annule"
        rdv.save()
        messages.success(request, "Rendez-vous annulé.")
        return redirect("hospital:rdv_liste")
    return render(request, "hospital/rendezvous/supprimer.html", {"rdv": rdv})


# ══════════════════════════════════════════════════════════════
#  PERSONNEL — détail + suppression manquants
# ══════════════════════════════════════════════════════════════
@login_required
@personnel_ou_plus
def personnel_detail(request, pk):
    p = get_object_or_404(Personnel, pk=pk, actif=True)
    return render(request, "hospital/personnel/detail.html", {"personnel": p})


@login_required
@admin_requis
def personnel_supprimer(request, pk):
    p = get_object_or_404(Personnel, pk=pk)
    if request.method == "POST":
        p.actif = False
        p.save()
        messages.success(request, "Personnel archivé avec succès.")
        return redirect("hospital:personnel_liste")
    return render(request, "hospital/personnel/supprimer.html", {"personnel": p})


# ══════════════════════════════════════════════════════════════
#  SPÉCIALITÉS — CRUD complet manquant
# ══════════════════════════════════════════════════════════════
@login_required
@personnel_ou_plus
def specialite_liste(request):
    specialites = Specialite.objects.annotate(nb_medecins=Count("medecin"))
    return render(
        request, "hospital/specialites/liste.html", {"specialites": specialites}
    )


@login_required
@admin_requis
def specialite_creer(request):
    if request.method == "POST":
        form = SpecialiteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Spécialité créée avec succès !")
            return redirect("hospital:specialite_liste")
    else:
        form = SpecialiteForm()
    return render(
        request,
        "hospital/specialites/form.html",
        {"form": form, "titre": "Nouvelle spécialité"},
    )


@login_required
@admin_requis
def specialite_modifier(request, pk):
    specialite = get_object_or_404(Specialite, pk=pk)
    if request.method == "POST":
        form = SpecialiteForm(request.POST, instance=specialite)
        if form.is_valid():
            form.save()
            messages.success(request, "Spécialité modifiée !")
            return redirect("hospital:specialite_liste")
    else:
        form = SpecialiteForm(instance=specialite)
    return render(
        request,
        "hospital/specialites/form.html",
        {"form": form, "titre": "Modifier spécialité", "specialite": specialite},
    )


@login_required
@admin_requis
def specialite_supprimer(request, pk):
    specialite = get_object_or_404(Specialite, pk=pk)
    if request.method == "POST":
        specialite.delete()
        messages.success(request, "Spécialité supprimée.")
        return redirect("hospital:specialite_liste")
    return render(
        request, "hospital/specialites/supprimer.html", {"specialite": specialite}
    )

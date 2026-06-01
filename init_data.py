"""
Script de création des données initiales pour marbialHosto.
Lancez avec : python init_data.py  (depuis le dossier du projet)
"""

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "marbialHosto.settings")
django.setup()

from application.accounts.models import CustomUser
from application.hospital.models import (
    Clinique,
    Specialite,
    Medecin,
    Patient,
    Personnel,
)
from datetime import date

print("=" * 50)
print("  marbialHosto — Initialisation des données")
print("=" * 50)

# ── 1. Superuser admin ─────────────────────────────────
if not Utilisateur.objects.filter(username="admin").exists():
    admin = Utilisateur.objects.create_superuser(
        username="admin",
        email="admin@marbialHosto.ht",
        password="Admin@1234",
        first_name="Super",
        last_name="Admin",
        role="admin",
    )
    print("✓ Superadmin créé  → admin / Admin@1234")
else:
    print("  Superadmin existe déjà.")

# ── 2. Cliniques ───────────────────────────────────────
cliniques_data = [
    {
        "nom": "Clinique Centrale marbialHosto",
        "adresse": "Rue des Marguerites, Port-au-Prince",
        "telephone": "+509 2812-0001",
        "email": "centrale@marbialHosto.ht",
    },
    {
        "nom": "Clinique Nord",
        "adresse": "Avenue Martin Luther King, PAP",
        "telephone": "+509 2812-0002",
        "email": "nord@marbialHosto.ht",
    },
    {
        "nom": "Clinique Sud",
        "adresse": "Boulevard Toussaint, Les Cayes",
        "telephone": "+509 2812-0003",
        "email": "sud@marbialHosto.ht",
    },
]
cliniques = []
for c in cliniques_data:
    obj, created = Clinique.objects.get_or_create(nom=c["nom"], defaults=c)
    cliniques.append(obj)
    if created:
        print(f"✓ Clinique : {obj.nom}")

# ── 3. Spécialités ─────────────────────────────────────
specs_data = [
    "Cardiologie",
    "Pédiatrie",
    "Gynécologie",
    "Neurologie",
    "Dermatologie",
    "Médecine générale",
    "Chirurgie",
    "Ophtalmologie",
]
specialites = []
for s in specs_data:
    obj, created = Specialite.objects.get_or_create(nom=s)
    specialites.append(obj)
    if created:
        print(f"✓ Spécialité : {s}")

# ── 4. Utilisateurs médecins ───────────────────────────
medecins_data = [
    {
        "username": "dr_jean",
        "first_name": "Jean",
        "last_name": "Dupont",
        "email": "jean@marbialHosto.ht",
        "matricule": "MED-001",
        "spec": 0,
    },
    {
        "username": "dr_marie",
        "first_name": "Marie",
        "last_name": "Laurent",
        "email": "marie@marbialHosto.ht",
        "matricule": "MED-002",
        "spec": 1,
    },
    {
        "username": "dr_paul",
        "first_name": "Paul",
        "last_name": "François",
        "email": "paul@marbialHosto.ht",
        "matricule": "MED-003",
        "spec": 2,
    },
]
for d in medecins_data:
    if not Utilisateur.objects.filter(username=d["username"]).exists():
        user = Utilisateur.objects.create_user(
            username=d["username"],
            password="Medecin@1234",
            first_name=d["first_name"],
            last_name=d["last_name"],
            email=d["email"],
            role="medecin",
        )
        Medecin.objects.create(
            utilisateur=user,
            matricule=d["matricule"],
            specialite=specialites[d["spec"]],
            clinique=cliniques[0],
            telephone="+509 2812-0010",
            disponible=True,
            date_embauche=date(2022, 1, 15),
        )
        print(
            f"✓ Médecin : Dr. {d['first_name']} {d['last_name']}  → {d['username']} / Medecin@1234"
        )

# ── 5. Utilisateurs patients ───────────────────────────
patients_data = [
    {
        "username": "pat_alice",
        "first_name": "Alice",
        "last_name": "Morin",
        "email": "alice@test.ht",
        "dossier": "PAT-001",
        "naissance": date(1990, 5, 12),
        "sexe": "F",
    },
    {
        "username": "pat_robert",
        "first_name": "Robert",
        "last_name": "Célestin",
        "email": "robert@test.ht",
        "dossier": "PAT-002",
        "naissance": date(1975, 3, 22),
        "sexe": "M",
    },
    {
        "username": "pat_claire",
        "first_name": "Claire",
        "last_name": "Pierre",
        "email": "claire@test.ht",
        "dossier": "PAT-003",
        "naissance": date(2001, 11, 8),
        "sexe": "F",
    },
]
for p in patients_data:
    if not Utilisateur.objects.filter(username=p["username"]).exists():
        user = Utilisateur.objects.create_user(
            username=p["username"],
            password="Patient@1234",
            first_name=p["first_name"],
            last_name=p["last_name"],
            email=p["email"],
            role="patient",
        )
        Patient.objects.create(
            utilisateur=user,
            numero_dossier=p["dossier"],
            date_naissance=p["naissance"],
            sexe=p["sexe"],
            groupe_sanguin="O+",
            telephone="+509 3456-0001",
        )
        print(
            f"✓ Patient : {p['first_name']} {p['last_name']}  → {p['username']} / Patient@1234"
        )

# ── 6. Personnel ───────────────────────────────────────
if not Utilisateur.objects.filter(username="infirmiere_anne").exists():
    user = Utilisateur.objects.create_user(
        username="infirmiere_anne",
        password="Personnel@1234",
        first_name="Anne",
        last_name="Batiste",
        email="anne@marbialHosto.ht",
        role="personnel",
    )
    Personnel.objects.create(
        utilisateur=user,
        matricule="PER-001",
        poste="infirmier",
        clinique=cliniques[0],
        telephone="+509 2812-0020",
        date_embauche=date(2021, 6, 1),
    )
    print("✓ Personnel : Anne Batiste  → infirmiere_anne / Personnel@1234")

print()
print("=" * 50)
print("  Initialisation terminée avec succès !")
print()
print("  Comptes créés :")
print("  ┌─────────────────────────────────────────┐")
print("  │ admin            │ Admin@1234      │ Admin     │")
print("  │ dr_jean          │ Medecin@1234    │ Médecin   │")
print("  │ dr_marie         │ Medecin@1234    │ Médecin   │")
print("  │ pat_alice        │ Patient@1234    │ Patient   │")
print("  │ infirmiere_anne  │ Personnel@1234  │ Personnel │")
print("  └─────────────────────────────────────────┘")
print()
print("  Lancez le serveur : python manage.py runserver")
print("=" * 50)

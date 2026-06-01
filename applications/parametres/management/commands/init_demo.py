"""
Commande d'initialisation des données de démonstration - Pharmacie Pro
Usage: python manage.py init_demo
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from datetime import date, timedelta
import random


class Command(BaseCommand):
    help = "Initialise les données de démonstration de la pharmacie"

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset", action="store_true", help="Réinitialiser toutes les données"
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("═" * 60))
        self.stdout.write(
            self.style.WARNING(
                "  INITIALISATION PHARMACIE PRO - Données de démonstration"
            )
        )
        self.stdout.write(self.style.WARNING("═" * 60))

        self._creer_configuration()
        self._creer_roles()
        self._creer_utilisateurs()
        self._creer_formes_pharmaceutiques()
        self._creer_categories()
        self._creer_fournisseurs()
        self._creer_medicaments()
        self._creer_clients()
        self._creer_lots_stock()
        self._creer_ventes_demo()

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("═" * 60))
        self.stdout.write(
            self.style.SUCCESS("  ✅ Initialisation terminée avec succès !")
        )
        self.stdout.write(self.style.SUCCESS("═" * 60))
        self.stdout.write("")
        self.stdout.write("  Comptes de démonstration :")
        self.stdout.write(f'  {"Administrateur":<20} admin           / Admin1234!')
        self.stdout.write(f'  {"Pharmacien":<20} pharmacien1      / Pharma1234!')
        self.stdout.write(f'  {"Caissier":<20} caissier1        / Caisse1234!')
        self.stdout.write(f'  {"Gest. Stock":<20} gestionnaire1    / Stock1234!')
        self.stdout.write("")
        self.stdout.write("  Démarrer le serveur : python manage.py runserver")
        self.stdout.write("  Accéder à :          http://127.0.0.1:8000")
        self.stdout.write("")

    def _creer_configuration(self):
        from applications.parametres.models import ConfigurationPharmacie

        config, created = ConfigurationPharmacie.objects.get_or_create(pk=1)
        config.nom = "Pharmacie Centrale"
        config.slogan = "Votre santé, notre priorité"
        config.adresse = "15 Rue Pavée, Pétion-Ville"
        config.ville = "Pétion-Ville, Port-au-Prince"
        config.telephone = "+509 3700-0000"
        config.telephone_2 = "+509 4600-0000"
        config.email = "contact@pharmaciecentrale.ht"
        config.numero_licence = "LIC-PH-2024-001"
        config.numero_nif = "NIF-001-234-567"
        config.devise = "HTG"
        config.symbole_devise = "G"
        config.seuil_alerte_stock = 10
        config.jours_alerte_expiration = 90
        config.pied_recu = "Merci de votre confiance !\nConservez ce reçu pour tout échange ou remboursement.\nTél: +509 3700-0000"
        config.save()
        self.stdout.write(self.style.SUCCESS("  ✓ Configuration pharmacie créée"))

    def _creer_roles(self):
        from applications.accounts.models import Role

        roles_data = [
            {
                "nom": "Administrateur",
                "code": "administrateur",
                "description": "Accès complet à toutes les fonctionnalités",
                "peut_vendre": True,
                "peut_gerer_stock": True,
                "peut_gerer_achats": True,
                "peut_voir_rapports": True,
                "peut_gerer_employes": True,
                "peut_gerer_parametres": True,
                "peut_gerer_clients": True,
                "peut_gerer_fournisseurs": True,
                "peut_voir_caisse": True,
                "peut_annuler_ventes": True,
                "peut_appliquer_remises": True,
            },
            {
                "nom": "Pharmacien",
                "code": "pharmacien",
                "description": "Ventes, ordonnances, gestion des médicaments",
                "peut_vendre": True,
                "peut_gerer_stock": True,
                "peut_gerer_achats": False,
                "peut_voir_rapports": True,
                "peut_gerer_employes": False,
                "peut_gerer_parametres": False,
                "peut_gerer_clients": True,
                "peut_gerer_fournisseurs": False,
                "peut_voir_caisse": True,
                "peut_annuler_ventes": True,
                "peut_appliquer_remises": True,
            },
            {
                "nom": "Caissier",
                "code": "caissier",
                "description": "Ventes et encaissements uniquement",
                "peut_vendre": True,
                "peut_gerer_stock": False,
                "peut_gerer_achats": False,
                "peut_voir_rapports": False,
                "peut_gerer_employes": False,
                "peut_gerer_parametres": False,
                "peut_gerer_clients": True,
                "peut_gerer_fournisseurs": False,
                "peut_voir_caisse": True,
                "peut_annuler_ventes": False,
                "peut_appliquer_remises": False,
            },
            {
                "nom": "Gestionnaire de stock",
                "code": "gestionnaire_stock",
                "description": "Gestion des stocks, achats et inventaires",
                "peut_vendre": False,
                "peut_gerer_stock": True,
                "peut_gerer_achats": True,
                "peut_voir_rapports": True,
                "peut_gerer_employes": False,
                "peut_gerer_parametres": False,
                "peut_gerer_clients": False,
                "peut_gerer_fournisseurs": True,
                "peut_voir_caisse": False,
                "peut_annuler_ventes": False,
                "peut_appliquer_remises": False,
            },
        ]
        for rd in roles_data:
            Role.objects.get_or_create(code=rd["code"], defaults=rd)
        self.stdout.write(self.style.SUCCESS(f"  ✓ {len(roles_data)} rôles créés"))

    def _creer_utilisateurs(self):
        from applications.accounts.models import CustomUser, Role

        role_admin = Role.objects.get(code="administrateur")
        role_pharmacien = Role.objects.get(code="pharmacien")
        role_caissier = Role.objects.get(code="caissier")
        role_gest = Role.objects.get(code="gestionnaire_stock")

        users = [
            {
                "username": "admin",
                "password": "Admin1234!",
                "first_name": "Marie",
                "last_name": "PIERRE",
                "email": "admin@pharmacie.ht",
                "role": role_admin,
                "is_superuser": True,
                "is_staff": True,
                "poste": "Directrice",
            },
            {
                "username": "pharmacien1",
                "password": "Pharma1234!",
                "first_name": "Jean",
                "last_name": "DUVAL",
                "email": "jean.duval@pharmacie.ht",
                "role": role_pharmacien,
                "poste": "Pharmacien titulaire",
            },
            {
                "username": "caissier1",
                "password": "Caisse1234!",
                "first_name": "Sophie",
                "last_name": "SAINT-LOUIS",
                "email": "sophie@pharmacie.ht",
                "role": role_caissier,
                "poste": "Caissière",
            },
            {
                "username": "gestionnaire1",
                "password": "Stock1234!",
                "first_name": "Pierre",
                "last_name": "JOSEPH",
                "email": "pierre@pharmacie.ht",
                "role": role_gest,
                "poste": "Gestionnaire de stock",
            },
        ]
        count = 0
        for ud in users:
            pwd = ud.pop("password")
            if not Utilisateur.objects.filter(username=ud["username"]).exists():
                u = Utilisateur(**ud)
                u.set_password(pwd)
                u.date_embauche = date(2023, 1, 15)
                u.save()
                count += 1
        self.stdout.write(self.style.SUCCESS(f"  ✓ {count} utilisateurs créés"))

    def _creer_formes_pharmaceutiques(self):
        from applications.medicaments.models import FormePharmaceutique

        formes = [
            ("Comprimé", "CPR", "comprimé"),
            ("Gélule", "GEL", "gélule"),
            ("Sirop", "SYR", "ml"),
            ("Injection", "INJ", "ampoule"),
            ("Pommade", "POM", "tube"),
            ("Suppositoire", "SUP", "suppositoire"),
            ("Collyre", "COL", "flacon"),
            ("Sachet", "SAC", "sachet"),
            ("Patch", "PAT", "patch"),
            ("Suspension buvable", "SUS", "ml"),
        ]
        count = 0
        for nom, code, unite in formes:
            _, created = FormePharmaceutique.objects.get_or_create(
                code=code, defaults={"nom": nom, "unite_mesure": unite}
            )
            if created:
                count += 1
        self.stdout.write(
            self.style.SUCCESS(f"  ✓ {count} formes pharmaceutiques créées")
        )

    def _creer_categories(self):
        from applications.medicaments.models import CategoriesMedicament

        cats = [
            ("Antibiotiques", "ANTIB", "#ef4444", "bi-shield-plus"),
            ("Analgésiques", "ANALG", "#f59e0b", "bi-thermometer-half"),
            ("Antipaludéens", "ANTIP", "#8b5cf6", "bi-bug"),
            ("Vitamines & Compléments", "VITAM", "#22c55e", "bi-capsule"),
            ("Antihypertenseurs", "ANTIH", "#2563eb", "bi-heart-pulse"),
            ("Antidiabétiques", "ANTID", "#06b6d4", "bi-droplet"),
            ("Anti-inflammatoires", "ANTII", "#f97316", "bi-fire"),
            ("Gastro-entérologie", "GASTR", "#84cc16", "bi-emoji-neutral"),
            ("Dermatologie", "DERMA", "#ec4899", "bi-bandaid"),
            ("Pédiatrie", "PEDIA", "#14b8a6", "bi-person-hearts"),
            ("Ophtalmologie", "OPHTL", "#6366f1", "bi-eye"),
            ("Produits de soins", "SOINS", "#78716c", "bi-bag-heart"),
        ]
        count = 0
        for nom, code, couleur, icone in cats:
            _, created = CategoriesMedicament.objects.get_or_create(
                code=code, defaults={"nom": nom, "couleur": couleur, "icone": icone}
            )
            if created:
                count += 1
        self.stdout.write(self.style.SUCCESS(f"  ✓ {count} catégories créées"))

    def _creer_fournisseurs(self):
        from applications.fournisseurs.models import Fournisseur

        fournisseurs = [
            {
                "nom": "PharmaDist Haïti",
                "type_fournisseur": "grossiste",
                "contact_principal": "Marc Antoine",
                "email": "pharmadist@example.com",
                "telephone": "+509 2940-0000",
                "ville": "Port-au-Prince",
                "delai_livraison": 3,
                "remise_habituelle": 5,
            },
            {
                "nom": "MédicoImport S.A.",
                "type_fournisseur": "importateur",
                "contact_principal": "Carole Dumas",
                "email": "medico@example.com",
                "telephone": "+509 3800-0001",
                "ville": "Pétion-Ville",
                "delai_livraison": 7,
                "remise_habituelle": 3,
            },
            {
                "nom": "SantéGroupe S.A.",
                "type_fournisseur": "distributeur",
                "contact_principal": "Robert Fils",
                "email": "sante@example.com",
                "telephone": "+509 2222-3333",
                "ville": "Delmas",
                "delai_livraison": 5,
                "remise_habituelle": 2,
            },
            {
                "nom": "BioPharm International",
                "type_fournisseur": "fabricant",
                "contact_principal": "Lucie Moreau",
                "email": "biopharm@example.com",
                "telephone": "+509 4444-5555",
                "ville": "Port-au-Prince",
                "delai_livraison": 14,
                "remise_habituelle": 8,
            },
        ]
        count = 0
        for fd in fournisseurs:
            if not Fournisseur.objects.filter(nom=fd["nom"]).exists():
                Fournisseur.objects.create(**fd)
                count += 1
        self.stdout.write(self.style.SUCCESS(f"  ✓ {count} fournisseurs créés"))

    def _creer_medicaments(self):
        from applications.medicaments.models import (
            Medicament,
            CategoriesMedicament,
            FormePharmaceutique,
        )

        def cat(code):
            return CategoriesMedicament.objects.get(code=code)

        def forme(code):
            return FormePharmaceutique.objects.get(code=code)

        meds = [
            {
                "code": "AMO-500",
                "denomination": "Amoxicilline 500mg",
                "dci": "Amoxicilline",
                "categorie": cat("ANTIB"),
                "forme": forme("CPR"),
                "dosage": "500mg",
                "conditionnement": "Boîte de 21",
                "type_prescription": "ordonnance",
                "prix_achat": 450,
                "prix_vente": 650,
                "seuil_alerte": 15,
            },
            {
                "code": "AMO-250S",
                "denomination": "Amoxicilline 250mg/5ml Sirop",
                "dci": "Amoxicilline",
                "categorie": cat("ANTIB"),
                "forme": forme("SYR"),
                "dosage": "250mg/5ml",
                "conditionnement": "Flacon 150ml",
                "type_prescription": "ordonnance",
                "prix_achat": 350,
                "prix_vente": 520,
                "seuil_alerte": 10,
            },
            {
                "code": "PAR-500",
                "denomination": "Paracétamol 500mg",
                "dci": "Paracétamol",
                "categorie": cat("ANALG"),
                "forme": forme("CPR"),
                "dosage": "500mg",
                "conditionnement": "Boîte de 20",
                "type_prescription": "libre",
                "prix_achat": 80,
                "prix_vente": 150,
                "seuil_alerte": 30,
            },
            {
                "code": "PAR-SYR",
                "denomination": "Paracétamol Sirop Pédiatrique",
                "dci": "Paracétamol",
                "categorie": cat("PEDIA"),
                "forme": forme("SYR"),
                "dosage": "120mg/5ml",
                "conditionnement": "Flacon 100ml",
                "type_prescription": "libre",
                "prix_achat": 180,
                "prix_vente": 280,
                "seuil_alerte": 20,
            },
            {
                "code": "ART-LUM",
                "denomination": "Artéméther/Luméfantrine",
                "dci": "Artéméther + Luméfantrine",
                "categorie": cat("ANTIP"),
                "forme": forme("CPR"),
                "dosage": "20/120mg",
                "conditionnement": "Boîte de 24 cprs",
                "type_prescription": "ordonnance",
                "prix_achat": 680,
                "prix_vente": 950,
                "seuil_alerte": 20,
            },
            {
                "code": "CHL-150",
                "denomination": "Chloroquine 150mg",
                "dci": "Chloroquine",
                "categorie": cat("ANTIP"),
                "forme": forme("CPR"),
                "dosage": "150mg",
                "conditionnement": "Boîte de 30",
                "type_prescription": "ordonnance",
                "prix_achat": 120,
                "prix_vente": 200,
                "seuil_alerte": 15,
            },
            {
                "code": "IBU-400",
                "denomination": "Ibuprofène 400mg",
                "dci": "Ibuprofène",
                "categorie": cat("ANTII"),
                "forme": forme("CPR"),
                "dosage": "400mg",
                "conditionnement": "Boîte de 20",
                "type_prescription": "libre",
                "prix_achat": 120,
                "prix_vente": 200,
                "seuil_alerte": 20,
            },
            {
                "code": "AML-10",
                "denomination": "Amlodipine 10mg",
                "dci": "Amlodipine",
                "categorie": cat("ANTIH"),
                "forme": forme("CPR"),
                "dosage": "10mg",
                "conditionnement": "Boîte de 30",
                "type_prescription": "ordonnance",
                "prix_achat": 280,
                "prix_vente": 420,
                "seuil_alerte": 10,
            },
            {
                "code": "MET-500",
                "denomination": "Metformine 500mg",
                "dci": "Metformine",
                "categorie": cat("ANTID"),
                "forme": forme("CPR"),
                "dosage": "500mg",
                "conditionnement": "Boîte de 60",
                "type_prescription": "ordonnance",
                "prix_achat": 320,
                "prix_vente": 500,
                "seuil_alerte": 10,
            },
            {
                "code": "VIT-C",
                "denomination": "Vitamine C 500mg",
                "dci": "Acide ascorbique",
                "categorie": cat("VITAM"),
                "forme": forme("CPR"),
                "dosage": "500mg",
                "conditionnement": "Flacon de 30",
                "type_prescription": "libre",
                "prix_achat": 150,
                "prix_vente": 250,
                "seuil_alerte": 25,
            },
            {
                "code": "VIT-B",
                "denomination": "Vitamine B complexe",
                "dci": "Vit B1+B6+B12",
                "categorie": cat("VITAM"),
                "forme": forme("CPR"),
                "dosage": "Complexe",
                "conditionnement": "Boîte de 30",
                "type_prescription": "libre",
                "prix_achat": 180,
                "prix_vente": 300,
                "seuil_alerte": 20,
            },
            {
                "code": "OME-20",
                "denomination": "Oméprazole 20mg",
                "dci": "Oméprazole",
                "categorie": cat("GASTR"),
                "forme": forme("GEL"),
                "dosage": "20mg",
                "conditionnement": "Boîte de 28",
                "type_prescription": "ordonnance",
                "prix_achat": 220,
                "prix_vente": 380,
                "seuil_alerte": 15,
            },
            {
                "code": "HYD-CREME",
                "denomination": "Crème Hydrocortisone 1%",
                "dci": "Hydrocortisone",
                "categorie": cat("DERMA"),
                "forme": forme("POM"),
                "dosage": "1%",
                "conditionnement": "Tube 30g",
                "type_prescription": "libre",
                "prix_achat": 180,
                "prix_vente": 290,
                "seuil_alerte": 10,
            },
            {
                "code": "FER-SACH",
                "denomination": "Fer + Acide folique",
                "dci": "Sulfate ferreux + Ac. folique",
                "categorie": cat("VITAM"),
                "forme": forme("SAC"),
                "dosage": "200mg+400mcg",
                "conditionnement": "Boîte de 30 sachets",
                "type_prescription": "ordonnance",
                "prix_achat": 280,
                "prix_vente": 420,
                "seuil_alerte": 15,
            },
            {
                "code": "AZI-500",
                "denomination": "Azithromycine 500mg",
                "dci": "Azithromycine",
                "categorie": cat("ANTIB"),
                "forme": forme("CPR"),
                "dosage": "500mg",
                "conditionnement": "Boîte de 3",
                "type_prescription": "ordonnance",
                "prix_achat": 350,
                "prix_vente": 550,
                "seuil_alerte": 10,
            },
        ]
        count = 0
        for md in meds:
            if not Medicament.objects.filter(code=md["code"]).exists():
                md["unite_stock"] = "boîte"
                md["stock_minimum"] = md["seuil_alerte"] // 2
                Medicament.objects.create(**md)
                count += 1
        self.stdout.write(self.style.SUCCESS(f"  ✓ {count} médicaments créés"))

    def _creer_clients(self):
        from applications.clients.models import Client

        clients = [
            {
                "prenom": "Marie",
                "nom": "JEAN-BAPTISTE",
                "telephone": "+509 3700-1111",
                "sexe": "F",
                "type_client": "particulier",
                "ville": "Pétion-Ville",
            },
            {
                "prenom": "Paul",
                "nom": "ALEXANDRE",
                "telephone": "+509 3800-2222",
                "sexe": "M",
                "type_client": "particulier",
                "ville": "Delmas",
            },
            {
                "prenom": "Claire",
                "nom": "ESTIMÉ",
                "telephone": "+509 4600-3333",
                "sexe": "F",
                "type_client": "assurance",
                "numero_assurance": "ASS-001",
                "compagnie_assurance": "SOGEBANK Assurances",
                "taux_couverture": 80,
            },
            {
                "prenom": "Robert",
                "nom": "CENAT",
                "telephone": "+509 2940-4444",
                "sexe": "M",
                "type_client": "particulier",
                "ville": "Port-au-Prince",
            },
            {
                "prenom": "Nadine",
                "nom": "JEROME",
                "telephone": "+509 3700-5555",
                "sexe": "F",
                "type_client": "particulier",
                "medecin_traitant": "Dr. Pierre LOUIS",
            },
            {
                "prenom": "Michel",
                "nom": "VICTOR",
                "telephone": "+509 4700-6666",
                "sexe": "M",
                "type_client": "assurance",
                "numero_assurance": "ASS-002",
                "compagnie_assurance": "UNIBANK Assurances",
                "taux_couverture": 70,
            },
            {
                "prenom": "Lucie",
                "nom": "SIMON",
                "telephone": "+509 3600-7777",
                "sexe": "F",
                "type_client": "particulier",
                "ville": "Carrefour",
            },
            {
                "prenom": "André",
                "nom": "CELESTIN",
                "telephone": "+509 3500-8888",
                "sexe": "M",
                "type_client": "particulier",
                "ville": "Tabarre",
            },
        ]
        count = 0
        for cd in clients:
            if not Client.objects.filter(nom=cd["nom"], prenom=cd["prenom"]).exists():
                Client.objects.create(**cd)
                count += 1
        self.stdout.write(self.style.SUCCESS(f"  ✓ {count} clients créés"))

    def _creer_lots_stock(self):
        from applications.medicaments.models import Medicament
        from applications.stock.models import Lot, MouvementStock
        from applications.fournisseurs.models import Fournisseur

        fournisseur = Fournisseur.objects.first()

        today = timezone.now().date()
        count = 0
        for med in Medicament.objects.filter(actif=True):
            if not med.lots.exists():
                qte = random.randint(20, 100)
                exp_date = today + timedelta(days=random.randint(180, 730))
                lot = Lot.objects.create(
                    medicament=med,
                    numero_lot=f'LOT-{med.code}-{today.strftime("%Y%m")}',
                    date_expiration=exp_date,
                    quantite_initiale=qte,
                    quantite_disponible=qte,
                    prix_achat_unitaire=med.prix_achat,
                    fournisseur=fournisseur,
                    date_reception=today,
                )
                MouvementStock.objects.create(
                    lot=lot,
                    type_mouvement="entree_achat",
                    quantite=qte,
                    quantite_avant=0,
                    quantite_apres=qte,
                    prix_unitaire=med.prix_achat,
                    reference="INIT-DEMO",
                    motif="Initialisation stock démonstration",
                )
                count += 1
        self.stdout.write(self.style.SUCCESS(f"  ✓ {count} lots créés"))

    def _creer_ventes_demo(self):
        from applications.medicaments.models import Medicament
        from applications.ventes.models import Vente, LigneVente
        from applications.stock.models import Lot, MouvementStock
        from applications.clients.models import Client
        from applications.accounts.models import CustomUser

        try:
            vendeur = Utilisateur.objects.get(username="pharmacien1")
            clients = list(Client.objects.all())
            meds = list(Medicament.objects.filter(actif=True))

            today = timezone.now().date()
            count = 0
            for i in range(30):
                j_offset = random.randint(0, 29)
                date_vente = timezone.make_aware(
                    timezone.datetime.combine(
                        today - timedelta(days=j_offset),
                        timezone.datetime.min.time().replace(
                            hour=random.randint(8, 18), minute=random.randint(0, 59)
                        ),
                    )
                )
                client = random.choice(clients + [None])
                vente = Vente(
                    client=client,
                    vendeur=vendeur,
                    mode_paiement=random.choice(
                        ["especes", "especes", "especes", "carte", "mobile_money"]
                    ),
                    statut="en_cours",
                    date_vente=date_vente,
                )
                vente.numero = vente._generer_numero()
                vente.save()

                nb_meds = random.randint(1, 4)
                for _ in range(nb_meds):
                    med = random.choice(meds)
                    lot = med.get_lots_disponibles().first()
                    if not lot or lot.quantite_disponible < 1:
                        continue
                    qte = random.randint(1, 3)
                    qte = min(qte, lot.quantite_disponible)
                    LigneVente.objects.create(
                        vente=vente,
                        medicament=med,
                        lot=lot,
                        quantite=qte,
                        prix_unitaire_ht=med.prix_vente,
                        taux_tva=med.taux_tva,
                    )
                    lot.quantite_disponible -= qte
                    lot.save()
                    MouvementStock.objects.create(
                        lot=lot,
                        type_mouvement="sortie_vente",
                        quantite=qte,
                        quantite_avant=lot.quantite_disponible + qte,
                        quantite_apres=lot.quantite_disponible,
                        prix_unitaire=med.prix_vente,
                        reference=vente.numero,
                        vente=vente,
                    )

                if vente.lignes.exists():
                    vente.calculer_totaux()
                    vente.montant_paye = vente.montant_total
                    vente.statut = "validee"
                    vente.save()
                    count += 1
                else:
                    vente.delete()
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"  ⚠ Ventes demo: {e}"))
            return

        self.stdout.write(
            self.style.SUCCESS(f"  ✓ {count} ventes de démonstration créées")
        )

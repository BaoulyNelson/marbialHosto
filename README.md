# 🏥 marbialHosto — Centre Admin Hospitalier
### Système de gestion hospitalière — Django 4.2 + MySQL (XAMPP)

---

## 📋 Prérequis

| Outil | Version minimale |
|-------|-----------------|
| Python | 3.10+ |
| XAMPP (MySQL) | 3.3+ |
| pip | 23+ |

---

## 🚀 Installation étape par étape

### 1. Démarrer XAMPP
- Lancez **XAMPP Control Panel**
- Démarrez **Apache** et **MySQL**
- Ouvrez **phpMyAdmin** → `http://localhost/phpmyadmin`
- Créez une base de données nommée **`marbialHosto_db`** :
  ```sql
  CREATE DATABASE marbialHosto_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
  ```

---

### 2. Cloner / copier le projet
Placez le dossier `marbialHosto_project/` où vous voulez, puis :

```bash
cd marbialHosto_project
```

---

### 3. Créer un environnement virtuel
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

---

### 4. Installer les dépendances
```bash
pip install -r requirements.txt
```

---

### 5. Configurer la base de données
Dans `marbialHosto/settings.py`, vérifiez / ajustez :
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'marbialHosto_db',
        'USER': 'root',
        'PASSWORD': '',      # ← votre mot de passe XAMPP (vide par défaut)
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}
```

> **⚠️ Fuseau horaire :** Changez `TIME_ZONE` selon votre pays si nécessaire.  
> Pour Haïti : `'America/Port-au-Prince'` (déjà configuré)

---

### 6. Appliquer les migrations
```bash
python manage.py makemigrations accounts
python manage.py makemigrations hospital
python manage.py migrate
```

---

### 7. Créer les données initiales
```bash
python init_data.py
```

Cela crée automatiquement :
- Un superadmin
- 3 médecins de démonstration
- 3 patients de démonstration
- 1 membre du personnel
- 3 cliniques
- 8 spécialités médicales

---

### 8. Lancer le serveur
```bash
python manage.py runserver
```

Ouvrez `http://127.0.0.1:8000` dans votre navigateur.

---

## 🔐 Comptes de démonstration

| Identifiant | Mot de passe | Rôle |
|-------------|-------------|------|
| `admin` | `Admin@1234` | Administrateur (accès total) |
| `dr_jean` | `Medecin@1234` | Médecin |
| `dr_marie` | `Medecin@1234` | Médecin |
| `pat_alice` | `Patient@1234` | Patient |
| `infirmiere_anne` | `Personnel@1234` | Personnel soignant |

---

## 🗂️ Structure du projet

```
marbialHosto_project/
│
├── marbialHosto/                    ← Configuration Django
│   ├── __init__.py           ← PyMySQL installé ici
│   ├── settings.py           ← Paramètres (DB, langues, etc.)
│   ├── urls.py               ← URLs principales
│   └── wsgi.py
│
├── accounts/                 ← App utilisateurs & comptes
│   ├── models.py             ← Utilisateur (rôles)
│   ├── views.py              ← Connexion, inscription, profil
│   ├── forms.py              ← Formulaires auth
│   └── urls.py
│
├── hospital/                 ← App gestion hospitalière
│   ├── models.py             ← Clinique, Médecin, Patient, RDV, etc.
│   ├── views.py              ← Toutes les vues CRUD
│   ├── forms.py              ← Tous les formulaires
│   ├── decorators.py         ← Contrôle accès par rôle
│   └── urls.py
│
├── templates/                ← Templates HTML
│   ├── base.html             ← Layout commun (sidebar + topbar)
│   ├── accounts/             ← connexion, inscription, profil
│   └── hospital/             ← dashboard + toutes les pages
│       ├── dashboard.html
│       ├── patients/
│       ├── medecins/
│       ├── cliniques/
│       ├── rendezvous/
│       ├── personnel/
│       └── admin/
│
├── static/                   ← CSS, JS personnalisés
├── media/                    ← Fichiers uploadés (avatars)
├── requirements.txt
├── init_data.py              ← Script données initiales
└── manage.py
```

---

## 👤 Système de rôles

| Rôle | Accès |
|------|-------|
| **Administrateur** | Tout (CRUD complet, panel admin, gestion utilisateurs) |
| **Médecin** | Ses RDV, patients, enregistrement consultations |
| **Personnel soignant** | Patients, RDV, médecins (lecture + création) |
| **Patient** | Son propre profil, ses RDV |

---

## 🧩 Fonctionnalités principales

- ✅ comptes complète (connexion / inscription / déconnexion)
- ✅ Profils utilisateurs avec photo
- ✅ Gestion des patients (dossiers médicaux)
- ✅ Gestion des médecins et spécialités
- ✅ Gestion des cliniques
- ✅ Rendez-vous avec niveaux d'urgence
- ✅ Consultations médicales (diagnostic, traitement, ordonnance)
- ✅ Panel administrateur avec statistiques
- ✅ Graphiques dynamiques (Chart.js)
- ✅ Interface 100% responsive (mobile-first)
- ✅ Sidebar masqué sur mobile
- ✅ Recherche et filtres

---

## ⚙️ Commandes utiles

```bash
# Créer un superutilisateur manuellement
python manage.py createsuperuser

# Accéder à l'interface Django Admin
http://127.0.0.1:8000/admin/

# Réinitialiser les migrations (si besoin)
python manage.py migrate --run-syncdb

# Collecter les fichiers statiques (production)
python manage.py collectstatic
```

---

## 🔧 Dépannage fréquent

**❌ `django.db.utils.OperationalError: (2003, "Can't connect to MySQL")`**
→ Vérifiez que MySQL est bien démarré dans XAMPP.

**❌ `ModuleNotFoundError: No module named 'MySQLdb'`**
→ Vérifiez que `marbialHosto/__init__.py` contient bien `import pymysql; pymysql.install_as_MySQLdb()`

**❌ `django.db.utils.ProgrammingError: (1007, "Can't create database")`**
→ La base `marbialHosto_db` n'existe pas encore. Créez-la dans phpMyAdmin.

**❌ Erreur de migration avec `accounts`**
→ Lancez dans cet ordre exact :
```bash
python manage.py makemigrations accounts
python manage.py makemigrations hospital
python manage.py migrate
```

---

*Projet marbialHosto — Système de gestion hospitalière francophone*


# 💊 Pharmacie Pro — Système de Gestion de Pharmacie

> Logiciel professionnel complet pour la gestion intégrale d'une pharmacie moderne.
> Développé avec Django 4.2, MySQL, Bootstrap 5.

---

## 📋 Table des matières

1. [Présentation](#présentation)
2. [Fonctionnalités](#fonctionnalités)
3. [Technologies](#technologies)
4. [Prérequis](#prérequis)
5. [Installation rapide](#installation-rapide)
6. [Configuration MySQL](#configuration-mysql)
7. [Configuration du fichier .env](#configuration-du-fichier-env)
8. [Migrations et initialisation](#migrations-et-initialisation)
9. [Lancement](#lancement)
10. [Comptes de démonstration](#comptes-de-démonstration)
11. [Structure du projet](#structure-du-projet)
12. [Modules fonctionnels](#modules-fonctionnels)
13. [Rôles et permissions](#rôles-et-permissions)
14. [Déploiement en production](#déploiement-en-production)
15. [FAQ et dépannage](#faq-et-dépannage)

---

## 🏥 Présentation

**Pharmacie Pro** est un système ERP complet conçu spécifiquement pour les pharmacies modernes francophones. Il couvre l'intégralité des opérations quotidiennes : point de vente, gestion des stocks, traçabilité des lots, achats fournisseurs, facturation, rapports et administration multi-utilisateurs.

### Captures d'écran simulées

```
╔══════════════════════════════════════════════════════════╗
║  PHARMACIE CENTRALE          [admin ▼]  🔔 3 alertes    ║
╠══════════╦═══════════════════════════════════════════════╣
║          ║  Tableau de bord — Vendredi 13 Juin 2025     ║
║  ⚡ TDB   ║                                              ║
║  🛒 POS   ║  ┌──────────┐ ┌──────────┐ ┌──────────┐    ║
║  🧾 Ventes║  │ 42 500 G │ │  1 250 G │ │   143    │    ║
║  📦 Stock ║  │ CA Mois  │ │CA Auj.   │ │Médicam.  │    ║
║  💊 Méds  ║  └──────────┘ └──────────┘ └──────────┘    ║
║  👥 Client║                                              ║
║  🚚 Fourn.║  [Graphique ventes 7 jours ──────────────]  ║
║  💰 Caisse║                                              ║
║  📊 Rappt.║  Dernières ventes          Top médicaments  ║
║  👤 Employ║  VNT-20250613-0012  2 500G │1. Paracétamol  ║
║  ⚙️ Params║  VNT-20250613-0011    950G │2. Amoxicilline ║
╚══════════╩═══════════════════════════════════════════════╝
```

---

## ✅ Fonctionnalités

### 🛒 Point de Vente (POS)
- Interface caisse intuitive et rapide
- Recherche médicaments en temps réel (nom, DCI, code-barres)
- Gestion des catégories rapides
- Sélection client et ordonnance
- Calcul automatique des remises
- Multiples modes de paiement (espèces, carte, Mobile Money, assurance, crédit)
- Calcul automatique de la monnaie rendue
- Impression de reçu thermique (format 80mm)
- Décrément automatique du stock au lot FIFO

### 📦 Gestion du Stock
- Gestion par lots avec numéro de lot, date de fabrication et d'expiration
- Alertes automatiques : rupture, stock faible, expiration proche
- Mouvements de stock traçables (entrée achat, sortie vente, perte, retour...)
- Inventaires physiques avec comptage et ajustement
- Emplacement des produits en rayon
- Valorisation du stock en temps réel

### 💊 Médicaments
- Catalogue complet avec DCI, forme, dosage, conditionnement
- Classification par catégorie (antibiotiques, analgésiques, antipaludéens...)
- Gestion des médicaments génériques et originaux
- Types de prescription (libre, ordonnance, liste I/II, stupéfiant)
- Informations médicales : indications, contre-indications, posologie, effets secondaires
- Code-barres pour scan rapide
- Seuil d'alerte personnalisable par médicament

### 🧾 Ventes & Facturation
- Historique complet de toutes les ventes
- Détail ligne par ligne avec lot utilisé
- Annulation de vente avec réintégration stock
- Reçus de vente imprimables (format thermique 80mm)
- Retours et remboursements
- Filtres avancés par date, client, vendeur, mode de paiement

### 🛒 Achats & Approvisionnements
- Création de commandes d'achat fournisseur
- Réception partielle ou totale
- Création automatique des lots à la réception
- Suivi des commandes (brouillon → envoyée → réceptionnée)
- Historique des achats par fournisseur

### 👥 Clients & Patients
- Fiche patient complète (allergies, antécédents, médecin traitant)
- Gestion des assurances (compagnie, N°, taux de couverture)
- Historique des achats par client
- Gestion des ordonnances (numérisation, suivi, renouvellement)
- Points de fidélité

### 🚚 Fournisseurs
- Répertoire fournisseurs avec contacts, conditions commerciales
- Délais de livraison, remises habituelles
- Crédit fournisseur et solde
- Historique des commandes par fournisseur

### 💰 Caisse
- Ouverture et fermeture de session de caisse
- Fond de caisse déclaré à l'ouverture
- Calcul automatique de l'écart en fermeture
- Historique des sessions et transactions

### 📊 Rapports & Exports
- Rapport des ventes avec CA, top produits, par mode de paiement
- État du stock avec statuts et valorisation
- Rapport des achats par période
- Export Excel (`.xlsx`) : ventes, stock
- Filtres par période personnalisable

### 🔐 Sécurité & Administration
- comptes avec protection CSRF
- Rôles et permissions granulaires
- Journal d'audit de toutes les actions
- Blocage de compte après tentatives échouées
- Middleware de journalisation des activités

---

## 🛠️ Technologies

| Composant | Version |
|-----------|---------|
| Python | 3.10+ |
| Django | 4.2.16 |
| Base de données | MySQL 8.0+ |
| PyMySQL | 1.1.1 |
| Bootstrap | 5.3.3 |
| Chart.js | 4.4.3 |
| openpyxl | 3.1.5 (exports Excel) |
| python-decouple | 3.8 (variables d'env.) |
| Pillow | 10.4.0 (images) |

---

## 📌 Prérequis

Avant de commencer, assurez-vous d'avoir installé :

- **Python 3.10 ou supérieur**
  ```bash
  python --version   # doit afficher 3.10+
  ```

- **MySQL 8.0 ou supérieur** (ou MariaDB 10.5+)
  ```bash
  mysql --version
  ```

- **pip** (gestionnaire de paquets Python)
  ```bash
  pip --version
  ```

- **Git** (optionnel, pour cloner le projet)

---

## 🚀 Installation rapide

### Étape 1 — Télécharger et extraire le projet

```bash
# Si vous avez le fichier ZIP :
unzip pharmacie_pro.zip
cd pharmacie_pro

# Ou si vous clonez depuis Git :
git clone <url-du-depot>
cd pharmacie_pro
```

### Étape 2 — Créer et activer l'environnement virtuel

```bash
# Créer l'environnement virtuel
python -m venv venv

# Activer sur Linux / macOS :
source venv/bin/activate

# Activer sur Windows (CMD) :
venv\Scripts\activate.bat

# Activer sur Windows (PowerShell) :
venv\Scripts\Activate.ps1
```

> ✅ Vous devriez voir `(venv)` au début de votre ligne de commande.

### Étape 3 — Installer les dépendances

```bash
pip install -r requirements.txt
```

> ⏳ Cette étape peut prendre 1 à 3 minutes selon votre connexion Internet.

---

## 🗄️ Configuration MySQL

### Étape 1 — Connectez-vous à MySQL

```bash
mysql -u root -p
```

### Étape 2 — Créez la base de données

```sql
-- Créer la base de données avec le bon encodage
CREATE DATABASE pharmacie_pro_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- Vérifier la création
SHOW DATABASES;

-- Quitter
EXIT;
```

### Étape 3 — Tester la connexion (optionnel)

```bash
mysql -u root -p pharmacie_pro_db
# Si ça se connecte, tout est bon
EXIT;
```

---

## ⚙️ Configuration du fichier `.env`

### Étape 1 — Copier le fichier d'exemple

```bash
cp .env.example .env
```

### Étape 2 — Éditer le fichier `.env`

Ouvrez `.env` avec votre éditeur de texte favori :

```bash
# Linux / macOS
nano .env

# Windows
notepad .env
```

### Étape 3 — Remplir les valeurs

```env
# ─── SÉCURITÉ ───────────────────────────────────────────
SECRET_KEY=ma-cle-secrete-tres-longue-et-unique-a-changer
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# ─── BASE DE DONNÉES MySQL ───────────────────────────────
DB_NOM=pharmacie_pro_db
DB_UTILISATEUR=root
DB_MOT_DE_PASSE=votre_mot_de_passe_mysql_ici
DB_HOTE=localhost
DB_PORT=3306

# ─── INFORMATIONS PHARMACIE ──────────────────────────────
PHARMACIE_NOM=Pharmacie Centrale
PHARMACIE_ADRESSE=123 Rue Principale, Pétion-Ville
PHARMACIE_TELEPHONE=+509 3700-0000
PHARMACIE_EMAIL=contact@pharmacie.ht
PHARMACIE_LICENCE=LIC-2024-001

# ─── FUSEAU HORAIRE ──────────────────────────────────────
FUSEAU_HORAIRE=America/Port-au-Prince
# Autres options : America/New_York | Europe/Paris | UTC
```

> ⚠️ **Important :** Ne partagez jamais votre fichier `.env`. Il est dans `.gitignore`.

---

## 🔄 Migrations et initialisation

### Étape 1 — Appliquer les migrations

```bash
# Créer les fichiers de migration
python manage.py makemigrations

# Appliquer les migrations à la base de données
python manage.py migrate
```

Vous devriez voir quelque chose comme :
```
Applying accounts.0001_initial... OK
Applying medicaments.0001_initial... OK
Applying stock.0001_initial... OK
...
```

### Étape 2 — Créer les dossiers nécessaires

```bash
# Créer le dossier des logs s'il n'existe pas
mkdir -p logs

# Créer le dossier des médias
mkdir -p media
```

### Étape 3 — Charger les données de démonstration ⭐

```bash
python manage.py init_demo
```

Cette commande crée automatiquement :
- ✅ La configuration de la pharmacie
- ✅ 4 rôles (Administrateur, Pharmacien, Caissier, Gestionnaire stock)
- ✅ 4 utilisateurs de démonstration
- ✅ 10 formes pharmaceutiques
- ✅ 12 catégories de médicaments
- ✅ 4 fournisseurs
- ✅ 15 médicaments réalistes
- ✅ 8 clients/patients
- ✅ Lots de stock pour tous les médicaments
- ✅ 30 ventes de démonstration sur 30 jours

---

## ▶️ Lancement

```bash
python manage.py runserver
```

Ouvrez votre navigateur et accédez à :

```
http://127.0.0.1:8000
```

> Vous serez automatiquement redirigé vers la page de connexion.

---

## 👤 Comptes de démonstration

| Rôle | Identifiant | Mot de passe | Accès |
|------|-------------|--------------|-------|
| 🔴 Administrateur | `admin` | `Admin1234!` | Accès complet |
| 🔵 Pharmacien | `pharmacien1` | `Pharma1234!` | Ventes, stock, rapports |
| 🟡 Caissier | `caissier1` | `Caisse1234!` | Ventes et caisse |
| 🟢 Gest. Stock | `gestionnaire1` | `Stock1234!` | Stock et achats |

> 💡 Sur la page de connexion, cliquez simplement sur un compte pour le remplir automatiquement.

---

## 📁 Structure du projet

```
pharmacie_pro/
│
├── 📄 manage.py                    # Script Django principal
├── 📄 requirements.txt             # Dépendances Python
├── 📄 .env.example                 # Exemple configuration
├── 📄 .env                         # Votre configuration (à créer)
├── 📄 README.md                    # Ce fichier
│
├── 📂 pharmacie_pro/               # Configuration Django
│   ├── settings.py                 # Paramètres du projet
│   ├── urls.py                     # URLs racines
│   └── wsgi.py                     # Interface WSGI
│
├── 📂 applications/                # Toutes les applications Django
│   ├── 📂 comptes/        # Connexion, utilisateurs, rôles
│   ├── 📂 medicaments/             # Catalogue médicaments
│   ├── 📂 stock/                   # Lots, mouvements, alertes
│   ├── 📂 ventes/                  # POS, ventes, reçus
│   ├── 📂 achats/                  # Commandes fournisseurs
│   ├── 📂 clients/                 # Patients, ordonnances
│   ├── 📂 fournisseurs/            # Répertoire fournisseurs
│   ├── 📂 caisse/                  # Sessions de caisse
│   ├── 📂 rapports/                # Rapports et exports
│   ├── 📂 tableau_bord/            # Dashboard principal
│   ├── 📂 employes/                # Gestion du personnel
│   └── 📂 parametres/              # Configuration pharmacie
│       └── management/commands/
│           └── init_demo.py        # Commande d'initialisation
│
├── 📂 templates/                   # Templates HTML
│   ├── base.html                   # Template de base (sidebar, navbar)
│   ├── 📂 comptes/        # Connexion, profil, journal
│   ├── 📂 tableau_bord/            # Dashboard
│   ├── 📂 ventes/                  # POS, liste, détail, reçu
│   ├── 📂 medicaments/             # Catalogue, fiches
│   ├── 📂 stock/                   # Lots, mouvements, alertes
│   ├── 📂 achats/                  # Commandes
│   ├── 📂 clients/                 # Fiches clients
│   ├── 📂 fournisseurs/            # Fiches fournisseurs
│   ├── 📂 caisse/                  # Sessions
│   ├── 📂 rapports/                # Rapports
│   ├── 📂 employes/                # Personnel
│   ├── 📂 parametres/              # Configuration
│   └── 📂 erreurs/                 # Pages 400, 403, 404, 500
│
├── 📂 static/                      # Fichiers statiques
│   ├── 📂 css/
│   │   └── pharmacie.css           # Styles principaux
│   └── 📂 js/
│       └── pharmacie.js            # JavaScript (POS, graphiques...)
│
├── 📂 media/                       # Fichiers uploadés (images, logos)
└── 📂 logs/                        # Fichiers de logs
    ├── erreurs.log
    └── activite.log
```

---

## 🧩 Modules fonctionnels

### Module Ventes (Point de Vente)
- **URL :** `/ventes/pos/`
- Recherche en temps réel via AJAX
- Gestion du panier en JavaScript
- Validation via API JSON (`/ventes/creer/`)
- Reçu imprimable au format thermique 80mm

### Module Stock
- **URL :** `/stock/`
- Alertes automatiques via context_processor
- Alerte visible dans toute l'interface (badge rouge)
- Inventaires avec ajustement automatique

### Module Rapports
- **URL :** `/rapports/`
- Export Excel avec mise en forme professionnelle
- Filtres par période

### Module Administration
- **URL Django Admin :** `/admin/`
- Interface Django admin personnalisée en français

---

## 🔑 Rôles et permissions

| Permission | Admin | Pharmacien | Caissier | Gest. Stock |
|-----------|-------|------------|----------|-------------|
| Faire des ventes | ✅ | ✅ | ✅ | ❌ |
| Gérer le stock | ✅ | ✅ | ❌ | ✅ |
| Gérer les achats | ✅ | ❌ | ❌ | ✅ |
| Voir les rapports | ✅ | ✅ | ❌ | ✅ |
| Gérer les employés | ✅ | ❌ | ❌ | ❌ |
| Gérer les paramètres | ✅ | ❌ | ❌ | ❌ |
| Gérer les clients | ✅ | ✅ | ✅ | ❌ |
| Gérer les fournisseurs | ✅ | ❌ | ❌ | ✅ |
| Voir la caisse | ✅ | ✅ | ✅ | ❌ |
| Annuler des ventes | ✅ | ✅ | ❌ | ❌ |
| Appliquer des remises | ✅ | ✅ | ❌ | ❌ |

---

## 🌐 Déploiement en production

### 1. Variables d'environnement

```env
DEBUG=False
SECRET_KEY=une-cle-secrete-vraiment-longue-et-aleatoire-min-50-chars
ALLOWED_HOSTS=votre-domaine.com,www.votre-domaine.com
```

### 2. Collecte des fichiers statiques

```bash
python manage.py collectstatic --no-input
```

### 3. Sécurité supplémentaire (settings.py)

```python
# À ajouter en production
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
```

### 4. Serveur WSGI recommandé

```bash
# Installer Gunicorn
pip install gunicorn

# Lancer
gunicorn pharmacie_pro.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

### 5. Nginx (exemple de configuration)

```nginx
server {
    listen 80;
    server_name votre-domaine.com;

    location /static/ {
        alias /chemin/vers/pharmacie_pro/staticfiles/;
    }
    location /media/ {
        alias /chemin/vers/pharmacie_pro/media/;
    }
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## ❓ FAQ et dépannage

### ❌ Erreur `ModuleNotFoundError: No module named 'MySQLdb'`

```bash
# PyMySQL n'est pas correctement configuré. Vérifiez que dans pharmacie_pro/__init__.py :
import pymysql
pymysql.install_as_MySQLdb()

# Et réinstallez PyMySQL :
pip install PyMySQL==1.1.1
```

### ❌ Erreur `django.db.utils.OperationalError: (2003, "Can't connect to MySQL server")`

Vérifiez dans votre fichier `.env` :
- `DB_HOTE=localhost` (ou `127.0.0.1`)
- `DB_PORT=3306`
- `DB_MOT_DE_PASSE` est correct
- Le serveur MySQL est bien démarré :
  ```bash
  # Linux
  sudo systemctl status mysql
  sudo systemctl start mysql

  # macOS avec Homebrew
  brew services start mysql

  # Windows : vérifiez les Services Windows
  ```

### ❌ Erreur `Table 'pharmacie_pro_db.auth_user' doesn't exist`

Les migrations n'ont pas été appliquées :
```bash
python manage.py migrate
```

### ❌ Erreur `TemplateDoesNotExist`

Vérifiez que `DIRS` dans `settings.py` pointe bien vers le dossier `templates` :
```python
'DIRS': [BASE_DIR / 'templates'],
```

### ❌ Les fichiers statiques (CSS/JS) ne chargent pas

```bash
# En développement, vérifiez que DEBUG=True dans .env

# En production :
python manage.py collectstatic
```

### ❌ `Permission denied` sur les logs

```bash
mkdir -p logs
chmod 755 logs
```

### 🔄 Réinitialiser les données de démonstration

```bash
# Supprimer la base et la recréer
mysql -u root -p -e "DROP DATABASE pharmacie_pro_db; CREATE DATABASE pharmacie_pro_db CHARACTER SET utf8mb4;"

# Réappliquer les migrations et données
python manage.py migrate
python manage.py init_demo
```

---

## 📞 Support

Pour toute question ou problème, consultez :
- La documentation Django : https://docs.djangoproject.com/fr/4.2/
- La documentation Bootstrap 5 : https://getbootstrap.com/docs/5.3/

---

## 📄 Licence

Ce projet est développé à des fins professionnelles et éducatives.

---

*Pharmacie Pro — Développé avec ❤️ pour les pharmacies modernes francophones*

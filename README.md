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
├── accounts/                 ← App utilisateurs & authentification
│   ├── models.py             ← CustomUser (rôles)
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

- ✅ Authentification complète (connexion / inscription / déconnexion)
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

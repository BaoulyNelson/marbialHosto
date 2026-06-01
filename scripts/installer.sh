#!/bin/bash
# ============================================================
# Script d'installation automatique - Pharmacie Pro
# Usage: bash scripts/installer.sh
# ============================================================

set -e

echo ""
echo "════════════════════════════════════════════════"
echo "  PHARMACIE PRO - Installation automatique"
echo "════════════════════════════════════════════════"
echo ""

# 1. Vérifier Python
echo "▶ Vérification de Python..."
python --version || python3 --version

# 2. Créer l'environnement virtuel
echo "▶ Création de l'environnement virtuel..."
python -m venv venv || python3 -m venv venv

# 3. Activer
echo "▶ Activation de l'environnement..."
source venv/bin/activate

# 4. Installer les dépendances
echo "▶ Installation des dépendances..."
pip install --upgrade pip
pip install -r requirements.txt

# 5. Vérifier .env
if [ ! -f ".env" ]; then
    echo "▶ Création du fichier .env..."
    cp .env.example .env
    echo "⚠️  Modifiez le fichier .env avec vos paramètres MySQL !"
fi

# 6. Créer les dossiers
mkdir -p logs media staticfiles

# 7. Migrations
echo "▶ Création des migrations..."
python manage.py makemigrations
echo "▶ Application des migrations..."
python manage.py migrate

# 8. Données de démonstration
echo "▶ Chargement des données de démonstration..."
python manage.py init_demo

echo ""
echo "════════════════════════════════════════════════"
echo "  ✅ Installation terminée !"
echo "════════════════════════════════════════════════"
echo ""
echo "  Lancez le serveur avec :"
echo "  python manage.py runserver"
echo ""
echo "  Accédez à : http://127.0.0.1:8000"
echo ""

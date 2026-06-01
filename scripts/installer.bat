@echo off
echo.
echo ================================================
echo   PHARMACIE PRO - Installation automatique
echo ================================================
echo.

echo [1/6] Creation de l'environnement virtuel...
python -m venv venv

echo [2/6] Activation...
call venv\Scripts\activate.bat

echo [3/6] Installation des dependances...
pip install --upgrade pip
pip install -r requirements.txt

echo [4/6] Configuration .env...
if not exist ".env" (
    copy .env.example .env
    echo Modifiez .env avec vos parametres MySQL !
    pause
)

echo [5/6] Migrations base de donnees...
python manage.py makemigrations
python manage.py migrate

echo [6/6] Donnees de demonstration...
python manage.py init_demo

echo.
echo ================================================
echo   Installation terminee !
echo ================================================
echo.
echo   Lancez: python manage.py runserver
echo   Accedez: http://127.0.0.1:8000
echo.
pause

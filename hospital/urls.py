from django.urls import path
from . import views

app_name = 'hospital'

urlpatterns = [

    # Accueil public (sans connexion)
    path('', views.accueil, name='accueil'),

    # Dashboard (login requis)
    path('tableau-de-bord/', views.dashboard, name='dashboard'),
    # Patients
    path('patients/',                 views.patient_liste,     name='patient_liste'),
    path('patients/nouveau/',         views.patient_creer,     name='patient_creer'),
    path('patients/<int:pk>/',        views.patient_detail,    name='patient_detail'),
    path('patients/<int:pk>/modifier/',  views.patient_modifier, name='patient_modifier'),
    path('patients/<int:pk>/supprimer/', views.patient_supprimer,name='patient_supprimer'),

    # Médecins
    path('medecins/',                views.medecin_liste,    name='medecin_liste'),
    path('medecins/nouveau/',        views.medecin_creer,    name='medecin_creer'),
    path('medecins/<int:pk>/',       views.medecin_detail,   name='medecin_detail'),
    path('medecins/<int:pk>/modifier/', views.medecin_modifier, name='medecin_modifier'),
    path('medecins/<int:pk>/supprimer/', views.medecin_supprimer, name='medecin_supprimer'),

    # Cliniques
    path('cliniques/',               views.clinique_liste,   name='clinique_liste'),
    path('cliniques/nouvelle/',      views.clinique_creer,   name='clinique_creer'),
    path('cliniques/<int:pk>/modifier/', views.clinique_modifier, name='clinique_modifier'),
    path('cliniques/<int:pk>/',              views.clinique_detail,    name='clinique_detail'),
    path('cliniques/<int:pk>/supprimer/',    views.clinique_supprimer, name='clinique_supprimer'),

    # Rendez-vous
    path('rendez-vous/',             views.rdv_liste,    name='rdv_liste'),
    path('rendez-vous/nouveau/',     views.rdv_creer,    name='rdv_creer'),
    path('rendez-vous/<int:pk>/',    views.rdv_detail,   name='rdv_detail'),
    path('rendez-vous/<int:pk>/modifier/', views.rdv_modifier, name='rdv_modifier'),
    path('rendez-vous/<int:pk>/supprimer/',  views.rdv_supprimer,      name='rdv_supprimer'),

    # Personnel
    path('personnel/',views.personnel_liste,   name='personnel_liste'),
    path('personnel/nouveau/',       views.personnel_creer,   name='personnel_creer'),
    path('personnel/<int:pk>/modifier/', views.personnel_modifier, name='personnel_modifier'),
    path('personnel/<int:pk>/',              views.personnel_detail,   name='personnel_detail'),
    path('personnel/<int:pk>/supprimer/',    views.personnel_supprimer,name='personnel_supprimer'),

    # Admin
    path('admin-panel/',views.admin_panel, name='admin_panel'),
    

    # Spécialités — complet
    path('specialites/',                     views.specialite_liste,    name='specialite_liste'),
    path('specialites/nouvelle/',            views.specialite_creer,    name='specialite_creer'),
    path('specialites/<int:pk>/modifier/',   views.specialite_modifier, name='specialite_modifier'),
    path('specialites/<int:pk>/supprimer/',  views.specialite_supprimer,name='specialite_supprimer'),
]

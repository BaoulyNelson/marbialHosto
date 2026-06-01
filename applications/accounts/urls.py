from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('connexion/',          views.connexion_view,          name='connexion'),
    path('deconnexion/',        views.deconnexion_view,        name='deconnexion'),
    path('inscription/',        views.inscription_view,        name='inscription'),
    path('profil/',             views.profil_view,             name='profil'),
    
    
    path('changer-mot-de-passe/', views.changer_mot_de_passe, name='changer_mot_de_passe'),
    path('journal/', views.journal_activites, name='journal'),

    # Gestion des rôles
    path('roles/', views.liste_roles, name='liste_roles'),
    path('roles/creer/', views.creer_role, name='creer_role'),
    path('roles/<int:pk>/modifier/', views.modifier_role, name='modifier_role'),
    # Admin : gestion des utilisateurs
    path('utilisateurs/',              views.liste_utilisateurs_view, name='liste_utilisateurs'),
    path('utilisateurs/nouveau/',      views.creer_utilisateur_view,  name='creer_utilisateur'),
    path('utilisateurs/<int:pk>/toggle/', views.toggle_actif_view,    name='toggle_actif'),
]
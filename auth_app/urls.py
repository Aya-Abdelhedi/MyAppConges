from django.urls import path
from . import views

urlpatterns = [

    path('', views.connexion, name='connexion'),
    path('deconnexion', views.deconnexion, name='deconnexion'),
    path('espace_employe/', views.espace_employe, name='espace_employe'),
    path('espace_manager/', views.espace_manager, name='espace_manager'),
    path('dd', views.espace_rh, name='espace_rh'),
    path('espace_RHmanager/', views.espace_RHmanager, name='espace_RHmanager'),
    path('ajouter_utilisateur/', views.ajouter_utilisateur, name='ajouter_utilisateur'),
    path('liste_utilisateurs/', views.liste_utilisateurs, name='liste_utilisateurs'),
    path('modifier_utilisateur/<int:user_id>/', views.modifier_utilisateur, name='modifier_utilisateur'),
    path('supprimer_utilisateur/<int:id>/', views.supprimer_utilisateur, name='supprimer_utilisateur'),
    path('supprimer_utilisateur/<int:id>/<str:action>/', views.supprimer_utilisateur, name='supprimer_utilisateur_action'),
    path('desactiver_compte/<int:id>/', views.desactiver_compte, name='desactiver_compte'),
    path('ee', views.DemandeConges, name='demande_conge'),
    path('Liste_demandes/', views.MesDemandes, name='Liste_demandes'),
    path('demandes_service/', views.demandes_service, name='demandes_service'),
    path('historique_demande/', views.Demandes, name='historique_demande'),
    path('supp_modif_demande/<int:id>/', views.supp_modif_demande, name='supp_modif_demande'),
    path('supp_modif_demande/<int:id>/<str:action>/', views.supp_modif_demande, name='supp_modif_demande'),
    path('ouvrir_demande/<int:id>/', views.Ouvrir_Demande, name='ouvrir_demande'),
    path('ouvrir_demande/<int:id>/<str:action>/', views.Ouvrir_Demande, name='ouvrir_demande_action'),
    path('approuver_manager/<int:id>/', views.Approuver_manager, name='approuver_manager'),
    path('approuver_admin/<int:id>/', views.Approuver_admin, name='approuver_admin'),
    path('rejeter_demande/<int:id>/', views.Rejeter_demande, name='rejeter_demande'),
    path('Liste_types_conges/', views.liste_types_conges, name='Liste_types_conges'),
    path('ajouter_type_conge/', views.ajouter_type_conge, name='ajouter_type_conge'),
    path('supprimer_type_conge/<int:id>/', views.supprimer_type_conge, name='supprimer_type_conge'),
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/lues/', views.marquer_notifications_vues, name='notif_vues'),
    path('ouvrir_demande_managerRH/<int:id>/<str:action>/', views.Ouvrir_Demande_managerRH, name='ouvrir_demande_managerRH_action'),
    path('ouvrir_demande_managerRH/<int:id>/', views.Ouvrir_Demande_managerRH, name='ouvrir_demande_managerRH'),
    path("voir_planning/", views.voir_planning, name="voir_planning"), 
    path("events_demande/", views.events_demande, name="events_demande"), 
    path("events_toutesdemandes/", views.events_toutesdemandes, name="events_toutesdemandes"),
    path("voir_planningRH/", views.voir_planningRH, name="voir_planningRH"),
    path("voir_planning_manager/", views.voir_planning_manager, name="voir_planning_manager"),  
    path("events_demandesmanager/", views.events_demandesmanager, name="events_demandesmanager"),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profil/', views.profil, name='profil'),
    path('profil/<int:id>/', views.profil, name='profil'),
    path("chatbot/", views.chatbot_view, name="chatbot"),
    

    






]
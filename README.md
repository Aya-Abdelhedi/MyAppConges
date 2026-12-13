# MyAppConges – Application de gestion des congés

## Présentation du projet

**MyAppConges** est une application web de gestion des congés développée avec Django et MySQL.

Elle permet de centraliser et de simplifier la gestion des demandes de congés au sein d'une organisation. Les employés peuvent soumettre et suivre leurs demandes, tandis que les responsables et les ressources humaines assurent leur validation et leur suivi.

## Fonctionnalités principales

- Authentification et gestion des utilisateurs.
- Gestion des profils et des rôles.
- Soumission des demandes de congés.
- Modification et annulation des demandes selon leur statut.
- Consultation de l'historique des demandes.
- Validation et refus des demandes par les responsables.
- Gestion des types de congés.
- Gestion des soldes de congés.
- Calendrier des demandes.
- Notifications.
- Tableaux de bord selon le rôle de l'utilisateur.
- Gestion des demandes de télétravail.
- Chatbot d'assistance.

## Gestion des rôles

L'application propose quatre profils :

- **Employé :** soumission et suivi des demandes, consultation du calendrier et des notifications.
- **Manager :** suivi et validation des demandes des membres de son service.
- **RH :** gestion des utilisateurs, des types de congés et suivi global des demandes.
- **Manager RH :** accès aux fonctionnalités du manager et des ressources humaines.

## Technologies utilisées

| Domaine | Technologies |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript |
| Framework CSS | Bootstrap 5 |
| Base de données | MySQL |
| Visualisation | Chart.js |
| Calendrier | FullCalendar |
| Gestion de versions | Git, GitHub |


## Structure du projet


MyAppConges/
│
├── auth_app/
│   ├── migrations/
│   ├── static/
│   │   ├── css/
│   │   └── images/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
│
├── gestion_conges/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Objectifs du projet

- Digitaliser le processus de gestion des congés.
- Faciliter le suivi des demandes.
- Améliorer la communication entre employés, managers et ressources humaines.
- Centraliser les informations dans une application web.
- Simplifier le processus de validation.


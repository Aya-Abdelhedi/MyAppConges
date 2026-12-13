from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal



Role_choices=[
       ('employe','Employé'),
       ('manager','Manager'),
       ('RH','RH'),
       ('managerRH','Manager/RH'),
       
]

SERVICE_CHOICES = [
    ('Direction Générale', 'Direction Générale'),
    ('Ressources Humaines', 'Ressources Humaines'),
    ('Informatique', 'Informatique'),
    ('Comptabilité et Finance', 'Comptabilité et Finance'),
    ('Administration', 'Administration'),
    ('Commercial et Ventes', 'Commercial et Ventes'),
    ('Marketing et Communication', 'Marketing et Communication'),
    ('Juridique', 'Juridique'),
    ('Logistique et Achats', 'Logistique et Achats'),
    ('Production et Opérations', 'Production et Opérations'),
    ('Service Client', 'Service Client'),
    ('Autre', 'Autre'),
]



class Profile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE )
    poste = models.CharField(max_length=100)
    role=models.CharField(max_length=50,choices=Role_choices,default='employe')
    service = models.CharField(max_length=100, choices=SERVICE_CHOICES)
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="employe",limit_choices_to={'profile__role': 'manager'})
    solde_conges =models.DecimalField(max_digits=5, decimal_places=2)

    def __str__(self):
         return self.user.username
    
    
class TypeConge(models.Model):
    nom =models.CharField(max_length=100,unique=True)

    def __str__(self):
        return self.nom


STATUS_CHOICES = [
    ('En attente de validation','En attente de validation'),
    ('En attente de validation (dérogation)','En attente de validation (dérogation)'),
    ('En cours de validation','En cours de validation'),
    ('approuvee par le manager','Approuvée par le manager'),
    ('approuvee','Approuvée'),
    ('rejetee','Rejetée'),
    ('Demande annulée','Demande annulée'),
]
SESSION_CHOICES = [
    ('matin', 'Matin'),
    ('apres_midi', 'Après-midi'),
]



class DemandeConge(models.Model):
    employe = models.ForeignKey(User,on_delete=models.CASCADE)
    solde_actuel=models.DecimalField(max_digits=6 , decimal_places=2 )
    date_debut=models.DateField()
    session_debut = models.CharField(max_length=20, choices=SESSION_CHOICES, default='matin')
    
    date_fin= models.DateField()
    session_fin = models.CharField(max_length=20, choices=SESSION_CHOICES, default='apres_midi')

    nbre_jour = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    type_conges=models.ForeignKey(TypeConge,on_delete=models.PROTECT)
    piece_jointe=models.FileField(upload_to='fichier/',blank=True , null=True)
    manager=models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="demande_a_valider")
    statut=models.CharField(max_length=50, choices=STATUS_CHOICES, default="En attente de validation")
    date_creation = models.DateTimeField(auto_now_add=True)
    notif_vue_manager = models.BooleanField(default=False)
    notif_vue_rh = models.BooleanField(default=False)
    notif_vue_employe = models.BooleanField(default=False)
    commentaire=models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.employe.username}-{self.type_conges}-{self.date_debut}-{self.date_fin}"
    
    def save(self, *args, **kwargs):
        self.nbre_jour = Decimal(str(self._calculer_jours()))
        super().save(*args, **kwargs)

    def _calculer_jours(self):
        if self.date_debut == self.date_fin:
            if self.session_debut == 'matin' and self.session_fin == 'apres_midi':
                return 1
            if self.session_debut == 'matin' and self.session_fin == 'matin':
                return 0.5
            if self.session_debut == 'apres_midi' and self.session_fin == 'apres_midi':
                return 0.5
            if self.session_debut == 'apres_midi' and self.session_fin == 'matin':
                return 0
            return 0

        jours = (self.date_fin - self.date_debut).days + 1
        total = float(jours)
        if self.session_debut == 'apres_midi':
            total -= 0.5
        if self.session_fin == 'matin':
            total -= 0.5
        return max(total, 0)
from django.core.management.base import BaseCommand
from datetime import date
from auth_app.models import Profile
from decimal import Decimal


class Command(BaseCommand):

    help = "Ajoute 1.75 jours de congé chaque 1er du mois"

    def handle(self, *args, **kwargs):

        self.stdout.write("Commande lancée...")

        if date.today().day != 1:
            self.stdout.write("Pas le 1er du mois")
            return

        profils = Profile.objects.all()

        for p in profils:
            p.solde_conges += Decimal('1.75')
            p.save()

        self.stdout.write("Crédit mensuel exécuté")
from django.shortcuts import render, redirect
from django.middleware.csrf import get_token
from django.contrib.auth import authenticate, login,logout
from django.contrib import messages
from.models import Profile , DemandeConge,TypeConge
from.forms import AjouterUtilisateur ,DemandeCongeForm,TypeCongeForm
from django.contrib.auth.models import User
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.template.loader import render_to_string
from datetime import timedelta
from django.utils import timezone
from datetime import date
from decimal import Decimal
import json
from django.views.decorators.csrf import csrf_exempt


def connexion(request):
    get_token(request)
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
           
            user_email = User.objects.get(email=email)
        except User.DoesNotExist:
            user_email = None

        if user_email:
            
            user = authenticate(request, username=user_email.username, password=password)

            if user is not None:
                login(request, user)
                try:
                    profile = Profile.objects.get(user=user)
                    if profile.role == 'employe':
                        return redirect('espace_employe')
                    elif profile.role == 'manager':
                        return redirect('espace_manager')
                    elif profile.role == 'RH':
                        return redirect('espace_rh')
                    elif profile.role == 'managerRH':
                        return redirect('espace_rh')
                    else:
                        return redirect('connexion')
                except Profile.DoesNotExist:
                    messages.error(request, 'Profil non trouvé.')
                    return render(request, 'connexion.html')
            else:
                messages.error(request, "Mot de passe incorrect.")
        else:
            messages.error(request, "Utilisateur non trouvé.")

        return render(request, 'connexion.html')

    return render(request, 'connexion.html')

def deconnexion(request):
     logout(request)
     messages.info(request,"Vous êtes deconnecté",extra_tags="logout")
     return redirect("connexion")

def espace_employe(request):
    request.session["espace"] = "employe"
    profile=request.user.profile
    solde_actuel = float(profile.solde_conges)
    
    solde_utilise = DemandeConge.objects.filter(employe=request.user, statut="Approuvée",type_conges__nom="Annuel").aggregate(total_utilise=Sum('nbre_jour'))['total_utilise'] or 0
    solde_utilise = float(solde_utilise)
    
    

    today = date.today()
    mois_actuel = today.month

    mois_restants = 12 - mois_actuel + 1   

    solde_a_venir = mois_restants * float(Decimal("1.75"))

    Droits_de_congés= solde_actuel + solde_a_venir   
    data_chart = json.dumps([
        solde_actuel,
        solde_utilise,
        solde_a_venir,
        Droits_de_congés
    ])
    return render(request,'espace_employe.html',{
        
        'solde_actuel':solde_actuel,
        'solde_a_venir':solde_a_venir,
        'Droits_de_congés':Droits_de_congés,
        'solde_utilise':solde_utilise,
        'data_chart': data_chart,
        "profile":profile
    })
    

def espace_manager(request):
    request.session["espace"] = "manager"
    
    total_demandes = DemandeConge.objects.filter(manager=request.user).count()
    en_attente = DemandeConge.objects.filter(
        manager=request.user,
        statut__in=['En attente de validation', 'En attente de validation (dérogation)']
    ).count()
    approuve_manager = DemandeConge.objects.filter(
        manager=request.user,
        statut='approuvee par le manager'
    ).count()
    approuve = DemandeConge.objects.filter(
        manager=request.user,
        statut='approuvee'
    ).count()
    rejete = DemandeConge.objects.filter(
        manager=request.user,
        statut='rejetee'
    ).count()

    demandes = DemandeConge.objects.filter(manager=request.user).order_by('-id')[:5]

    statut_labels = [
        "En attente de validation",
        "Approuvée par le manager",
        "Approuvée",
        "Rejetée"
    ]
    statut_data = [
        en_attente,
        approuve_manager,
        approuve,
        rejete
    ]

    type_labels = list(
        TypeConge.objects.values_list('nom', flat=True)
    )

    type_data = [
        DemandeConge.objects.filter(manager=request.user, type_conges__nom=t).count()
        for t in type_labels
    ]

    statuts = [
        'En attente de validation',
        'approuvee par le manager',
        'approuvee',
        'rejetee',
        'En cours de validation',
        'Demande annulée'
    ]

    type_par_statut = {}
    for s in statuts:
        type_par_statut[s] = [
            DemandeConge.objects.filter(
                manager=request.user,
                type_conges__nom=t,
                statut=s
            ).count()
            for t in type_labels
        ]

    context = {
        'total_demandes': total_demandes,
        'en_attente': en_attente,
        'approuve_manager': approuve_manager,
        'approuve': approuve,
        'rejete': rejete,
        'demandes': demandes,
        'statut_json': json.dumps([statut_labels, statut_data]),
        'type_json': json.dumps([type_labels, type_data]),
        'type_par_statut_json': json.dumps(type_par_statut),
    }

    return render(request, 'espace_manager.html', context)



def espace_rh(request):
    request.session["espace"] = "rh"
    
    total_demandes = DemandeConge.objects.count()
    en_attente = DemandeConge.objects.filter(statut__in =['En attente de validation','En attente de validation (dérogation)']).count()
    approuve_manager = DemandeConge.objects.filter(statut='approuvee par le manager').count()
    approuve = DemandeConge.objects.filter(statut='approuvee').count()
    rejete = DemandeConge.objects.filter(statut='rejetee').count()
    
    
    demandes = DemandeConge.objects.all().order_by('-id')[:5]

    
    statut_labels = [
        "En attente de validation",
        "Approuée par le manager",
        "Approuvée",
        "Rejetée"
    ]

    statut_data = [
        en_attente,
        approuve_manager,
        approuve,
        rejete
    ]

   
    service_labels = list(
    DemandeConge.objects.values_list('employe__profile__service', flat=True).distinct()
)

    service_data = [
    DemandeConge.objects.filter(employe__profile__service=s).count()
    for s in service_labels
   ]

   
    type_labels = list(
    TypeConge.objects.values_list('nom', flat=True)
)

    type_data = [
    DemandeConge.objects.filter(type_conges__nom=t).count()
    for t in type_labels
    ]

    statuts = [
        'En attente de validation',
        'approuvee par le manager',
        'approuvee',
        'rejetee',
        'En cours de validation',
        'Demande annulée'
    ]

    service_par_statut = {}
    for s in statuts:
        service_par_statut[s] = [
            DemandeConge.objects.filter(employe__profile__service=sv, statut=s).count()
            for sv in service_labels
        ]

    type_par_statut = {}
    for s in statuts:
        type_par_statut[s] = [
            DemandeConge.objects.filter(type_conges__nom=t, statut=s).count()
            for t in type_labels
        ]


    context = {
        
        'total_demandes': total_demandes,
        'en_attente': en_attente,
        'approuve_manager': approuve_manager,
        'approuve': approuve,
        'rejete': rejete,
        'demandes': demandes,
        'service_labels': service_labels,
        'service_data': service_data,

        'statut_json': json.dumps([statut_labels, statut_data]),
        'service_json': json.dumps([service_labels, service_data]),
        'type_json': json.dumps([type_labels, type_data]),
        'service_par_statut_json': json.dumps(service_par_statut),
        'type_par_statut_json': json.dumps(type_par_statut),
    }

    return render(request, 'espace_rh.html',context)

def espace_RHmanager(request):
    request.session["espace"] = "rh"

    return render(request, 'espace_RHmanager.html')

def profil(request):
    if request.user.is_authenticated:
        profil = request.user.profile
        return render(request, 'profil.html',{'profil':profil})
    else:
        return redirect('connexion')
## ajouter utilisateur 

def ajouter_utilisateur(request):

    if request.method == "POST":
        form = AjouterUtilisateur(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['email'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password1'],
            )

            Profile.objects.create(
                user=user,
                poste=form.cleaned_data['poste'],
                role=form.cleaned_data['role'],
                service=form.cleaned_data['service'],
                manager=form.cleaned_data['manager'],
                solde_conges=form.cleaned_data["solde_actuel"]
            )

            messages.success(request, "Utilisateur ajouté avec succès")
            return redirect('liste_utilisateurs')

    else:
        form = AjouterUtilisateur()

    return render(request, 'ajouter_utilisateur.html', {'form': form})
          
           ## liste utilisateurs
def liste_utilisateurs(request):
         query=request.GET.get("Rechercher")
         if query:
      
              profils=Profile.objects.filter(
                Q(user__username__icontains=query)|
                Q(user__first_name__icontains=query)|
                Q(user__last_name__icontains=query)|
                Q(role__icontains=query)|
                Q(service__icontains=query)
               )
              if not profils.exists():
                messages.info (request,"Aucun utilisateur trouvé ")
         else:
             profils = Profile.objects.all().order_by('-id')
             user_numerotees = list(enumerate(profils, start=1))

         return render(request,'liste_utilisateurs.html',{'profils':user_numerotees})



## modidier utilisateur
def modifier_utilisateur (request,user_id):
    user=User.objects.get (id=user_id)
    profile = Profile.objects.get(user=user)
    if request.method == "POST":
       form = AjouterUtilisateur(request.POST, user_instance=user)
       if form.is_valid():
            
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']

            password = form.cleaned_data.get('password1')
            if password:
                user.set_password(password)

            user.save()

            profile.poste = form.cleaned_data['poste']
            profile.role = form.cleaned_data['role']
            profile.service = form.cleaned_data['service']
            profile.manager = form.cleaned_data['manager']
            profile.solde_conges = form.cleaned_data['solde_actuel']
            profile.save()
            messages.success(request, "L'utilisateur a été modifié avec succès.")
            return redirect('liste_utilisateurs')
    else:
        form = AjouterUtilisateur(
            user_instance=user,
            initial={
               
                'first_name': user.first_name,
                'last_name': user.last_name,
                'email': user.email,
                'poste': profile.poste,
                'role': profile.role,
                'service': profile.service,
                'manager': profile.manager,
                'solde_actuel':profile.solde_conges
            }
        )

    return render(request, 'modifier_utilisateur.html', {'form': form})


## supprimer utilisateur
def supprimer_utilisateur (request, id,action=None):
    
          profil = Profile.objects.get(id=id)
          user = profil.user
          if request.method =="POST":
             profil.delete()
             user.delete() 
             messages.success(request, "utilisateur supprimé avec succès.")
             return redirect ('liste_utilisateurs')
          return render (request, 'supprimer_utilisateur.html',{"profil":profil,"user":user,'action': action})
## desactiver compte
def desactiver_compte(request,id):
        user = User.objects.get(id=id)
        if request.method == "POST":
          user.is_active = not user.is_active
          user.save()

          if user.is_active:
            messages.success(request, "Compte activé avec succès")
          else:
            messages.error(request, "Compte désactivé avec succès")
            return redirect ('liste_utilisateurs')
        return redirect('liste_utilisateurs')

## demande de congés

TAUX =  Decimal("1.75")
MAX_RETARD = 3
@login_required
def DemandeConges(request):

      if request.method == "POST":
         form=DemandeCongeForm(request.POST , request.FILES)
         form.instance.employe = request.user
         
         if form.is_valid():
           demande = form.save(commit= False)

           profile=Profile.objects.get(user=request.user) 
           demande.manager = profile.manager 
           if demande.type_conges.nom == "Annuel":
            solde_actuel = request.user.profile.solde_conges

            date_creation = timezone.localdate()
            date_debut = demande.date_debut

            mois_restants = 12 - demande.date_debut.month + 1
          
            mois_ecart = (
              (date_debut.year - date_creation.year) * 12
             + (date_debut.month - date_creation.month)
               )

            total = solde_actuel + ((mois_restants + mois_ecart )* TAUX)
           
            if total >= demande.nbre_jour:

                demande.solde_actuel = solde_actuel
                demande.statut = "En attente de validation"
           
                demande.save()
           

                messages.success(request, "Votre demande de congé a été envoyée avec succès.")
                return redirect('historique_demande')
            else:
                retard = demande.nbre_jour - total

                if retard <= MAX_RETARD:

                    demande.solde_actuel = solde_actuel
                    demande.statut = "En attente de validation (dérogation)"
                    demande.save()

                    messages.success(
                        request,
                        f"Demande envoyée en dérogation (retard = {retard:.2f} jours)"
                    )
                    return redirect('historique_demande')

                else:
                    messages.error(
                        request,
                        "Solde insuffisant même avec dérogation"
                    )
         
           else:
            
            demande.solde_actuel = request.user.profile.solde_conges
            demande.statut = "En attente de validation"
            demande.save()
            messages.success(request, "Votre demande de congé a été envoyée avec succès.")
            return redirect('historique_demande')

      else:
             form=DemandeCongeForm(initial={
                 'solde_actuel':request.user.profile.solde_conges})
      return render(request,'demande_conge.html',{'form': form,})
      
          

@login_required
def MesDemandes(request):
    
    role = request.user.profile.role
    if role == 'manager' :
        demandes = DemandeConge.objects.filter(manager=request.user).order_by('-id')
    elif role == 'RH' or role == 'managerRH':
        d=request.GET.get('Rechercher')
        if d :
          
          demandes=DemandeConge.objects.filter( 
         (Q(employe__profile__service__icontains=d)|
          Q(employe__profile__poste__icontains=d))
          )
         
        else:
         demandes = DemandeConge.objects.all().order_by('-id')
   

    else:
        demandes = DemandeConge.objects.none() 
    demandes_numerotees = list(enumerate(demandes, start=1))
    return render(request, 'Liste_demandes.html', {'demandes': demandes_numerotees,'role': role })

def demandes_service(request):
    role = request.user.profile.role
    if role == 'managerRH':
     demandes = DemandeConge.objects.filter(Q(manager=request.user) | Q(employe=request.user)).order_by('-id')
    demandes_numerotees = list(enumerate(demandes, start=1))

    return render(request, 'demandes_service.html', {'demandes': demandes_numerotees, "role": role})
  
  
@login_required(login_url='connexion')
def Demandes(request):
 demandes = DemandeConge.objects.filter(employe=request.user).order_by('-id')
 demandes_numerotees = list(enumerate(demandes, start=1))
 return render(request, 'historique_demande.html', {'demandes':demandes_numerotees })


def supp_modif_demande(request, id, action=None):
    demande = DemandeConge.objects.get(id=id)

    if request.method == 'POST' and action == 'modifier':
        form = DemandeCongeForm(request.POST, request.FILES, instance=demande)
        form.instance.employe = request.user

        if form.is_valid():
            demande = form.save(commit=False)
            demande.nbre_jour = (demande.date_fin - demande.date_debut).days + 1

            if demande.type_conges.nom == "Annuel":
                solde_actuel = request.user.profile.solde_conges
                date_debut = demande.date_debut
                date_creation = timezone.localdate()
                mois_ecart = (date_debut.year - date_creation.year) * 12 + (date_debut.month - date_creation.month)
                mois_restants = 12 - date_debut.month + 1
                total = solde_actuel + ((mois_restants + mois_ecart) * TAUX)

                if total >= demande.nbre_jour:
                    demande.statut = "En attente de validation"
                elif (demande.nbre_jour - total) <= MAX_RETARD:
                    demande.statut = "En attente de validation (dérogation)"
                else:
                    messages.error(request, "Solde insuffisant même avec dérogation")
                    return JsonResponse({'success': False,'html': render(request, 'modif_supp_demande.html', {'form': form,'demande': demande,'action': action }).content.decode()})
            else:
                demande.statut = "En attente de validation"

            demande.solde_actuel = request.user.profile.solde_conges
            demande.save()
            messages.success(request, "Votre demande a été modifiée avec succès")
            return JsonResponse({'success': True, 'redirect_url': '/historique_demande/'})

        return JsonResponse({'success': False,'html': render(request, 'modif_supp_demande.html', {'form': form,'demande': demande,'action': action }).content.decode()})

    elif request.method == 'POST' and action == 'supprimer' and demande.statut in ["En attente de validation", "En attente de validation (dérogation)"]:
        demande.statut = "Demande annulée"
        demande.save()
        messages.success(request, "Votre demande a été annulée avec succès.")

        return JsonResponse({'success': True, 'redirect_url': '/historique_demande/'})

    form = DemandeCongeForm(instance=demande) if action == 'modifier' else None
    return render(request, 'modif_supp_demande.html', { 'demande': demande,'form': form,'action': action})

## ouvrir demande
def Ouvrir_Demande(request,id,action=None):
    Demande =DemandeConge.objects.get(id=id)
    role =request.user.profile.role
    if role =="manager"  and Demande.statut =="En attente de validation" or Demande.statut =="En attente de validation (dérogation)" :
           Demande.statut ="En cours de validation"
           Demande.save()
    return render(request,'voir_demande.html',{'Demande':Demande,  "role": role,'action': action })
    
def Approuver_manager(request,id):
    Demande =DemandeConge.objects.get(id=id)
    role =request.user.profile.role
    if (role == "manager" or role == "managerRH")  and ( Demande.statut =="En cours de validation"or Demande.statut =="En attente de validation" or Demande.statut == "En attente de validation (dérogation)" ):
           Demande.statut ="Approuvée par le manager"
           Demande.save()    
    return redirect('demandes_service' if role == "managerRH" else 'Liste_demandes')
  
   

def Approuver_admin(request,id):
    Demande =DemandeConge.objects.get(id=id)
    role =request.user.profile.role
    if (role == "RH" or role == "managerRH") and Demande.statut =="Approuvée par le manager":
           Demande.statut ="Approuvée"
           if Demande.type_conges.nom == "Annuel":
              profile = Demande.employe.profile
              profile.solde_conges -= Demande.nbre_jour
              profile.save()      
           Demande.save()
    return redirect('Liste_demandes')

def Rejeter_demande(request,id):
    Demande =DemandeConge.objects.get(id=id)
    role =request.user.profile.role
    if (role == "manager" or role == "managerRH") and Demande.statut == "En cours de validation":
        if Demande.manager == request.user:
            Demande.statut = "Rejetée"
            Demande.save()
        return redirect('demandes_service' if role == "managerRH" else 'Liste_demandes')

    if (role == "RH" or role == "managerRH") and Demande.statut == "Approuvée par le manager":
        Demande.statut = "Rejetée"
        Demande.save()

    return redirect('Liste_demandes')




## ouvrir demande managerRH
def Ouvrir_Demande_managerRH(request,id,action=None):
    Demande =DemandeConge.objects.get(id=id)
    role =request.user.profile.role
    if role =="managerRH"  and Demande.statut =="En attente de validation" or Demande.statut =="En attente de validation (dérogation)":
           Demande.manager == request.user
           Demande.statut ="En cours de validation"
           Demande.save()
    return render(request,'validation_managerRH.html',{'Demande':Demande,  "role": role,'action': action })
    

##types conges
def liste_types_conges(request):
    types =TypeConge.objects.all().order_by('-id')
    form = TypeCongeForm()
    type_numerotees = list(enumerate(types, start=1))

    return render(request,'types_conges.html',{'types': type_numerotees,'form': form})


def ajouter_type_conge(request):
    types = TypeConge.objects.all()

    if request.method == "POST":
        form = TypeCongeForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Type de congé ajouté avec succès.")
            return redirect('Liste_types_conges')

    else:
        form = TypeCongeForm()
    type_numerotees = list(enumerate(types, start=1))

    return render(request, 'types_conges.html', {
        'form': form,
        'types': type_numerotees
    })

from django.db.models import ProtectedError

def supprimer_type_conge(request, id):
    type_conge = TypeConge.objects.get(id=id)

    try:
        type_conge.delete()
        messages.success(request, "Type de congé supprimé avec succès.")

    except ProtectedError:
        messages.error(
            request,
            "Impossible de supprimer ce type de congé car il est utilisé "
            "dans une ou plusieurs demandes."
        )

    return redirect('Liste_types_conges')


## notification
def notifications(request):
  count=0
  if request.user.is_authenticated:
    role=request.user.profile.role
  
    if role == 'manager' :
        if request.session['espace'] == "manager":
          count = DemandeConge.objects.filter(manager=request.user,statut__in =["En attente de validation","En attente de validation (dérogation)"], notif_vue_manager=False).count()
        elif request.session['espace'] == "employe":
          count = DemandeConge.objects.filter(employe = request.user ,statut__in=["Approuvée", "Rejetée"],notif_vue_employe=False).count()

    elif role =='RH': 
        if request.session['espace'] == "rh":
          count = DemandeConge.objects.filter(statut ="Approuvée par le manager", notif_vue_rh=False).count()
        elif request.session['espace'] == "employe":
          count = DemandeConge.objects.filter(employe = request.user ,statut__in=["Approuvée", "Rejetée"],notif_vue_employe=False).count()

    elif role == "managerRH":
       if request.session['espace'] == "rh":
          count = DemandeConge.objects.filter(statut ="Approuvée par le manager", notif_vue_rh=False).count()
       elif request.session['espace'] == "employe":
          count = DemandeConge.objects.filter(employe = request.user ,statut__in=["Approuvée", "Rejetée"],notif_vue_employe=False).count()
       elif request.session['espace'] == "manager":
          count = DemandeConge.objects.filter(manager=request.user,statut__in =["En attente de validation","En attente de validation (dérogation)"], notif_vue_manager=False).count()

    elif role == 'employe':
        count = DemandeConge.objects.filter(employe = request.user ,statut__in=["Approuvée", "Rejetée"],notif_vue_employe=False).count()
  return JsonResponse({"count": count})

@login_required
def marquer_notifications_vues(request):
    role = request.user.profile.role

    if role == 'manager':
      if request.session['espace'] == "manager":

        DemandeConge.objects.filter(
            manager=request.user,
            statut__in=["En attente de validation","En attente de validation (dérogation)"],
            notif_vue_manager=False
        ).update(notif_vue_manager=True)
      elif request.session['espace'] == "employe":
           DemandeConge.objects.filter(
            employe=request.user,
            statut__in=["Approuvée", "Rejetée"],
            notif_vue_employe=False
        ).update(notif_vue_employe=True)



    elif role =='RH':
      if request.session['espace'] == "rh":

        DemandeConge.objects.filter(
            statut="Approuvée par le manager",
            notif_vue_rh=False
        ).update(notif_vue_rh=True)
      elif request.session['espace'] == "employe":
           DemandeConge.objects.filter(
            employe=request.user,
            statut__in=["Approuvée", "Rejetée"],
            notif_vue_employe=False
        ).update(notif_vue_employe=True)

    elif role == 'managerRH':
       if request.session['espace'] == "rh":

        DemandeConge.objects.filter(
            statut="Approuvée par le manager",
            notif_vue_rh=False
        ).update(notif_vue_rh=True)

       elif request.session['espace'] == "employe":
           DemandeConge.objects.filter(
            employe=request.user,
            statut__in=["Approuvée", "Rejetée"],
            notif_vue_employe=False
        ).update(notif_vue_employe=True)
           
       elif request.session['espace'] == "manager":

        DemandeConge.objects.filter(
            manager=request.user,
            statut__in=["En attente de validation","En attente de validation (dérogation)"],
            notif_vue_manager=False
        ).update(notif_vue_manager=True)


    elif role == 'employe':
        DemandeConge.objects.filter(
            employe=request.user,
            statut__in=["Approuvée", "Rejetée"],
            notif_vue_employe=False
        ).update(notif_vue_employe=True)

    return JsonResponse({"success": True})

## voir planning
def voir_planning(request):
 return render (request,'calendrier.html')


def events_demande(request):
  demandes = DemandeConge.objects.filter(employe=request.user,statut__in=["Approuvée", "Rejetée"])
  couleurs = {
        "Télétravail": "#3b82f6",
        "Annuel": "#22c55e",
        "Maladie": "#ef4444",
        "Maternité": "#ec4899",
        "Paternité": "#8b5cf6",
        "Exceptionnel": "#f59e0b",
        "Formation": "#06b6d4",
        "Mission à l'étranger": "#84cc16",
        "Mission en Tunisie": "#f97316",
    }
   
  events = []
  for demande in demandes:
         type_conge = str(demande.type_conges).strip()
         couleur = couleurs.get(type_conge, "#64748b")
         events.append({
            "title": f"{demande.type_conges} ({demande.statut})",
            "start": demande.date_debut.strftime("%Y-%m-%d"),
            "end": (demande.date_fin + timedelta(days=1)).strftime("%Y-%m-%d"),
             "backgroundColor": couleur,
             "borderColor": couleur,
             "textColor": "#ffffff",
        })
  return JsonResponse(events, safe=False)
  
def voir_planningRH(request):
 return render (request,'calendrierRH.html')


def events_toutesdemandes(request):
    role = request.user.profile.role
    service = request.GET.get('service')

    couleurs = {
        "Télétravail": "#3b82f6",
        "Annuel": "#22c55e",
        "Maladie": "#ef4444",
        "Maternité": "#ec4899",
        "Paternité": "#8b5cf6",
        "Exceptionnel": "#f59e0b",
        "Formation": "#06b6d4",
        "Mission à l'étranger": "#84cc16",
        "Mission en Tunisie": "#f97316",
    }

    events = []

    if role in ['RH', 'managerRH']:

        demande = DemandeConge.objects.filter(
            statut="Approuvée",
            type_conges__in=TypeConge.objects.values_list('id', flat=True)
        ).select_related('employe', 'type_conges')

        if service:
            demande = demande.filter(
                employe__profile__service=service
            )

        for d in demande:
            type_conge = d.type_conges.nom.strip()
            couleur = couleurs.get(type_conge, "#64748b")

            events.append({
                "title": f"{d.employe.first_name} {d.employe.last_name} - {type_conge}",
                "start": d.date_debut.strftime("%Y-%m-%d"),
                "end": (d.date_fin + timedelta(days=1)).strftime("%Y-%m-%d"),
                "backgroundColor": couleur,
                "borderColor": couleur,
                "textColor": "#ffffff",
            })

    return JsonResponse(events, safe=False)


 

def events_demandesmanager(request):
    role = request.user.profile.role

    couleurs = {
        "Télétravail": "#3b82f6",
        "Annuel": "#22c55e",
        "Maladie": "#ef4444",
        "Maternité": "#ec4899",
        "Paternité": "#8b5cf6",
        "Exceptionnel": "#f59e0b",
        "Formation": "#06b6d4",
        "Mission à l'étranger": "#84cc16",
        "Mission en Tunisie": "#f97316",
    }

    events = []

    if role in ['manager', 'managerRH']:
        demande = DemandeConge.objects.filter(
            manager=request.user,
            statut="Approuvée",
            type_conges__in=TypeConge.objects.values_list('id', flat=True)
        ).select_related('employe', 'type_conges')

        for d in demande:
            type_conge = d.type_conges.nom.strip()
            couleur = couleurs.get(type_conge, "#64748b")

            events.append({
                "title": f"{d.employe.first_name} {d.employe.last_name} - {type_conge}",
                "start": d.date_debut.strftime("%Y-%m-%d"),
                "end": (d.date_fin + timedelta(days=1)).strftime("%Y-%m-%d"),
                "backgroundColor": couleur,
                "borderColor": couleur,
                "textColor": "#ffffff",
            })

    return JsonResponse(events, safe=False)

 
def voir_planning_manager(request):
 return render (request,'calendrier_manager.html')

## dashboard
from django.db.models import  Sum
def dashboard(request):
    profile=request.user.profile
    solde_actuel = float(profile.solde_conges)
    
    solde_utilise = DemandeConge.objects.filter(employe=request.user, statut="Approuvée",type_conges__nom="Annuel").aggregate(total_utilise=Sum('nbre_jour'))['total_utilise'] or 0
    solde_utilise = float(solde_utilise)
    
    

    today = date.today()
    mois_actuel = today.month

    mois_restants = 12 - mois_actuel + 1   

    solde_a_venir = mois_restants * float(Decimal("1.75"))

    Droits_de_congés = solde_actuel + solde_a_venir   
    data_chart = json.dumps([
        solde_actuel,
        solde_utilise,
        solde_a_venir,
       Droits_de_congés
    ])
    return render(request,'cc.html',{
        'solde_actuel':solde_actuel,
        'solde_a_venir':solde_a_venir,
        'Droits_de_congés':Droits_de_congés,
        'solde_utilise':solde_utilise,
        'data_chart': data_chart
    })



@login_required
@csrf_exempt
def chatbot_view(request):


    data = json.loads(request.body)
    message = data.get("message", "").lower()

    profile = Profile.objects.get(user=request.user)
    demandes = DemandeConge.objects.filter(employe=request.user)

    if "solde" in message or "combien" in message:
        reponse = f"Tu as {profile.solde_conges} jours de congés."

    elif "attente " in message:
        nb = demandes.filter(statut="En attente de validation").count()
        reponse = f"Tu as {nb} demande(s) en attente."

    elif "en cours " in message:
        nb = demandes.filter(statut="En cours de validation").count()
        reponse = f"Tu as {nb} demande(s) en cours de validation ."

    elif "approuvé par le manager" in message:
        nb = demandes.filter(statut="approuvee par le manager").count()
        reponse = f"Tu as {nb} demande(s) approuvée(s) par le manager."

    elif "approuvé" in message or "validé" in message:
        nb = demandes.filter(statut="approuvee").count()
        reponse = f"Tu as {nb} demande(s) approuvée(s)."

    elif "rejeté" in message or "refusé" in message:
        nb = demandes.filter(statut="rejetee").count()
        reponse = f"Tu as {nb} demande(s) rejetée(s)."

    elif "annuler" in message :
        nb = demandes.filter(statut="Demande annulée").count()
        reponse = f"Tu as {nb} demande(s) annulée(s)."

    elif "dernière" in message or "dernier" in message or "derniere" in message:
       derniere = DemandeConge.objects.filter(employe=request.user).order_by("-date_creation").first()
       if derniere:
        reponse = (
            f"Ta dernière demande : {derniere.date_debut} → {derniere.date_fin} "
            f"({derniere.nbre_jour} jour(s)) — {derniere.type_conges} — {derniere.statut}."
        )
       else:
        reponse = "Tu n'as aucune demande enregistrée."

    else:
        reponse = "Je peux répondre à : solde actuel, demande en attente de validation, en cours de validation ,approuvée par le manager,approuvée, rejetée, annulée,dernière demande."

    
    return JsonResponse({"reponse": reponse})




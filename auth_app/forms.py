
from django import forms 
from .models import Profile ,DemandeConge,TypeConge
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from datetime import date, timedelta

class AjouterUtilisateur (forms.Form):
   

    def __init__(self, *args, **kwargs):
        self.user_instance = kwargs.pop('user_instance', None)
        super().__init__(*args, **kwargs)
        
        if self.user_instance is None:
          self.fields['password1'].required = True
          self.fields['password2'].required = True

    
    first_name=forms.CharField(label="Prénom")
    last_name=forms.CharField(label="Nom")
    email=forms.EmailField(label="Email")
    poste = forms.CharField(label="Poste")
    password1=forms.CharField(label="Mot de passe",strip=False, required=False, widget=forms.PasswordInput)
    password2=forms.CharField(label="Confirmer mot de passe" ,strip=False, required=False, widget=forms.PasswordInput)
    role=forms.ChoiceField(label="Rôle",choices=Profile._meta.get_field('role').choices)
    service=forms.ChoiceField(label="Service",choices=Profile._meta.get_field('service').choices)
    solde_actuel=forms.DecimalField(label="Solde actuel")
    manager = forms.ModelChoiceField(
        queryset=User.objects.filter(profile__role__in=['manager', 'managerRH']).order_by('first_name', 'last_name'),
        required=False,
        label="Manager"
    )
    manager.label_from_instance = lambda obj: f"{obj.first_name} {obj.last_name} - {obj.profile.service} "
    
    def clean_first_name(self):
       first_name=self.cleaned_data.get("first_name")
       if len(first_name)<2  :
           raise ValidationError ('Au moins 2 caractères')
       return first_name
     
    def clean_last_name(self):
       last_name=self.cleaned_data.get("last_name")
       if len(last_name)<2  :
           raise ValidationError ('Au moins 2 caractères')
       return last_name
    
    def clean_email(self):
       email = self.cleaned_data.get("email")

       if self.user_instance:
        if User.objects.filter(email=email).exclude(pk=self.user_instance.pk).exists():
            raise ValidationError("Cet email existe déjà.")
       else:
        if User.objects.filter(email=email).exists():
            raise ValidationError("Cet email existe déjà.")

       return email

    
    def clean (self):
     cleaned_data=super().clean()
     password1=cleaned_data.get("password1")
     password2=cleaned_data.get("password2")
     if password1 != password2 :
        raise ValidationError("Les mot de passe ne correspondent pas.")
     return cleaned_data


##demandeCongesForm
class DemandeCongeForm(forms.ModelForm):
   
   class Meta:
      model = DemandeConge
      fields =['solde_actuel','date_debut','date_fin','nbre_jour','type_conges','piece_jointe','session_debut','session_fin','commentaire']
      labels = {
         'solde_actuel':'Solde actuel',
         'date_debut':'Date de début',
         'date_fin':'Date de fin',
         'nbre_jour':'Nombre de jours demandé',
         'type_conges': 'Types de congés',
         'piece_jointe':'Pièce jointe',
         'session_debut':'session_debut',
         'session_fin':'session_fin',
         'commentaire':'commentaire',

      }
      widgets = {
         'solde_actuel':forms.NumberInput(attrs={'readonly':'readonly'}),
         'date_debut': forms.DateInput(attrs={'type':'date', 'id': 'date_debut'},format='%Y-%m-%d'),
         'date_fin': forms.DateInput(attrs={'type':'date', 'id': 'date_fin'},format='%Y-%m-%d'),
         'nbre_jour':forms.NumberInput(attrs={'readonly':'readonly', 'id': 'nombre_jours'}),
         'type_conges': forms.Select(attrs={'class': 'form-control'}),
         'piece_jointe': forms.ClearableFileInput(attrs={'class': 'file-input'}),
         'session_debut': forms.Select(attrs={'id': 'session_debut'}),
         'session_fin': forms.Select(attrs={'id': 'session_fin'}),
         'commentaire': forms.Textarea(attrs={'class': 'form-control','placeholder': 'Exprimez votre demande...','rows': 4})
      }
  
   def clean(self):
       c_data = super().clean()
       date_debut =c_data.get('date_debut')
       date_fin =c_data.get('date_fin')
       type_conges= c_data.get('type_conges')
       piece_jointe= c_data.get('piece_jointe')

      

       if date_debut and date_fin:
         if date_debut > date_fin:
             raise ValidationError("La date de fin doit être supérieure ou égale à la date de début.")
          
        
      
         
       if date_debut and date_debut < date.today():
            raise ValidationError("Vous ne pouvez pas choisir une date passée.")
       

       if date_debut and date_fin :
          date_existe=DemandeConge.objects.filter(employe=self.instance.employe,
                                                date_debut__lte=date_fin,
                                                date_fin__gte=date_debut ).exclude (statut='Demande annulée')
                                            
           
          if self.instance and self.instance.pk :
               date_existe = date_existe.exclude(pk=self.instance.pk)
          if date_existe.exists():
               raise ValidationError("Vous avez déjà une demande dans cette période.")
       if type_conges and type_conges.nom == 'Maladie' and not piece_jointe:
                raise ValidationError("La pièce jointe est obligatoire pour un congé maladie.")

       return c_data
   
      ##form typeconge
class TypeCongeForm(forms.ModelForm):
      class Meta:
         model = TypeConge
         fields = ['nom']
         widgets = {'nom': forms.TextInput(attrs={'class': 'form-control'}),}

      def clean_nom(self):
            data = self.cleaned_data['nom']
            if not data.replace(" ", "").isalpha():
             raise forms.ValidationError("Seulement des lettres sont autorisés")
            if TypeConge.objects.filter(nom=data).exists():
             raise forms.ValidationError("Ce type existe déjà")
            return data
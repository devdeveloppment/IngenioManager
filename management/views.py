from django.contrib.auth.decorators import login_required

# Vue pour l'espace ingénieur
@login_required
def espace_ingenieur(request):
    # Notifications dynamiques (à adapter selon ton modèle Notification)
    nb_notifications = 0
    # Exemple : si tu ajoutes un modèle Notification lié à Ingenieur, fais :
    # nb_notifications = Notification.objects.filter(ingenieur=ingenieur, lu=False).count() if ingenieur else 0
    # On suppose que l'utilisateur est lié à un objet Ingenieur via un champ OneToOne ou ForeignKey

    ingenieur = Ingenieur.objects.filter(email=request.user.email).first()

    if not ingenieur:
        context = {
            'ingenieur': None,
            'projets_infos': [],
            'nb_projets': 0,
            'nb_en_cours': 0,
            'nb_termines': 0,
            'nb_en_attente': 0,
            'nb_annules': 0,
            'progression_moyenne': None,
            'echeances_semaine': 0,
            'echeances_mois': 0,
            'nb_notifications': 0,
            'erreur_ingenieur': "Aucun ingénieur n'est lié à votre compte utilisateur ({{ request.user.email }}). Contactez l'administrateur."
        }
        return render(request, 'espace_ingenieur/espace_ingenieur.html', context)

    # Récupère tous les projets
    tous_projets = Projet.objects.all()
    projets_infos = []
    # Pour les stats, on compte les projets où l'ingénieur est membre ou chef
    projets_perso = []
    for projet in tous_projets:
        equipe = Ingenieur.objects.filter(projets__projet=projet)
        chef = projet.chef_projet
        est_membre = equipe.filter(id=ingenieur.id).exists()
        est_chef = chef and chef.id == ingenieur.id
        # Pour stats
        if est_membre or est_chef:
            projets_perso.append(projet)
        projets_infos.append({
            'projet': projet,
            'equipe': equipe,
            'chef': chef,
            'est_membre': est_membre,
            'est_chef': est_chef
        })

    # Statistiques dynamiques
    nb_projets = len(projets_perso)
    nb_en_cours = sum(1 for p in projets_perso if p.etat == 'EC')
    nb_termines = sum(1 for p in projets_perso if p.etat == 'TE')
    nb_en_attente = sum(1 for p in projets_perso if p.etat == 'PL')
    nb_annules = sum(1 for p in projets_perso if p.etat == 'AN')

    # Progression moyenne (si champ progression existe, sinon None)
    progressions = [getattr(p, 'progression', None) for p in projets_perso if hasattr(p, 'progression') and getattr(p, 'progression', None) is not None]
    progression_moyenne = round(sum(progressions) / len(progressions), 1) if progressions else None

    # Échéances (projets qui finissent cette semaine/mois)
    from datetime import date, timedelta
    today = date.today()
    semaine_fin = today + timedelta(days=7)
    mois_fin = today.replace(day=28) + timedelta(days=4)
    mois_fin = mois_fin - timedelta(days=mois_fin.day)
    echeances_semaine = sum(1 for p in projets_perso if p.date_fin >= today and p.date_fin <= semaine_fin)
    echeances_mois = sum(1 for p in projets_perso if p.date_fin >= today and p.date_fin <= mois_fin)

    context = {
        'ingenieur': ingenieur,
        'projets_infos': projets_infos,
        'nb_projets': nb_projets,
        'nb_en_cours': nb_en_cours,
        'nb_termines': nb_termines,
        'nb_en_attente': nb_en_attente,
        'nb_annules': nb_annules,
        'progression_moyenne': progression_moyenne,
        'echeances_semaine': echeances_semaine,
        'echeances_mois': echeances_mois,
        'nb_notifications': nb_notifications,
    }
    return render(request, 'espace_ingenieur/espace_ingenieur.html', context)
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import Ingenieur, Categorie, MembreProjet, Projet
from .forms import ClientForm, IngenieurForm, CategorieForm, CustomUserCreationForm, ProjetForm
from django.db.models import Count
from .models import Ingenieur, Projet, Categorie


def categorie(request):
    if request.method == 'POST':
        form = CategorieForm(request.POST,request.FILES)
        if form.is_valid():
            cat = form.save()
            return redirect('categories')
        else:
            print(form.errors)
            
    else: 
        form =CategorieForm()
    return render(request, 'categorie.html', {'form': form})


def categories(request):
    categorie = Categorie.objects.all()
    return render(request, 'categories.html', {'categ': categorie})


def modifyCategorie(request,id):
    
    categorie= Categorie.objects.get(id=id)
    form = CategorieForm(instance=categorie)
    if request.method == 'POST':
        form = CategorieForm(request.POST,instance=categorie )
        if form.is_valid():
            form.save()
        return redirect ('categories')

    return render (request, 'modif.html', {'form':form, 'Categorie':Categorie})


def deleteCategorie(request,id):
    categorie = Categorie.objects.get(id=id)
    categorie.delete()
    return redirect ('categories')
    
def ajout_Ingenieur(request):
    if request.method == 'POST':
        form = IngenieurForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('liste_ingenieurs')  # Vérifie que le nom est exactement celui défini dans urls.py
    else:
        form = IngenieurForm()
    return render(request, 'ingenieur.html', {'form': form})


def liste_ingenieurs(request):
    ingenieurs_list = Ingenieur.objects.all()
    return render(request, 'Ingenieurs.html', {'Ingenieurs': ingenieurs_list})

def modifyIngenieur(request,id):  
    ingenieur= Ingenieur.objects.get(id=id)
    form = IngenieurForm(instance=ingenieur)
    if request.method == 'POST':
        form = IngenieurForm(request.POST,instance=ingenieur )
        if form.is_valid():
            form.save()
        return redirect ('liste_ingenieurs')
    return render (request, 'modi_Ingenieur.html', {'form':form, 'Ingenieur':ingenieur})

def inscription(request):
    from django.contrib import messages
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Création automatique de l'objet Ingenieur lié à l'utilisateur
            Ingenieur.objects.create(
                nom=user.username,
                prenom="",
                age=0,
                niveaux_etude="Non renseigné",
                niveaux_experience="Non renseigné",
                email=user.email,
                telephone="",
                categorie=Categorie.objects.first(),  # à adapter selon ton besoin
                dteNaissance="2000-01-01"
            )
            return redirect('espace_ingenieur')
        else:
            messages.error(request, "Erreur lors de l'inscription. Veuillez vérifier les champs du formulaire.")
    else:
        form = CustomUserCreationForm()
    return render(request, 'inscription.html', {'form': form})

def connexion(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('espace_ingenieur')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    return render(request, 'connexion.html')

def deleteIngenieur(request,id):
    ingenieur = Ingenieur.objects.get(id=id)
    ingenieur.delete()
    return redirect ('Ingenieurs')


def Accueil(request):
    return render(request, 'index.html')


def Dashboard(request):
    projet = Projet.objects.all().count()
    ingenieur = Ingenieur.objects.all().count()
    contains = { 'projet': projet, 'ingenieur':ingenieur }
    return render(request, 'dashbore.html', contains)


def deconnexion(request):
    logout(request)
    return redirect('connexion')




def ajout_client(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('listeClient')  # Vérifie que le nom est exactement celui défini dans urls.py
    else:
        form = ClientForm()
    return render(request, 'ajoutclient.html', {'form': form})

def listeClient(request):
    clients = Client.objects.all()
    contains = {'clients': clients}
    return render(request, "listeClient.html",  {'clients': clients})


def listeProjet(request):
    projet = Projet.objects.all()
    ings = Ingenieur.objects.all()
    return render(request, 'list_projects.html', {'projets':projet, 'ings':ings})

from .models import Ingenieur, Projet, Categorie, Client, MembreProjet  # <-- ajoute Client ici si ce n'est pas déjà fait


def creer_projet(request):
    membres = Ingenieur.objects.all()
    clients = Client.objects.all()
    if request.method == 'POST':
        nom = request.POST['nom']
        description = request.POST['description']
        date_debut = request.POST['date_debut']
        date_fin = request.POST['date_fin']
        etat = request.POST['etat']
        chef = request.POST.get('chef_projet')
        client_id = request.POST.get('client')
        if not client_id:
            messages.error(request, "Veuillez sélectionner un client.")
            return render(request, 'creerProjet.html', {'Membres': membres, 'Clients': clients})
        try:
            client_obj = Client.objects.get(id=client_id)
        except Client.DoesNotExist:
            messages.error(request, "Le client sélectionné n'existe pas.")
            return render(request, 'creerProjet.html', {'Membres': membres, 'Clients': clients})
        chef_projet = Ingenieur.objects.get(pk=int(chef)) if chef else None

        objet_client_id = request.POST.get('objet_client')
        objet_client_obj = None
        if objet_client_id:
            try:
                objet_client_obj = Client.objects.get(id=objet_client_id)
            except Client.DoesNotExist:
                objet_client_obj = None

        projetCreer = Projet.objects.create(
            nom=nom,
            description=description,
            date_debut=date_debut,
            date_fin=date_fin,
            etat=etat,
            chef_projet=chef_projet,
            client=client_obj,
        )
        print("Projet créé :", projetCreer.id, projetCreer.nom, projetCreer.client)

        for ing in membres:
            membre = request.POST.get(f"membres_{ing.id}")
            if membre:
                ingenieurSele = Ingenieur.objects.get(pk=int(membre))
                MembreProjet.objects.create(
                    projet=projetCreer,
                    membre=ingenieurSele
                )
        return redirect('listeProjet')

    return render(request, 'creerProjet.html', {'Membres': membres, 'Clients': clients})


def detail_projet(request, pk):
    projet = get_object_or_404(Projet, pk=pk)
    equipes = MembreProjet.objects.filter(projet__id = pk)
    return render(request, 'detailProjet.html', {'projet': projet, 'equipes': equipes})



def ListeProjetsView(LoginRequiredMixin, ListView):
    model = Projet
    template_name = 'list_projects.html'
    context_object_name = 'projets'

def DetailProjetView(LoginRequiredMixin, DetailView):
    model = Projet
    template_name = 'project_detail.html'


def ajouter_ingenieur_projet(request, pk):
    projet = get_object_or_404(Projet, pk=pk)
    if request.method == 'POST':
        form = IngenieurForm(request.POST)
        if form.is_valid():
            ingenieur = form.save(commit=False)
            ingenieur.user = request.user
            ingenieur.save()
            projet.ingenieurs.add(ingenieur)
            return redirect('detail_projet', pk=projet.pk)
    else:
        form = IngenieurForm()
    return render(request, 'add_engineer.html', {'form': form, 'projet': projet})

def detailIngenieur(request, id):
    ingenieur = get_object_or_404(Ingenieur, id=id)
    return render(request, 'detailIngenieur.html', {'ingenieur': ingenieur})



def supprimerProjet(request, id):
    projet = get_object_or_404(Projet, id=id)
    if request.method == 'POST':
        projet.delete()
        return redirect('listeProjet')
    return render(request, 'delete_projet.html', {'projet': projet})



def modifyProjet(request, id):
    projet = get_object_or_404(Projet, id=id)
    if request.method == 'POST':
        form = ProjetForm(request.POST, instance=projet)
        if form.is_valid():
            form.save()
            return redirect('listeProjet')
    else:
        form = ProjetForm(instance=projet)
    return render(request, 'modify_projet.html', {'form': form, 'projet': projet})









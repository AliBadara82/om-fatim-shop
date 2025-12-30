from django.db import models
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver

class Fournisseur(models.Model):
    nom = models.CharField(max_length=100)
    contact = models.CharField(max_length=100, blank=True)
    adresse = models.TextField(blank=True)
    def __str__(self):
        return self.nom

class Produit(models.Model):
    nom = models.CharField(max_length=100)
    categorie = models.CharField(max_length=50, blank=True)
    sous_categorie = models.CharField(max_length=50, blank=True)
    couleur = models.CharField(max_length=50, blank=True)
    taille = models.CharField(max_length=50, blank=True)
    prix_achat = models.DecimalField(max_digits=10, decimal_places=2)
    autres_depenses = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    prix_revient = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    prix_vente = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)
    fournisseur = models.ForeignKey(Fournisseur, on_delete=models.SET_NULL, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.prix_revient = self.prix_achat + self.autres_depenses
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nom

class Client(models.Model):
    nom = models.CharField(max_length=100)
    email = models.EmailField(unique=True, blank=True)
    adresse = models.TextField(blank=True)
    def __str__(self):
        return self.nom

class Agent(models.Model):
    nom = models.CharField(max_length=100)
    contact = models.CharField(max_length=100, blank=True)
    role = models.CharField(max_length=50)
    type_remuneration = models.CharField(max_length=50)
    commission_pourcentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    def __str__(self):
        return self.nom

class Vente(models.Model):
    client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True)
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.IntegerField()
    prix_vente = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateTimeField(default=timezone.now)
    vendeur = models.ForeignKey(Agent, on_delete=models.SET_NULL, null=True, blank=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        self.total = self.quantite * self.prix_vente
        self.produit.stock -= self.quantite
        self.produit.save()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Vente {self.id}"

class Depense(models.Model):
    categorie = models.CharField(max_length=50)
    cout = models.DecimalField(max_digits=10, decimal_places=2)
    commentaire = models.TextField(blank=True)
    date = models.DateTimeField(default=timezone.now)
    fournisseur = models.ForeignKey(Fournisseur, on_delete=models.SET_NULL, null=True, blank=True)
    def __str__(self):
        return f"{self.categorie} - {self.cout}€"

class EntreeStock(models.Model):
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.IntegerField()
    date = models.DateTimeField(default=timezone.now)
    cout_total = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        self.produit.stock += self.quantite
        self.produit.save()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Entrée {self.quantite} de {self.produit.nom}"

class Compte(models.Model):
    nom = models.CharField(max_length=100)
    numero = models.CharField(max_length=50, unique=True)
    solde = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    type = models.CharField(max_length=50)  # Depenses, Benefices, Epargne

    def __str__(self):
        return self.nom

# Mise à jour automatique des comptes après une vente ou une dépense
@receiver(post_save, sender=Vente)
def update_benefice(sender, instance, **kwargs):
    compte = Compte.objects.filter(type='Benefices').first()
    if compte:
        benefice = instance.total - (instance.quantite * instance.produit.prix_revient)
        compte.solde += benefice
        compte.save()

@receiver(post_save, sender=Depense)
def update_depense(sender, instance, **kwargs):
    compte = Compte.objects.filter(type='Depenses').first()
    if compte:
        compte.solde -= instance.cout
        compte.save()
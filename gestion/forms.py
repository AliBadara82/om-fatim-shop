from django import forms
from .models import Produit, Client, Agent, Vente, Depense, EntreeStock, Fournisseur

class FournisseurForm(forms.ModelForm):
    class Meta:
        model = Fournisseur
        fields = '__all__'

class ProduitForm(forms.ModelForm):
    class Meta:
        model = Produit
        fields = '__all__'

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = '__all__'

class AgentForm(forms.ModelForm):
    class Meta:
        model = Agent
        fields = '__all__'

class VenteForm(forms.ModelForm):
    class Meta:
        model = Vente
        fields = ['client', 'produit', 'quantite', 'prix_vente', 'vendeur']
        widgets = {
            'date': forms.HiddenInput(),
        }

class DepenseForm(forms.ModelForm):
    class Meta:
        model = Depense
        fields = '__all__'

class EntreeStockForm(forms.ModelForm):
    class Meta:
        model = EntreeStock
        fields = ['produit', 'quantite', 'cout_total']
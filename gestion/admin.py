from import_export.admin import ImportExportModelAdmin
from django.contrib import admin
from .models import (
    Fournisseur, Produit, Client, Agent,
    Vente, Depense, EntreeStock, Compte
)

# Affichage amélioré pour certains modèles
class ProduitAdmin(admin.ModelAdmin):
    list_display = ('nom', 'categorie', 'prix_vente', 'stock', 'fournisseur')
    list_filter = ('categorie', 'fournisseur')
    search_fields = ('nom',)

class VenteAdmin(admin.ModelAdmin):
    list_display = ('id', 'produit', 'quantite', 'total', 'date', 'vendeur', 'client')
    list_filter = ('date', 'vendeur')

class DepenseAdmin(admin.ModelAdmin):
    list_display = ('categorie', 'cout', 'date', 'fournisseur')
    list_filter = ('categorie', 'date')

# Enregistrement de tous les modèles
admin.site.register(Fournisseur)
admin.site.register(Produit, ProduitAdmin)
admin.site.register(Client)
admin.site.register(Agent)
admin.site.register(Vente, ImportExportModelAdmin)
admin.site.register(Depense, ImportExportModelAdmin)
admin.site.register(EntreeStock)
admin.site.register(Compte)
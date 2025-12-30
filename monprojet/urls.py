from gestion.views import tableau_bord, accueil
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from django.views.generic import TemplateView
from gestion.views import accueil
from gestion.views import (
    tableau_bord,
    inventaire,
    ventes,
    imprimer_facture,
    personnel,
    depenses,
    comptabilite,
)

urlpatterns = [
    # Admin Django
    path('admin/', admin.site.urls),

    # Authentification
    path('accounts/login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Nos pages personnalisées
    path('', accueil, name='accueil'),  # Page d'accueil jolie
    path('gestion/', tableau_bord, name='tableau_bord'), # Ancien tableau de bord, maintenant accessible via /gestion/
    path('inventaire/', inventaire, name='inventaire'),
    path('ventes/', ventes, name='ventes'),
    path('facture/<int:vente_id>/', imprimer_facture, name='imprimer_facture'),
    path('personnel/', personnel, name='personnel'),
    path('depenses/', depenses, name='depenses'),
    path('comptabilite/', comptabilite, name='comptabilite'),
    path('apropos/', TemplateView.as_view(template_name='apropos.html'), name='apropos'),
]
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.db.models import Sum
from django.utils import timezone
from django_filters.views import FilterView
from .models import Produit, Vente, Depense, Agent, Fournisseur, Compte, EntreeStock
from .forms import VenteForm, EntreeStockForm, DepenseForm, FournisseurForm, AgentForm
from weasyprint import HTML
from io import BytesIO
from datetime import datetime

@login_required
def accueil(request):
    produits_phares = Produit.objects.filter(stock__gt=0).order_by('-stock')[:6]  # 6 produits les plus en stock
    return render(request, 'accueil.html', {'produits_phares': produits_phares})

@login_required
def tableau_bord(request):
    current_year = timezone.now().year

    ventes_total = Vente.objects.aggregate(total=Sum('total'))['total'] or 0
    depenses_total = Depense.objects.aggregate(total=Sum('cout'))['total'] or 0
    benefice = ventes_total - depenses_total
    valeur_stock = sum(p.stock * p.prix_revient for p in Produit.objects.all())
    stocks_bas = Produit.objects.filter(stock__lt=10)

    # Graphique : ventes par mois cette année
    ventes_par_mois = []
    for m in range(1, 13):
        total_mois = Vente.objects.filter(date__year=current_year, date__month=m).aggregate(Sum('total'))['total__sum'] or 0
        ventes_par_mois.append(total_mois)

    context = {
        'ventes_total': ventes_total,
        'depenses_total': depenses_total,
        'benefice': benefice,
        'valeur_stock': valeur_stock,
        'stocks_bas': stocks_bas,
        'ventes_mensuelles': ventes_par_mois,
        'current_year': current_year,
    }
    return render(request, 'tableau_bord.html', context)

@login_required
def inventaire(request):
    if request.method == 'POST':
        form = EntreeStockForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('inventaire')
    else:
        form = EntreeStockForm()

    produits = Produit.objects.all()
    return render(request, 'inventaire.html', {'produits': produits, 'form': form})

@login_required
def ventes(request):
    if request.method == 'POST':
        form = VenteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('ventes')
    else:
        form = VenteForm()

    # Filtres par date
    annee = request.GET.get('annee')
    mois = request.GET.get('mois')
    ventes_list = Vente.objects.all().order_by('-date')

    if annee:
        ventes_list = ventes_list.filter(date__year=annee)
    if mois:
        ventes_list = ventes_list.filter(date__month=mois)

    context = {
        'ventes': ventes_list,
        'form': form,
    }
    return render(request, 'ventes.html', context)

@login_required
def imprimer_facture(request, vente_id):
    vente = get_object_or_404(Vente, id=vente_id)
    html_string = render(request, 'facture_template.html', {'vente': vente}).content.decode()
    pdf_file = HTML(string=html_string).write_pdf()
    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="facture_{vente_id}.pdf"'
    return response

@login_required
def personnel(request):
    if request.method == 'POST':
        form = AgentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('personnel')
    else:
        form = AgentForm()

    agents = Agent.objects.all()
    for agent in agents:
        ventes_agent = Vente.objects.filter(vendeur=agent)
        agent.total_ventes = ventes_agent.aggregate(Sum('total'))['total__sum'] or 0
        agent.commission = agent.total_ventes * (agent.commission_pourcentage / 100)

    return render(request, 'personnel.html', {'agents': agents, 'form': form})

@login_required
def depenses(request):
    if request.method == 'POST':
        if 'depense' in request.POST:
            form_depense = DepenseForm(request.POST)
            if form_depense.is_valid():
                form_depense.save()
        elif 'fournisseur' in request.POST:
            form_fournisseur = FournisseurForm(request.POST)
            if form_fournisseur.is_valid():
                form_fournisseur.save()
        return redirect('depenses')
    else:
        form_depense = DepenseForm()
        form_fournisseur = FournisseurForm()

    # Filtres par date
    annee = request.GET.get('annee')
    mois = request.GET.get('mois')
    depenses_list = Depense.objects.all().order_by('-date')

    if annee:
        depenses_list = depenses_list.filter(date__year=annee)
    if mois:
        depenses_list = depenses_list.filter(date__month=mois)

    context = {
        'depenses': depenses_list,
        'fournisseurs': Fournisseur.objects.all(),
        'form_depense': form_depense,
        'form_fournisseur': form_fournisseur,
    }
    return render(request, 'depenses.html', context)

@login_required
def comptabilite(request):
    # Filtres
    annee = request.GET.get('annee')
    mois = request.GET.get('mois')

    ventes = Vente.objects.all()
    depenses = Depense.objects.all()

    if annee:
        ventes = ventes.filter(date__year=annee)
        depenses = depenses.filter(date__year=annee)
    if mois:
        ventes = ventes.filter(date__month=mois)
        depenses = depenses.filter(date__month=mois)

    ventes_total = ventes.aggregate(total=Sum('total'))['total'] or 0
    depenses_total = depenses.aggregate(total=Sum('cout'))['total'] or 0
    benefice = ventes_total - depenses_total

    context = {
        'chiffre_affaires': ventes_total,
        'depenses_total': depenses_total,
        'benefice': benefice,
        'comptes': Compte.objects.all(),
        'ventes': ventes.order_by('-date')[:20],
        'depenses': depenses.order_by('-date')[:20],
    }
    return render(request, 'comptabilite.html', context)
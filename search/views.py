from django.shortcuts import render
from django.db.models import Q
from store.models import Product
from django.template.loader import render_to_string
from django.http import HttpResponse

# Basic synonyms mapping (fallback for elasticsearch)
SYNONYMS = {
    "bike oil": "2-Wheeler Oils",
    "gaadi ka tel": "engine oil",
    "car oil": "4-Wheeler Oils",
}

def apply_synonyms(query):
    query = query.lower()
    for key, val in SYNONYMS.items():
        if key in query:
            query = query.replace(key, val)
    return query

def search_suggest(request):
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return HttpResponse("")
        
    q = apply_synonyms(q)
    
    products = Product.objects.filter(
        Q(title__icontains=q) | 
        Q(brand__icontains=q) | 
        Q(category__name__icontains=q)
    )[:5]
    
    if not products:
        return HttpResponse("<div class='p-4 text-steel-500'>No products found.</div>")
        
    return render(request, 'search/suggest.html', {'products': products})

def search_results(request):
    q = request.GET.get('q', '').strip()
    original_q = q
    q = apply_synonyms(q)
    
    products = Product.objects.filter(
        Q(title__icontains=q) | 
        Q(brand__icontains=q) | 
        Q(category__name__icontains=q)
    )
    
    return render(request, 'search/results.html', {'products': products, 'query': original_q})

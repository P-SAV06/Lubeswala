from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from store.models import Product, PriceHistory
from django.db.models import Avg, Max, Min
from core.services.ai_engine import generate_seo_content, get_embedding
from django.http import JsonResponse
import json

@staff_member_required
def index(request):
    products = Product.objects.all()
    
    # Calculate some basic metrics for the charts
    product_stats = []
    for p in products:
        hist = p.price_history.order_by('recorded_at')
        if hist.exists():
            prices = [float(h.price) for h in hist]
            min_p, max_p = min(prices), max(prices)
            trend = "up" if prices[-1] > prices[0] else "down" if prices[-1] < prices[0] else "flat"
        else:
            min_p = max_p = float(p.base_price)
            trend = "flat"
            
        product_stats.append({
            'product': p,
            'min_price': min_p,
            'max_price': max_p,
            'current': float(p.base_price),
            'trend': trend
        })
        
    context = {
        'stats': product_stats,
        'total_products': products.count(),
        'avg_price': products.aggregate(Avg('base_price'))['base_price__avg']
    }
    return render(request, 'dashboard/index.html', context)

@staff_member_required
def generate_ai_content(request, product_id):
    if request.method == "POST":
        p = Product.objects.get(id=product_id)
        
        # Call the AI Engine
        content = generate_seo_content(p.title, p.brand, p.category.name, p.pack_size)
        embedding = get_embedding(p.title + " " + p.description)
        
        # Update product
        p.seo_title = content.get('seo_title', '')
        p.meta_description = content.get('meta_description', '')
        p.schema_markup = content
        p.embedding = embedding
        p.save()
        
        return JsonResponse({'status': 'success', 'message': 'AI content generated.'})
    return JsonResponse({'status': 'error'}, status=400)

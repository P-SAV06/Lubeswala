from django.shortcuts import render, get_object_or_404, redirect
from .models import Category, Product, Discount, Cart, CartItem, Order, OrderItem
from django.utils import timezone
from core.services.ai_engine import get_similar_products
from django.contrib import messages

def get_base_context(request=None):
    context = {
        'brands': Product.objects.values_list('brand', flat=True).distinct(),
        'cart_count': 0
    }
    if request:
        cart = get_cart(request)
        context['cart_count'] = sum(item.quantity for item in cart.items.all())
    return context

def get_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        session_id = request.session.session_key
        if not session_id:
            request.session.create()
            session_id = request.session.session_key
        cart, _ = Cart.objects.get_or_create(session_id=session_id)
    return cart

def home(request):
    context = get_base_context(request)
    
    # Best Sellers (For demo, just picking the first 4 products)
    context['best_sellers'] = Product.objects.all()[:4]
    
    # Discounted Products
    now = timezone.now()
    active_discounts = Discount.objects.filter(start_date__lte=now, end_date__gte=now).select_related('product')
    
    discounted_products = []
    for discount in active_discounts:
        discounted_price = float(discount.product.base_price) * (1 - float(discount.discount_percentage)/100)
        discounted_products.append({
            'product': discount.product,
            'discount': discount,
            'new_price': round(discounted_price, 2)
        })
    
    context['discounted_products'] = discounted_products
    return render(request, 'store/home.html', context)

def category_view(request, slug, template_name):
    cat = get_object_or_404(Category, slug=slug)
    products = cat.products.all()
    
    # Brand filtering
    brand = request.GET.get('brand')
    if brand:
        products = products.filter(brand__icontains=brand)
        
    # Price filtering
    price_range = request.GET.get('price')
    if price_range == 'under100':
        products = products.filter(base_price__lt=100)
    elif price_range == '100-500':
        products = products.filter(base_price__gte=100, base_price__lte=500)
    elif price_range == '500-2000':
        products = products.filter(base_price__gte=500, base_price__lte=2000)
    elif price_range == 'over2000':
        products = products.filter(base_price__gt=2000)
        
    context = get_base_context(request)
    context.update({
        'category': cat,
        'products': products
    })
    return render(request, template_name, context)

def category_2_wheeler(request):
    return category_view(request, '2-wheeler-oils', 'store/category.html')

def category_4_wheeler(request):
    return category_view(request, '4-wheeler-oils', 'store/category.html')

def category_heavy_vehicle(request):
    return category_view(request, 'heavy-vehicle-oils', 'store/category.html')

def category_heavy_machinery(request):
    return category_view(request, 'heavy-machinery-oils', 'store/category.html')

def category_coolants(request):
    return category_view(request, 'coolants-topups', 'store/category.html')

def product_detail(request, sku):
    product = get_object_or_404(Product, sku=sku)
    
    all_products = list(Product.objects.exclude(id=product.id))
    similar_products = get_similar_products(product, all_products, top_n=4)
    
    context = get_base_context(request)
    context.update({
        'product': product,
        'similar_products': similar_products,
        'reviews': product.reviews.all()
    })
    return render(request, 'store/product.html', context)

def about_view(request):
    return render(request, 'store/about.html', get_base_context(request))

def cart_view(request):
    cart = get_cart(request)
    context = get_base_context(request)
    context.update({
        'cart': cart,
        'items': cart.items.select_related('product').all()
    })
    return render(request, 'store/cart.html', context)

def add_to_cart(request, sku):
    product = get_object_or_404(Product, sku=sku)
    cart = get_cart(request)
    
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
        
    messages.success(request, f"{product.title} added to your cart.")
    return redirect('cart_view')

def checkout_view(request):
    cart = get_cart(request)
    if not cart.items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect('cart_view')
        
    if request.method == 'POST':
        # Simulated checkout
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            email=request.POST.get('email', 'guest@example.com'),
            address=request.POST.get('address', 'Unknown'),
            total_amount=cart.get_total(),
            status='Confirmed'
        )
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                price=item.product.base_price,
                quantity=item.quantity
            )
        cart.items.all().delete()
        messages.success(request, f"Order #{order.id} placed successfully!")
        return redirect('home')
        
    context = get_base_context(request)
    context['cart'] = cart
    return render(request, 'store/checkout.html', context)

def analytics_view(request):
    return render(request, 'store/analytics.html', get_base_context(request))

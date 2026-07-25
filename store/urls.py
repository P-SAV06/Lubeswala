from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('2-wheeler-oils/', views.category_2_wheeler, name='category_2_wheeler'),
    path('4-wheeler-oils/', views.category_4_wheeler, name='category_4_wheeler'),
    path('heavy-vehicle-oils/', views.category_heavy_vehicle, name='category_heavy_vehicle'),
    path('heavy-machinery-oils/', views.category_heavy_machinery, name='category_heavy_machinery'),
    path('coolants-topups/', views.category_coolants, name='category_coolants'),
    path('products/<str:sku>/', views.product_detail, name='product_detail'),
    path('about/', views.about_view, name='about'),
    path('cart/', views.cart_view, name='cart_view'),
    path('cart/add/<str:sku>/', views.add_to_cart, name='add_to_cart'),
    path('checkout/', views.checkout_view, name='checkout_view'),
    path('technology/', views.analytics_view, name='analytics'),
]

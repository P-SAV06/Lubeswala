from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='dashboard_index'),
    path('generate-ai/<int:product_id>/', views.generate_ai_content, name='dashboard_generate_ai'),
]

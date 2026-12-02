from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('<slug:slug>/', views.product_detail, name='product_detail'),

    # API
    path('api/', api_views.product_api, name='product_api'),
]
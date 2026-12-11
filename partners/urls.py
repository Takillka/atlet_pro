from django.urls import path

from . import views

app_name = 'partners'

urlpatterns = [
    path('', views.partner_list, name='partner_list'),
    path('add/', views.partner_create, name='partner_create'),
    path('<int:partner_id>/edit/', views.partner_edit, name='partner_edit'),
    path('<int:partner_id>/sales/', views.partner_sales, name='partner_sales'),
    path('products/', views.product_list, name='product_list'),
    path('calculator/', views.calculator, name='calculator')
]

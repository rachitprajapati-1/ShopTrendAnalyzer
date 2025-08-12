from django.urls import path
from . import views

app_name = 'analyze'

urlpatterns = [
    path('', views.home, name='home'),
    path('analyze/', views.analyze, name='analyze'),
    path('smartshop/', views.smartshop, name='smartshop'),
]

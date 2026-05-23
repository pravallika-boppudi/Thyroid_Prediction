from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('training_part/', views.training_part, name='training_part'),
    path('DatasetView/', views.DatasetView, name='DatasetView'),
    
]


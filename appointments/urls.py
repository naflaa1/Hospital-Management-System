from django.urls import path
from . import views

urlpatterns = [
    path('dynamic-slots/', views.get_dynamic_slots, name='get_dynamic_slots'),
]

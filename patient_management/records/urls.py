from django.urls import path
from . import views

urlpatterns = [
    path('', views.patient_list, name='patient_list'),
    path('upload/', views.upload_file, name='upload'),
]

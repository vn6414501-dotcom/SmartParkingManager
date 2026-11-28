
from django.urls import path
from . import views

urlpatterns = [
    path('', views.user_login, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('slots/', views.slot_list, name='slots'),
    path('entry/', views.vehicle_entry, name='entry'),
    path('exit/', views.vehicle_exit, name='exit'),
    path('report/', views.parking_report, name='report'),
    path('logout/', views.user_logout, name='logout'),
]

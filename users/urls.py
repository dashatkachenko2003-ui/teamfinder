from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('list/', views.users_list, name='users_list'),
    path('skills/', views.skills_autocomplete, name='skills_autocomplete'),
    path('<int:pk>/', views.user_detail, name='user_detail'),
    path('<int:pk>/skills/add/', views.skill_add, name='skill_add'),
    path('<int:pk>/skills/<int:skill_pk>/remove/',
         views.skill_remove, name='skill_remove'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('password/change/', views.change_password, name='change_password'),
]

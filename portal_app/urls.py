from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.auth_home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('candidates/', views.candidate_list, name='candidate_list'),
    path('jobs/', views.job_list, name='job_list'),
    path('apply/<int:job_id>/<int:candidate_id>/', views.apply_job, name='apply_job'),
]

from django.urls import path
from . import views

urlpatterns = [
    path("students/me/", views.student_dashboard, name="student_dashboard_me"),
    path("students/<int:user_id>/", views.student_dashboard, name="student_dashboard"),
]

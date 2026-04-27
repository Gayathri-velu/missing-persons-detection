from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("report/", views.report_missing, name="report"),
    path("search/", views.search_person, name="search"),
    path("search-ajax/", views.search_ajax, name="search_ajax"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("search-video/", views.search_video, name="search_video"),
]
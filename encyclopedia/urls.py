from django.urls import path
from . import views

app_name = "wiki"
urlpatterns = [
    path("", views.index, name="index"),
    path("wiki/<str:TITLE>", views.entry, name="entry"),
    path("search", views.search, name="search"),
    path("NewPage", views.NewPage, name ="NewPage"),
    path("wiki/edit/<str:title>",views.editpage, name="editpage"),
    path("randomsearch/", views.randomsearch, name = "randomsearch"),
]

from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("history/", views.history, name="history"),
    path("history/<int:pk>/repeat/", views.repeat_search, name="repeat-search"),
    path("history/<int:pk>/delete/", views.delete_query, name="delete-query"),
]
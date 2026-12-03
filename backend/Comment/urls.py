from django.urls import path

from .views import add_comment_view

app_name = "comments"

urlpatterns = [
    path("add/<slug:slug>/", add_comment_view, name="add"),
]

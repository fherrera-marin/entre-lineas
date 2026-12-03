from django.urls import path

from .views import EditorPanelView, make_review_decision
app_name = "editorial"

urlpatterns = [
    path("editor-panel/", EditorPanelView.as_view(), name="editor-panel"),
    path("make/<slug:slug>/", make_review_decision, name="make"),
]

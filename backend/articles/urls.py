from django.urls import path

from .views import ArticleDetailView, ArticleCreateView, MyArticleListView, ArticleUpdateView, submit_for_review_view, like_article_ajax

app_name = "articles"

urlpatterns = [
    path("detail/<slug:slug>/", ArticleDetailView.as_view(), name="detail"),
    path("create/", ArticleCreateView.as_view(), name="create"),
    path("my-articles/", MyArticleListView.as_view(), name="my-articles"),
    path("update/<slug:slug>/", ArticleUpdateView.as_view(), name="update"),
    path("submit-for-review/<slug:slug>/", submit_for_review_view, name="submit-for-review"),
    path("like/<slug:slug>/ajax/", like_article_ajax, name="like-ajax"),
]

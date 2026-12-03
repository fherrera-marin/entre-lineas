from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from articles.models import Article, Category

from .models import Comment


class AddCommentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.author = User.objects.create_user(username="autor", password="pass1234")
        cls.reader = User.objects.create_user(username="lector", password="pass1234")
        category = Category.objects.create(name="General", slug="general")
        cls.published = Article.objects.create(
            title="Artículo publicado", slug="publicado", body="Texto",
            status=Article.Status.PUBLISHED, author=cls.author, category=category,
        )
        cls.draft = Article.objects.create(
            title="Artículo borrador", slug="borrador", body="Texto",
            status=Article.Status.DRAFT, author=cls.author, category=category,
        )

    def url(self, article):
        return reverse("comments:add", args=[article.slug])

    def test_logged_user_can_comment_published_article(self):
        self.client.login(username="lector", password="pass1234")
        response = self.client.post(self.url(self.published), {"body": "Muy buen artículo"})
        comment = Comment.objects.get()
        self.assertEqual(comment.author, self.reader)
        self.assertEqual(comment.article, self.published)
        self.assertRedirects(
            response, f"{self.published.get_absolute_url()}#comment-{comment.pk}",
            fetch_redirect_response=False,
        )

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.post(self.url(self.published), {"body": "Hola"})
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)
        self.assertFalse(Comment.objects.exists())

    def test_cannot_comment_unpublished_article(self):
        self.client.login(username="autor", password="pass1234")
        response = self.client.post(self.url(self.draft), {"body": "Hola"})
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Comment.objects.exists())

    def test_empty_comment_is_rejected(self):
        self.client.login(username="lector", password="pass1234")
        self.client.post(self.url(self.published), {"body": "   "})
        self.assertFalse(Comment.objects.exists())

    def test_get_not_allowed(self):
        self.client.login(username="lector", password="pass1234")
        response = self.client.get(self.url(self.published))
        self.assertEqual(response.status_code, 405)

    def test_detail_shows_form_only_when_logged_in(self):
        detail = self.published.get_absolute_url()
        self.assertContains(self.client.get(detail), "para dejar un comentario")
        self.client.login(username="lector", password="pass1234")
        self.assertContains(self.client.get(detail), "Publicar comentario")

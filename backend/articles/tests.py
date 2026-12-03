from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Article, Category, Like

User = get_user_model()


def make_article(title, slug, author, category, status=Article.Status.PUBLISHED):
    return Article.objects.create(
        title=title, slug=slug, body="Texto de prueba",
        status=status, author=author, category=category,
    )


class LikeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(username="autor", password="pass1234")
        cls.reader = User.objects.create_user(username="lector", password="pass1234")
        category = Category.objects.create(name="General", slug="general")
        cls.published = make_article("Artículo publicado", "publicado", cls.author, category)
        cls.draft = make_article("Artículo borrador", "borrador", cls.author, category, Article.Status.DRAFT)

    def url(self, article):
        return reverse("articles:like-ajax", args=[article.slug])

    def test_like_and_unlike(self):
        self.client.login(username="lector", password="pass1234")

        response = self.client.post(self.url(self.published))
        self.assertEqual(response.json(), {"liked": True, "likes_count": 1})
        self.assertTrue(Like.objects.filter(article=self.published, user=self.reader).exists())

        response = self.client.post(self.url(self.published))
        self.assertEqual(response.json(), {"liked": False, "likes_count": 0})
        self.assertFalse(Like.objects.exists())

    def test_count_includes_other_users(self):
        Like.objects.create(article=self.published, user=self.author)
        self.client.login(username="lector", password="pass1234")
        response = self.client.post(self.url(self.published))
        self.assertEqual(response.json(), {"liked": True, "likes_count": 2})

    def test_requires_csrf_token(self):
        from django.test import Client
        client = Client(enforce_csrf_checks=True)
        client.login(username="lector", password="pass1234")
        self.assertEqual(client.post(self.url(self.published)).status_code, 403)
        self.assertFalse(Like.objects.exists())

    def test_anonymous_redirected_to_login(self):
        response = self.client.post(self.url(self.published))
        self.assertIn(reverse("accounts:login"), response.url)
        self.assertFalse(Like.objects.exists())

    def test_cannot_like_unpublished(self):
        self.client.login(username="autor", password="pass1234")
        self.assertEqual(self.client.post(self.url(self.draft)).status_code, 404)

    def test_get_not_allowed(self):
        self.client.login(username="lector", password="pass1234")
        self.assertEqual(self.client.get(self.url(self.published)).status_code, 405)

    def test_detail_shows_count_and_state(self):
        Like.objects.create(article=self.published, user=self.author)
        self.client.login(username="lector", password="pass1234")
        response = self.client.get(self.published.get_absolute_url())
        self.assertEqual(response.context["likes_count"], 1)
        self.assertFalse(response.context["user_liked"])

        self.client.post(self.url(self.published))
        response = self.client.get(self.published.get_absolute_url())
        self.assertEqual(response.context["likes_count"], 2)
        self.assertTrue(response.context["user_liked"])
        self.assertContains(response, "like__button--active")
        self.assertContains(response, 'id="like-btn"')
        self.assertContains(response, "js/like.js")

    def test_home_cards_show_likes_count(self):
        Like.objects.create(article=self.published, user=self.reader)
        response = self.client.get(reverse("home"))
        self.assertEqual(response.context["articles"][0].likes_count, 1)


class SearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = User.objects.create_user(username="ana", password="x", first_name="Ana", last_name="Ruiz")
        cls.luis = User.objects.create_user(username="luis", password="x", first_name="Luis", last_name="Gómez")
        cls.ciencia = Category.objects.create(name="Ciencia", slug="ciencia")
        cls.arte = Category.objects.create(name="Arte", slug="arte")
        cls.a1 = make_article("Agujeros negros", "agujeros", cls.ana, cls.ciencia)
        cls.a2 = make_article("Pintura moderna", "pintura", cls.ana, cls.arte)
        cls.a3 = make_article("Células madre", "celulas", cls.luis, cls.ciencia)
        make_article("Borrador oculto", "oculto", cls.ana, cls.ciencia, Article.Status.DRAFT)

    def search(self, **params):
        response = self.client.get(reverse("home"), params)
        return set(a.slug for a in response.context["articles"]), response

    def test_filter_by_category(self):
        found, response = self.search(category="ciencia")
        self.assertEqual(found, {"agujeros", "celulas"})
        self.assertEqual(response.context["current_category"], self.ciencia)

    def test_filter_by_author(self):
        found, response = self.search(author="ana")
        self.assertEqual(found, {"agujeros", "pintura"})
        self.assertEqual(response.context["current_author"], self.ana)

    def test_filter_by_author_and_category(self):
        found, _ = self.search(author="ana", category="arte")
        self.assertEqual(found, {"pintura"})

    def test_text_search_matches_author_name_and_category(self):
        self.assertEqual(self.search(q="gómez")[0], {"celulas"})
        self.assertEqual(self.search(q="arte")[0], {"pintura"})

    def test_unknown_filters_return_nothing(self):
        found, response = self.search(category="no-existe")
        self.assertEqual(found, set())
        self.assertContains(response, "No se encontraron artículos con estos filtros.")

    def test_pagination_keeps_filters(self):
        for i in range(10):
            make_article(f"Ciencia {i}", f"ciencia-{i}", self.luis, self.ciencia)
        _, response = self.search(category="ciencia")
        self.assertContains(response, "?category=ciencia&amp;page=2")

    def test_categories_in_select_only_with_published_articles(self):
        Category.objects.create(name="Vacía", slug="vacia")
        _, response = self.search()
        self.assertEqual(list(response.context["categories"]), [self.arte, self.ciencia])

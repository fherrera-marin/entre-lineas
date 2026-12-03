"""
Puebla la base de datos con datos de prueba coherentes.

Uso:
    python manage.py seed            # añade datos (idempotente por username/slug)
    python manage.py seed --flush    # borra artículos, comentarios, revisiones,
                                     # categorías, tags, portadas y usuarios no-superuser antes
    python manage.py seed --no-covers  # no descarga/genera portadas

Las portadas se descargan de picsum.photos (fotos libres de Unsplash). Si no hay
conexión, se genera una imagen con el degradado de la marca usando Pillow.

Todos los usuarios creados tienen la contraseña: test1234
"""
import io
import random
import shutil
import urllib.request
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from articles.models import Article, Category, Tag
from Comment.models import Comment
from editorial.models import Review

User = get_user_model()
PASSWORD = "test1234"

USERS = [
    # username, first, last, role, is_staff/superuser
    ("admin", "Admin", "Sistema", User.Role.EDITOR, True),
    ("editor1", "Laura", "Gómez", User.Role.EDITOR, False),
    ("editor2", "Andrés", "Restrepo", User.Role.EDITOR, False),
    ("escritor1", "Camila", "Rodríguez", User.Role.WRITER, False),
    ("escritor2", "Santiago", "Martínez", User.Role.WRITER, False),
    ("escritor3", "Valentina", "López", User.Role.WRITER, False),
    ("escritor4", "Mateo", "Hernández", User.Role.WRITER, False),
    ("lector1", "Daniela", "Torres", User.Role.READER, False),
    ("lector2", "Juan", "Ramírez", User.Role.READER, False),
    ("lector3", "Sofía", "Castro", User.Role.READER, False),
    ("lector4", "Nicolás", "Vargas", User.Role.READER, False),
    ("lector5", "Isabella", "Morales", User.Role.READER, False),
]

BIOS = [
    "Apasionada por la tecnología y la escritura. Café en mano, siempre.",
    "Periodista de datos. Me gusta contar historias con números.",
    "Desarrollador backend y lector compulsivo de ciencia ficción.",
    "Escribo sobre ciencia, cultura y todo lo que me genere curiosidad.",
    "Viajero, fotógrafo aficionado y amante de la buena comida.",
    "",
]

CATEGORIES = {
    "Tecnología": "Software, hardware y el futuro digital.",
    "Ciencia": "Descubrimientos, investigación y divulgación.",
    "Cultura": "Libros, cine, música y arte.",
    "Salud": "Bienestar físico y mental.",
    "Economía": "Mercados, finanzas personales y emprendimiento.",
    "Viajes": "Destinos, guías y experiencias.",
}

TAGS = [
    "Python", "Django", "Inteligencia Artificial", "Productividad", "Opinión",
    "Tutorial", "Entrevista", "Investigación", "Medio ambiente", "Startups",
    "Libros", "Cine", "Nutrición", "Colombia", "Latinoamérica", "Guía",
]

TITLES = {
    "Tecnología": [
        "Cómo Django sigue siendo relevante en 2026",
        "Guía práctica para migrar a PostgreSQL",
        "La IA generativa en el día a día del desarrollador",
        "Diez atajos de teclado que cambiarán tu productividad",
        "Por qué deberías escribir tests desde el primer día",
    ],
    "Ciencia": [
        "El telescopio que está reescribiendo la cosmología",
        "Lo que sabemos (y no) sobre el sueño",
        "Microplásticos: un problema más grande de lo que creíamos",
        "La biodiversidad del Chocó explicada en cinco especies",
    ],
    "Cultura": [
        "Cinco novelas latinoamericanas para leer este año",
        "El renacimiento del cine colombiano",
        "Entrevista: la nueva ola de ilustradores independientes",
        "Música en vinilo: nostalgia o mejor sonido",
    ],
    "Salud": [
        "Mitos y verdades sobre el ayuno intermitente",
        "Cómo armar una rutina de ejercicio sostenible",
        "Salud mental en el trabajo remoto",
    ],
    "Economía": [
        "Finanzas personales para principiantes",
        "El ecosistema de startups en Medellín",
        "Inflación explicada sin tecnicismos",
    ],
    "Viajes": [
        "Guía para recorrer el Eje Cafetero en una semana",
        "Mochileando por Sudamérica con poco presupuesto",
        "Los pueblos más bonitos de Boyacá",
    ],
}

PARAGRAPHS = [
    "Durante los últimos años hemos visto cómo este tema pasó de ser un nicho a ocupar titulares en todos los medios. Sin embargo, pocas veces nos detenemos a entender qué hay realmente detrás.",
    "Para empezar, conviene aclarar algunos conceptos básicos. La mayoría de la confusión viene de usar términos parecidos para cosas muy distintas, y eso dificulta cualquier conversación seria.",
    "Hablamos con varios expertos que coincidieron en un punto: no existe una única respuesta correcta. Cada contexto requiere decisiones distintas y es importante evaluarlas con calma.",
    "Los datos disponibles muestran una tendencia clara, aunque todavía hay preguntas abiertas. En particular, el impacto a largo plazo sigue siendo objeto de debate.",
    "En la práctica, lo más recomendable es empezar con pasos pequeños. Medir, ajustar y volver a medir suele dar mejores resultados que intentar cambiarlo todo de una vez.",
    "Un error común es copiar lo que funciona en otros lugares sin adaptarlo. Lo que sirve en una ciudad grande no necesariamente aplica en un entorno más pequeño.",
    "Vale la pena mencionar también las críticas. Hay quienes sostienen que se está exagerando la importancia del fenómeno y que la evidencia aún es limitada.",
    "Al final, la conclusión es sencilla: informarse bien y desconfiar de las soluciones mágicas. El camino suele ser más largo, pero también más sólido.",
]

COMMENTS = [
    "¡Excelente artículo! Muy bien explicado.",
    "No estoy del todo de acuerdo con el tercer punto, pero me hizo pensar.",
    "¿Tienes alguna fuente adicional para profundizar?",
    "Justo lo que estaba buscando, gracias por compartir.",
    "Me gustaría ver una segunda parte sobre este tema.",
    "Muy interesante, lo compartí con mi equipo.",
    "Creo que faltó mencionar el impacto en las regiones.",
    "Lo leí dos veces, muy completo.",
    "Buen enfoque, aunque un poco largo.",
    "Gracias, me aclaró muchas dudas.",
]

FEEDBACK = {
    Review.Decision.APPROVED: [
        "Buen trabajo, listo para publicar.",
        "Texto claro y bien estructurado. Aprobado.",
        "Aprobado. Pequeños ajustes de estilo ya corregidos.",
    ],
    Review.Decision.MODIFICATION_REQUESTED: [
        "Falta citar las fuentes de los datos del segundo párrafo.",
        "El título no refleja bien el contenido, por favor revisarlo.",
        "Reducir la extensión y añadir una conclusión más concreta.",
    ],
    Review.Decision.REJECTED: [
        "El tema no encaja con la línea editorial de la publicación.",
        "El contenido es muy similar a un artículo ya publicado.",
    ],
}

# Distribución de estados para los artículos
STATUS_POOL = (
    [Article.Status.PUBLISHED] * 12
    + [Article.Status.DRAFT] * 3
    + [Article.Status.IN_REVIEW] * 3
    + [Article.Status.MODIFICATION_REQUESTED] * 2
    + [Article.Status.REJECTED] * 1
    + [Article.Status.ARCHIVED] * 1
)


class Command(BaseCommand):
    help = "Genera usuarios, categorías, tags, artículos, comentarios y revisiones de prueba."

    def add_arguments(self, parser):
        parser.add_argument("--flush", action="store_true", help="Borra los datos de prueba antes de generar.")
        parser.add_argument("--seed", type=int, default=42, help="Semilla aleatoria (por defecto 42).")
        parser.add_argument("--no-covers", action="store_true", help="No asigna portadas a los artículos.")

    @transaction.atomic
    def handle(self, *args, **opts):
        rng = random.Random(opts["seed"])
        now = timezone.now()

        if opts["flush"]:
            Comment.objects.all().delete()
            Review.objects.all().delete()
            Article.objects.all().delete()
            Tag.objects.all().delete()
            Category.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
            shutil.rmtree(settings.MEDIA_ROOT / "articles" / "covers", ignore_errors=True)
            self.stdout.write(self.style.WARNING("Datos anteriores eliminados."))

        # --- Usuarios ---
        users = {}
        for username, first, last, role, is_admin in USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults=dict(
                    first_name=first,
                    last_name=last,
                    email=f"{username}@example.com",
                    role=role,
                    bio=rng.choice(BIOS),
                    is_staff=is_admin,
                    is_superuser=is_admin,
                ),
            )
            if created:
                user.set_password(PASSWORD)
                user.save()
            users[username] = user

        writers = [u for u in users.values() if u.role == User.Role.WRITER]
        editors = [u for u in users.values() if u.role == User.Role.EDITOR]
        everyone = list(users.values())

        # --- Categorías y tags ---
        categories = {
            name: Category.objects.get_or_create(
                slug=slugify(name), defaults={"name": name, "description": desc}
            )[0]
            for name, desc in CATEGORIES.items()
        }
        tags = [
            Tag.objects.get_or_create(slug=slugify(name), defaults={"name": name})[0]
            for name in TAGS
        ]

        # --- Artículos ---
        all_titles = [(cat, t) for cat, titles in TITLES.items() for t in titles]
        rng.shuffle(all_titles)
        statuses = STATUS_POOL[:]
        rng.shuffle(statuses)

        n_articles = n_comments = n_reviews = 0
        for (cat_name, title), status in zip(all_titles, statuses):
            slug = slugify(title)
            if Article.objects.filter(slug=slug).exists():
                continue

            created_at = now - timedelta(days=rng.randint(5, 120), hours=rng.randint(0, 23))
            body = "\n\n".join(rng.sample(PARAGRAPHS, rng.randint(4, 7)))
            article = Article.objects.create(
                title=title,
                slug=slug,
                excerpt=body.split(". ")[0][:197] + "...",
                body=body,
                status=status,
                author=rng.choice(writers),
                category=categories[cat_name],
            )
            article.tags.set(rng.sample(tags, rng.randint(1, 4)))
            n_articles += 1

            published_at = None
            if status in (Article.Status.PUBLISHED, Article.Status.ARCHIVED):
                published_at = created_at + timedelta(days=rng.randint(1, 4))

            # auto_now_add/auto_now ignoran valores en create(): se fijan con update()
            Article.objects.filter(pk=article.pk).update(
                created_at=created_at,
                updated_at=published_at or created_at,
                published_at=published_at,
            )

            # --- Revisiones coherentes con el estado ---
            review_chain = {
                Article.Status.PUBLISHED: rng.choice([
                    [Review.Decision.APPROVED],
                    [Review.Decision.MODIFICATION_REQUESTED, Review.Decision.APPROVED],
                ]),
                Article.Status.ARCHIVED: [Review.Decision.APPROVED],
                Article.Status.MODIFICATION_REQUESTED: [Review.Decision.MODIFICATION_REQUESTED],
                Article.Status.REJECTED: [Review.Decision.REJECTED],
                Article.Status.IN_REVIEW: rng.choice([[], [Review.Decision.MODIFICATION_REQUESTED]]),
                Article.Status.DRAFT: [],
            }[status]

            for i, decision in enumerate(review_chain):
                review = Review.objects.create(
                    article=article,
                    reviewer=rng.choice(editors),
                    decision=decision,
                    feedback=rng.choice(FEEDBACK[decision]),
                )
                Review.objects.filter(pk=review.pk).update(
                    created_at=created_at + timedelta(hours=12 * (i + 1))
                )
                n_reviews += 1

            # --- Comentarios solo en publicados ---
            if status == Article.Status.PUBLISHED:
                for _ in range(rng.randint(0, 6)):
                    c_date = published_at + timedelta(hours=rng.randint(1, 24 * 30))
                    if c_date > now:
                        c_date = now
                    comment = Comment.objects.create(
                        article=article,
                        author=rng.choice(everyone),
                        body=rng.choice(COMMENTS),
                    )
                    Comment.objects.filter(pk=comment.pk).update(created_at=c_date, updated_at=c_date)
                    n_comments += 1

        n_covers = 0 if opts["no_covers"] else self._add_covers()

        self.stdout.write(self.style.SUCCESS(
            f"Listo: {len(users)} usuarios, {len(categories)} categorías, {len(tags)} tags, "
            f"{n_articles} artículos, {n_reviews} revisiones, {n_comments} comentarios, {n_covers} portadas."
        ))
        self.stdout.write(f"Contraseña de todos los usuarios: {PASSWORD}")

    # --- Portadas ---------------------------------------------------------

    COVER_SIZE = (1200, 675)  # 16:9, igual que .article-card__cover

    def _add_covers(self):
        """Asigna portada a los artículos que no tienen. Deja ~1 de cada 8 sin
        portada (de forma determinista por slug) para probar ese caso en la UI."""
        count = 0
        for article in Article.objects.filter(cover=""):
            if random.Random(article.slug).random() < 0.125:
                continue
            data = self._download_cover(article.slug) or self._generate_cover(article.slug)
            article.cover.save(f"{article.slug}.jpg", ContentFile(data), save=False)
            # update() para no tocar updated_at
            Article.objects.filter(pk=article.pk).update(cover=article.cover.name)
            count += 1
            self.stdout.write(f"  portada: {article.slug}")
        return count

    def _download_cover(self, slug):
        w, h = self.COVER_SIZE
        url = f"https://picsum.photos/seed/{slug}/{w}/{h}.jpg"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "seed-script"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                return resp.read()
        except OSError as exc:
            self.stdout.write(self.style.WARNING(f"  sin conexión para {slug} ({exc}); se genera localmente"))
            return None

    def _generate_cover(self, slug):
        from PIL import Image, ImageDraw

        rng = random.Random(slug)
        w, h = self.COVER_SIZE
        palette = [(0x55, 0x27, 0xEE), (0x8B, 0x5C, 0xF6), (0x0B, 0x12, 0x36), (0xA3, 0xAB, 0xCB)]
        c1, c2 = rng.sample(palette, 2)

        img = Image.new("RGB", (w, h))
        draw = ImageDraw.Draw(img)
        for x in range(w):
            t = x / (w - 1)
            draw.line([(x, 0), (x, h)], fill=tuple(round(a + (b - a) * t) for a, b in zip(c1, c2)))
        # Círculos translúcidos para que no todas se vean iguales
        overlay = Image.new("RGBA", (w, h))
        odraw = ImageDraw.Draw(overlay)
        for _ in range(4):
            r = rng.randint(120, 380)
            cx, cy = rng.randint(0, w), rng.randint(0, h)
            odraw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, rng.randint(15, 45)))
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=85)
        return buf.getvalue()

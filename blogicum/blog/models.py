from django.conf import settings
from django.db import models
from core.models import PublishedAndCreatedAt
from core.constants import FIELDS_MAX_LENGTH, STR_LENGTH

class Category(PublishedAndCreatedAt):
    title = models.CharField("Заголовок", max_length=FIELDS_MAX_LENGTH)
    description = models.TextField("Описание")
    slug = models.SlugField("Идентификатор", unique=True,
        help_text="Идентификатор страницы для URL.")

    class Meta(PublishedAndCreatedAt.Meta):
        verbose_name = "категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.title[:STR_LENGTH]

class Location(PublishedAndCreatedAt):
    name = models.CharField("Название места", max_length=FIELDS_MAX_LENGTH)

    class Meta(PublishedAndCreatedAt.Meta):
        verbose_name = "местоположение"
        verbose_name_plural = "Местоположения"

    def __str__(self):
        return self.name[:STR_LENGTH]

class Post(PublishedAndCreatedAt):
    title = models.CharField("Заголовок", max_length=FIELDS_MAX_LENGTH)
    text = models.TextField("Текст")
    pub_date = models.DateTimeField("Дата и время публикации",
        help_text="Если установить дату и время в будущем — можно делать отложенные публикации.")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        verbose_name="Автор публикации", related_name="posts")
    location = models.ForeignKey(Location, blank=True, null=True,
        on_delete=models.SET_NULL, verbose_name="Местоположение", related_name="posts")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True,
        verbose_name="Категория", related_name="posts")
    image = models.ImageField("Изображение", upload_to="posts/", blank=True)

    class Meta:
        default_related_name = "posts"
        verbose_name = "публикация"
        verbose_name_plural = "Публикации"
        ordering = ("-pub_date",)

    def __str__(self):
        return self.title[:STR_LENGTH]

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE,
        verbose_name="Публикация", related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        verbose_name="Автор", related_name="comments")
    text = models.TextField("Текст комментария")
    created_at = models.DateTimeField("Добавлено", auto_now_add=True)

    class Meta:
        ordering = ("created_at",)
        verbose_name = "комментарий"
        verbose_name_plural = "Комментарии"

    def __str__(self):
        return self.text[:STR_LENGTH]

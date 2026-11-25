from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Post, Category


class PostSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8
    protocol = "https"

    def items(self):
        return Post.objects.filter(status='published')  # adjust to your model

    def lastmod(self, obj):
        return obj.updated_at  # adjust field name

    def location(self, obj):
        return reverse('blog:detail', kwargs={'slug': obj.slug})


class CategorySitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.6
    protocol = "https"

    def items(self):
        return Category.objects.all()

    def location(self, obj):
        return reverse('blog:category', kwargs={'slug': obj.slug})
from django.db import models
from django.urls import reverse

class Style(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Название стиля")
    description = models.TextField(blank=True, verbose_name="Описание")
    era = models.CharField(max_length=100, blank=True, verbose_name="Эпоха")

    class Meta:
        verbose_name = "Стиль"
        verbose_name_plural = "Стили"
        ordering = ['name']

    def __str__(self):
        return self.name


class Architect(models.Model):
    name = models.CharField(max_length=150, verbose_name="Имя архитектора")
    birth_year = models.IntegerField(null=True, blank=True, verbose_name="Год рождения")
    style = models.ForeignKey(
        Style, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name="Стиль"
    )

    class Meta:
        verbose_name = "Архитектор"
        verbose_name_plural = "Архитекторы"
        ordering = ['name']

    def __str__(self):
        return self.name


class Building(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название здания")
    location = models.CharField(max_length=200, blank=True, verbose_name="Местоположение")
    year = models.IntegerField(null=True, blank=True, verbose_name="Год постройки")
    architect = models.ForeignKey(
        Architect, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name="Архитектор"
    )
    style = models.ForeignKey(
        Style, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name="Стиль"
    )

    class Meta:
        verbose_name = "Здание"
        verbose_name_plural = "Здания"
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('architecture_app:building_detail', args=[str(self.id)])
from django.db import models


class City(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название города")

    def __str__(self):
        return self.name


class WeatherQuery(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, verbose_name="Город")
    temperature = models.FloatField(verbose_name="Температура")
    description = models.CharField(max_length=200, verbose_name="Описание")
    humidity = models.IntegerField(verbose_name="Влажность")
    wind_speed = models.FloatField(verbose_name="Скорость ветра")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Дата и время запроса")

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.city.name}: {self.temperature}°C"
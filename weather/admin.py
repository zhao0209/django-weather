from django.contrib import admin
from .models import City, WeatherQuery

admin.site.register(City)
admin.site.register(WeatherQuery)
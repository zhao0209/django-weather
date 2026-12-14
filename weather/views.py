import requests
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from .models import City, WeatherQuery


def index(request):
    weather_data = None
    error = None
    city_name = request.POST.get("city") or request.GET.get("city")

    if city_name:
        city_name = city_name.strip()
        api_key = getattr(settings, "OPENWEATHER_API_KEY", "")

        try:
            if api_key and api_key != "your_api_key_here":
                url = "https://api.openweathermap.org/data/2.5/weather"
                params = {
                    "q": city_name,
                    "appid": api_key,
                    "units": "metric",
                    "lang": "ru",
                }
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()

                weather_data = {
                    "city": city_name,
                    "temperature": data["main"]["temp"],
                    "description": data["weather"][0]["description"],
                    "humidity": data["main"]["humidity"],
                    "wind_speed": data["wind"]["speed"],
                }
            else:
                weather_data = {
                    "city": city_name,
                    "temperature": 15.0,
                    "description": "ясно (демо-данные)",
                    "humidity": 60,
                    "wind_speed": 3.5,
                }

            city_obj, _ = City.objects.get_or_create(name=city_name)
            WeatherQuery.objects.create(
                city=city_obj,
                temperature=weather_data["temperature"],
                description=weather_data["description"],
                humidity=weather_data["humidity"],
                wind_speed=weather_data["wind_speed"],
            )

        except requests.RequestException:
            error = "Не удалось получить данные о погоде. Проверьте название города."
        except (KeyError, IndexError):
            error = "Ошибка в ответе API."

    return render(request, "weather/index.html", {
        "weather_data": weather_data,
        "error": error,
    })


def history(request):
    queries = WeatherQuery.objects.select_related("city").all()
    return render(request, "weather/history.html", {"queries": queries})


def repeat_search(request, pk):
    query = get_object_or_404(WeatherQuery, pk=pk)
    return redirect(f"/?city={query.city.name}")


def delete_query(request, pk):
    query = get_object_or_404(WeatherQuery, pk=pk)
    if request.method == "POST":
        query.delete()
        return redirect("history")
    return render(request, "weather/confirm_delete.html", {"query": query})
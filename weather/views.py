import requests
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404

# 引入登录限制与权限限制装饰器
from django.contrib.auth.decorators import login_required, permission_required

from .models import City, WeatherQuery


# ==========================================
# 1. 首页：搜索天气并保存查询记录
# 限制：必须登录
# ==========================================
@login_required
def index(request):
    weather_data = None
    error = None
    city_name = request.POST.get("city") or request.GET.get("city")

    if city_name:
        city_name = city_name.strip()
        api_key = getattr(settings, "OPENWEATHER_API_KEY", "")

        try:
            # 如果配置了真实 API Key，则调用 OpenWeatherMap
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
                # 未配置真实 Key 时使用演示数据，保证程序能运行
                weather_data = {
                    "city": city_name,
                    "temperature": 15.0,
                    "description": "ясно (демо-данные)",
                    "humidity": 60,
                    "wind_speed": 3.5,
                }

            # 保存城市和查询记录到数据库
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


# ==========================================
# 2. 历史记录页
# 限制：必须登录
# ==========================================
@login_required
def history(request):
    queries = WeatherQuery.objects.select_related("city").all()
    return render(request, "weather/history.html", {"queries": queries})


# ==========================================
# 3. 从历史记录点击城市名重新搜索
# 限制：必须登录
# ==========================================
@login_required
def repeat_search(request, pk):
    query = get_object_or_404(WeatherQuery, pk=pk)
    return redirect(f"/?city={query.city.name}")


# ==========================================
# 4. 删除历史记录
# 限制：必须登录 + 拥有删除 WeatherQuery 的权限
# raise_exception=True：无权限直接返回 403 Forbidden
# ==========================================
@login_required
@permission_required("weather.delete_weatherquery", raise_exception=True)
def delete_query(request, pk):
    query = get_object_or_404(WeatherQuery, pk=pk)
    if request.method == "POST":
        query.delete()
        return redirect("history")
    return render(request, "weather/confirm_delete.html", {"query": query})
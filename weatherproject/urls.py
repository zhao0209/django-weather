from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    # 登录、登出路由 (/accounts/login/, /accounts/logout/)
    path("accounts/", include("django.contrib.auth.urls")),
    # 天气应用路由
    path("", include("weather.urls")),
]
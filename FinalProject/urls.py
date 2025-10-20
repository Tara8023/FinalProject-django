# FinalProject/urls.py  (نسخه پیشنهادی نهایی)
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core import views as core_views

urlpatterns = [
    path("admin/", admin.site.urls),

    path("", core_views.home, name="home"),

    # ثبت‌نام
    path("accounts/signup/", core_views.signup, name="signup"),
    # ورود/خروج + تمپلیت‌های registration/
    path("accounts/", include("django.contrib.auth.urls")),

    # پروفایل
    path("profile/", core_views.profile, name="profile"),

    # آدرس‌های اپ core با فضای نام
    path("", include(("core.urls", "core"), namespace="core")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

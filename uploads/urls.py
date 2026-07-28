from django.urls import re_path
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static

from uploads.core import views


urlpatterns = [
    re_path(r'^$', views.simple_upload, name='home'),
    re_path(r'^readthedocs', views.readthedocs, name='readthedocs'),
    re_path(r'^uploads/simple/$', views.simple_upload, name='simple_upload'),
    re_path(r'^admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

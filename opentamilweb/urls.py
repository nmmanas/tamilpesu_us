"""opentamilweb URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/1.10/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  url(r'^$', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  url(r'^$', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.conf.urls import url, include
    2. Add a URL to urlpatterns:  url(r'^blog/', include('blog.urls'))
"""
from django.urls import include, path, re_path
from django.contrib import admin
from django.conf.urls.i18n import i18n_patterns
from django.utils.translation import gettext_lazy as _
from django.conf.urls.static import static
from django.conf import settings

import sys

if sys.version.find("2.6") >= 0:
    urlpatterns = [
        path("", include("opentamilapp.urls")),
        path("vennila/",include("vennila.urls"))
    ]
else:
    urlpatterns = [
        path("i18n/", include("django.conf.urls.i18n")),
    ]
    urlpatterns += i18n_patterns(
        # url(r'^admin/', admin.site.urls),
        re_path(_(r""), include("opentamilapp.urls")),
    )
    urlpatterns += i18n_patterns(
        re_path(_(r"vennila/"), include("vennila.urls")),
    )

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Generated TTS audio (views.tts_output_path). Before the static files, these
# were written into the app's static dir; the URLs stay /static/<name>.mp3.
from django.views.static import serve
urlpatterns += [
    re_path(r"^static/(?P<path>(?:audio|audio_kural|calculator_audio)_\d+\.mp3)$",
            serve, {"document_root": settings.TTS_AUDIO_DIR}, name="tts_audio"),
]

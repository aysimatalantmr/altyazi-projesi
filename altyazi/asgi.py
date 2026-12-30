"""ASGI giriş noktası: HTTP + WebSocket (Django Channels)."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "altyazi.settings")
django_asgi_app = get_asgi_application()

from channels.auth import AuthMiddlewareStack  # noqa: E402
from channels.routing import ProtocolTypeRouter, URLRouter  # noqa: E402
from channels.security.websocket import AllowedHostsOriginValidator  # noqa: E402
from django.contrib.staticfiles.handlers import ASGIStaticFilesHandler  # noqa: E402

from asr import warmup  # noqa: E402
from lectures.routing import websocket_urlpatterns  # noqa: E402

application = ProtocolTypeRouter(
    {
        # runserver CSS/JS'i kendisi sunar, daphne sunmaz; bu sarmalayıcı ikisinde de çalışmasını sağlar.
        # Yoğun kullanımda /static/ yolunu Caddy/nginx sunmalı.
        "http": ASGIStaticFilesHandler(django_asgi_app),
        "websocket": AllowedHostsOriginValidator(AuthMiddlewareStack(URLRouter(websocket_urlpatterns))),
    }
)

# Ders başladığında beklememek için modelleri arka planda şimdiden yükle
warmup.start()

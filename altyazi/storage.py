"""CSS/JS adreslerine dosyanın değişme zamanını ekler (app.css?v=...).

Sunucu önbellek süresi bildirmediğinden tarayıcı, güncellemeden sonra eski dosyayı
kullanabiliyordu; adres değişince yenisini almak zorunda kalır.
"""
import os

from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import StaticFilesStorage


class VersionedStaticFilesStorage(StaticFilesStorage):
    def url(self, name):
        url = super().url(name)
        path = finders.find(name) if name else None
        if not path or not os.path.isfile(path):
            return url
        return f"{url}?v={int(os.path.getmtime(path))}"

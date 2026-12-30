"""glossary/gorseller/*.png şemalarını, görseli boş olan terimlere ekler.

Güvenle tekrar çalıştırılabilir: görseli olan terimlere dokunmaz.
"""
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from glossary.gorseller.ciz import dosya_adi
from glossary.models import Term

FOLDER = Path(__file__).resolve().parents[2] / "gorseller"


class Command(BaseCommand):
    help = "Hazır terim şemalarını görseli boş olan terimlere ekler (var olanları değiştirmez)."

    def handle(self, *args, **options):
        added, missing = 0, []
        for term in Term.objects.filter(image=""):
            path = FOLDER / dosya_adi(term.term)
            if not path.exists():
                missing.append(term.term)
                continue
            with path.open("rb") as f:
                term.image.save(path.name, File(f), save=False)
            term.save(update_fields=["image", "updated_at"])
            added += 1
        self.stdout.write(f"{added} terime görsel eklendi.")
        if missing:
            self.stdout.write("Hazır görseli olmayanlar: " + ", ".join(missing))

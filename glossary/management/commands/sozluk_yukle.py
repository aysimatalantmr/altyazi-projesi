"""glossary/sozlukler/*.json dosyalarındaki alan ve terimleri ekler.

Güvenle tekrar çalıştırılabilir: var olan terimlere (düzenlenmiş tanım, görsel, TİD videosu) dokunmaz.
"""
import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from glossary.matcher import tr_lower
from glossary.models import Domain, Term, validate_aliases

FOLDER = Path(__file__).resolve().parents[2] / "sozlukler"


class Command(BaseCommand):
    help = "Hazır sözlüklerdeki eksik alan ve terimleri ekler (var olanları değiştirmez)."

    @transaction.atomic
    def handle(self, *args, **options):
        for path in sorted(FOLDER.glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            info = data["alan"]
            domain, _ = Domain.objects.get_or_create(slug=info["slug"], defaults=info)
            existing = {tr_lower(t) for t in domain.terms.values_list("term", flat=True)}
            added = 0
            # Dosyadaki sıra önem sırasıdır; Whisper ipucu listesi de bu sırayı izler
            for term, aliases, definition in data["terimler"]:
                if tr_lower(term) in existing:
                    continue
                validate_aliases(aliases)
                Term.objects.create(domain=domain, term=term, aliases=aliases, simple_definition=definition)
                existing.add(tr_lower(term))
                added += 1
            self.stdout.write(f"{domain.name}: {added} terim eklendi, toplam {domain.terms.count()}")

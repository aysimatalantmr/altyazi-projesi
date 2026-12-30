import io
import tempfile

from django.core.management import call_command
from django.test import TestCase, override_settings

from .models import Term


class GorselYukleTests(TestCase):
    def test_fills_only_empty_images(self):
        with tempfile.TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media):
            call_command("loaddata", "bilgisayar_muhendisligi", verbosity=0)
            call_command("sozluk_yukle", verbosity=0, stdout=io.StringIO())
            Term.objects.filter(term="algoritma", domain__slug="bilgisayar-muhendisligi").update(image="terms/ozel.png")
            call_command("gorsel_yukle", stdout=io.StringIO())
            self.assertFalse(Term.objects.filter(image="").exists())
            self.assertEqual(Term.objects.get(term="algoritma", domain__slug="bilgisayar-muhendisligi").image.name, "terms/ozel.png")

from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .matcher import SUFFIX_RE, correct_spelling, find_terms, build_patterns, match_domain_terms, tokenize, tr_lower
from .models import Domain, Term
from .video import video_embed


class TurkishTextTests(TestCase):
    def test_tr_lower(self):
        self.assertEqual(tr_lower("IŞIK İĞNE"), "ışık iğne")
        self.assertEqual(tr_lower("Kâğıt"), "kağıt")

    def test_tokenize_keeps_offsets_and_apostrophes(self):
        text = "Linux'un çekirdeği, CPU."
        toks = tokenize(text)
        self.assertEqual([t.norm for t in toks], ["linuxun", "çekirdeği", "cpu"])
        self.assertEqual(text[toks[0].start : toks[0].end], "Linux'un")

    def test_suffix_regex(self):
        for ok in ["nın", "lar", "ları", "da", "ndan", "taki", "e", "yla", "dır", "lerinde"]:
            self.assertTrue(SUFFIX_RE.fullmatch(ok), ok)
        for bad in ["k", "mek", "sel", "n"]:
            self.assertIsNone(SUFFIX_RE.fullmatch(bad), bad)


class MatcherTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("loaddata", "bilgisayar_muhendisligi", verbosity=0)
        cls.domain = Domain.objects.get(slug="bilgisayar-muhendisligi")

    def found(self, text):
        ids = match_domain_terms(text, self.domain.pk).term_ids
        names = dict(Term.objects.filter(pk__in=ids).values_list("pk", "term"))
        return [names[i] for i in ids]

    def test_inflected_forms(self):
        cases = {
            "Algoritmanın adımlarını yazalım.": ["algoritma"],
            "Yığına eleman ekleyip kuyruktaki elemanı çıkarıyoruz.": ["yığın", "kuyruk"],
            "Derleyicinin ürettiği kodu işlemcide çalıştırırız.": ["derleyici", "işlemci"],
            "Veriler önbelleğe alınır.": ["önbellek"],
            "Kuyruğa ekle, yığından çıkar.": ["kuyruk", "yığın"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(self.found(text), expected)

    def test_multiword_terms_and_compound_suffixes(self):
        self.assertEqual(self.found("Bugün ikili arama ağaçlarında ekleme yapacağız."), ["ikili arama ağacı"])
        self.assertEqual(self.found("İş parçacıkları arasında kilitlenme olur."), ["iş parçacığı", "kilitlenme"])
        self.assertEqual(self.found("Hash tablosunda çakışma olabilir."), ["hash tablosu"])
        self.assertEqual(self.found("zaman karmaşıklığını hesaplayalım"), ["zaman karmaşıklığı"])
        self.assertEqual(self.found("yapay sinir ağları"), ["yapay sinir ağı"])

    def test_longest_match_wins(self):
        # "ikili arama ağacı" içindeki "ikili arama" ayrıca sayılmamalı
        self.assertEqual(self.found("ikili arama ağacı"), ["ikili arama ağacı"])
        self.assertEqual(self.found("sanal bellek"), ["sanal bellek"])

    def test_aliases(self):
        self.assertEqual(self.found("Buna İngilizcede deadlock denir."), ["kilitlenme"])
        self.assertEqual(self.found("Stack ve queue yapıları"), ["yığın", "kuyruk"])

    def test_fuzzy_misrecognition(self):
        self.assertEqual(self.found("Algoritimanın karmaşıklığı"), ["algoritma"])

    def test_no_false_positives(self):
        self.assertEqual(self.found("Dizin yapısını inceleyelim."), [])
        self.assertEqual(self.found("Bugün ekleme işlemini göreceğiz."), [])
        self.assertEqual(self.found("Ekleme işlemi yapıyoruz."), [])
        self.assertEqual(self.found("Çocuklar oyuncakları yığdı."), [])

    def test_spans_point_to_original_text(self):
        text = "İkili arama ağacında arama yapalım."
        result = match_domain_terms(text, self.domain.pk)
        self.assertEqual([text[a:b] for a, b, _ in result.spans], ["İkili arama ağacında"])

    def test_index_invalidated_on_term_change(self):
        self.assertEqual(self.found("Bir trie kullanalım."), [])
        Term.objects.create(domain=self.domain, term="trie", aliases=["önek ağacı"], simple_definition="…")
        self.assertEqual(self.found("Bir trie kullanalım."), ["trie"])

    def test_build_patterns_standalone(self):
        term = Term(pk=999, domain=self.domain, term="graf", aliases=["çizge"])
        patterns = build_patterns([term])
        self.assertEqual(find_terms("Çizgelerde en kısa yol", patterns).term_ids, [999])


class BundledGlossaryTests(TestCase):
    """glossary/sozlukler/ altındaki hazır sözlükler."""

    @classmethod
    def setUpTestData(cls):
        call_command("loaddata", "bilgisayar_muhendisligi", verbosity=0)
        call_command("sozluk_yukle", stdout=StringIO())

    def names(self, slug, text):
        domain = Domain.objects.get(slug=slug)
        ids = match_domain_terms(text, domain.pk).term_ids
        by_id = Term.objects.in_bulk(ids)
        return [by_id[i].term for i in ids]

    def test_loading_again_keeps_edits_and_adds_nothing(self):
        term = Term.objects.get(domain__slug="yazilim-muhendisligi", term="sprint")
        term.simple_definition = "Elle düzenlendi"
        term.save()
        before = Term.objects.count()
        call_command("sozluk_yukle", stdout=StringIO())
        self.assertEqual(Term.objects.count(), before)
        term.refresh_from_db()
        self.assertEqual(term.simple_definition, "Elle düzenlendi")

    def test_every_name_finds_its_own_term(self):
        for domain in Domain.objects.all():
            for term in domain.terms.all():
                for name in term.all_names():
                    with self.subTest(domain=domain.slug, name=name):
                        self.assertEqual(self.names(domain.slug, f"Şimdi {name} konusuna geçelim."), [term.term])

    def test_inflected_software_terms(self):
        cases = {
            "Gereksinimleri paydaşlarla konuşuruz.": ["gereksinim", "paydaş"],
            "Her sprintin sonunda kullanıcı hikâyelerini gözden geçiririz.": ["sprint", "kullanıcı hikâyesi"],
            "Birim testlerini yazıp kod incelemesine göndeririz.": ["birim testi", "kod incelemesi"],
            "Tasarım desenlerinin amacı nedir?": ["tasarım deseni"],
            "İşlevsel olmayan gereksinimler önemlidir.": ["işlevsel olmayan gereksinim"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(self.names("yazilim-muhendisligi", text), expected)

    def test_everyday_sentences_open_no_card(self):
        sentences = [
            "Arkadaşlar ders bitti, eve gittiler.",
            "Sınıfta herkes yerine otursun, kapıyı kapatalım.",
            "Bu konuyu geçen hafta anlatmıştım, tekrar edelim.",
            "Sorusu olan var mı, yoksa devam edeyim mi?",
            "Kitabın ikinci bölümünü okuyup gelin.",
            "Bugün hava çok güzel, kısa bir ara verelim.",
            "Sınav haftaya salı günü saat onda yapılacak.",
            "Ödevlerinizi sisteme yüklemeyi unutmayın.",
            "Bunu günlük hayattan bir örnekle açıklayayım.",
            "Tahtadaki şekle bakın, burada üç tane kutu var.",
            "Projeyi grup hâlinde yapacaksınız, dört kişi olun.",
            "Yazdığınız kodu çalıştırıp sonucu bana gösterin.",
        ]
        for slug in ("bilgisayar-muhendisligi", "yazilim-muhendisligi"):
            for text in sentences:
                with self.subTest(domain=slug, text=text):
                    self.assertEqual(self.names(slug, text), [])


class SpokenEnglishTests(TestCase):
    """İngilizce terimin okunuşu, listeye elle yazılmadan yakalanmalı."""

    def ids(self, term, text):
        return find_terms(text, build_patterns([Term(pk=1, term=term, aliases=[])])).term_ids

    def test_spoken_forms(self):
        cases = {
            "stack": ["Boş bir stek var", "steck içerisinden okuyalım", "Bunu stekin üstüne koy"],
            "server": ["sörvıra istek atar"],
            "compiler": ["kompaylır hata verdi"],
            "router": ["rutır paketi iletir"],
            "deep learning": ["dip lörning ile çözeriz"],
            "API": ["eypiay çağrısı"],
        }
        for term, texts in cases.items():
            for text in texts:
                with self.subTest(term=term, text=text):
                    self.assertEqual(self.ids(term, text), [1])

    def test_spelling_is_corrected_and_spans_follow(self):
        terms = [Term(pk=1, term="yığın", aliases=["stack"]), Term(pk=2, term="derin öğrenme", aliases=["deep learning"])]
        text = "Stekin üstüne koy, steckten oku, yığını dip lörning ile anlat, algoritimanın"
        fixed, spans = correct_spelling(text, find_terms(text, build_patterns(terms)))
        self.assertEqual(
            fixed, "Stack'in üstüne koy, stack'ten oku, yığını deep learning ile anlat, algoritimanın"
        )
        self.assertEqual([fixed[a:b] for a, b, _ in spans], ["Stack'in", "stack'ten", "yığını", "deep learning"])

    def test_card_title_shows_english_name(self):
        self.assertEqual(Term(term="yığın", aliases=["yığıt", "stack"]).to_card()["foreign"], "stack")
        self.assertEqual(Term(term="API", aliases=["api"]).to_card()["foreign"], "")

    def test_turkish_words_are_not_taken_as_english(self):
        # "kuyu" queue'nun, "kaş" cache'in okunuşuna benzer ama Türkçe kelimedir
        for term, text in [
            ("queue", "Kuyu çok derin"),
            ("cache", "Kaş ve göz"),
            ("stack", "İstek geldi, sitede sattık"),
            ("loop", "Lüferi pişirdik"),
        ]:
            with self.subTest(term=term):
                self.assertEqual(self.ids(term, text), [])


class VideoEmbedTests(TestCase):
    def test_youtube_variants(self):
        for url in [
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtu.be/dQw4w9WgXcQ",
            "https://www.youtube.com/shorts/dQw4w9WgXcQ",
        ]:
            self.assertEqual(video_embed(url)["src"], "https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ")

    def test_file_and_empty(self):
        self.assertEqual(video_embed("https://ornek.edu.tr/tid/algoritma.mp4")["kind"], "file")
        self.assertIsNone(video_embed(""))
        self.assertIsNone(video_embed("javascript:alert(1)"))

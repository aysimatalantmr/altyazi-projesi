"""Terim şemalarını çizer: python glossary/gorseller/ciz.py [terim ...]

Her terim için bu klasöre bir PNG yazar. Çizim alanı 640x400 birimdir; B/O/T koordinatları
şeklin ortasını verir. Kartlar dar olduğundan yazılar kısa ve büyük tutulur.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FOLDER = Path(__file__).resolve().parent
S = 3  # büyük çizip küçültünce kenarlar yumuşar
OUT = (960, 600)
INK, TEAL, MINT, RED, PINK, GRAY, MID, GOLD, WHITE = (
    "#12282b", "#00686a", "#c9f0ec", "#c0233a", "#fbdde0", "#e4ecec", "#667c7f", "#ffd873", "#ffffff",
)
_tr = str.maketrans("çğıöşüâîû", "cgiosuaiu")
d = None  # etkin çizim


def dosya_adi(term):
    text = term.replace("İ", "i").replace("I", "ı" if not term.isupper() else "i").lower().translate(_tr)
    return "".join(c if c.isalnum() and c.isascii() else "_" for c in text) + ".png"


def font(size):
    for name in ("seguisb.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"):
        try:
            return ImageFont.truetype(name, int(size * S))
        except OSError:
            pass
    raise SystemExit("Uygun yazı tipi bulunamadı")


def k(*v):
    return [x * S for x in v]


def T(x, y, text, size=28, color=INK, w=None):
    f = font(size)
    while w and size > 14 and max(d.textlength(t, font=f) for t in text.split("\n")) > w * S:
        size -= 1
        f = font(size)
    d.multiline_text(k(x, y), text, font=f, fill=color, anchor="mm", align="center", spacing=4 * S)


def B(x, y, w, h, text="", fill=MINT, line=TEAL, size=28, color=INK, r=10, lw=3):
    d.rounded_rectangle(k(x - w / 2, y - h / 2, x + w / 2, y + h / 2), r * S, fill, line, lw * S)
    if text:
        T(x, y, text, size, color, w - 12)


def O(x, y, r, text="", fill=MINT, line=TEAL, size=28, color=INK):
    d.ellipse(k(x - r, y - r, x + r, y + r), fill, line, 3 * S)
    if text:
        T(x, y, text, size, color, r * 1.8)


def L(*p, color=INK, w=4):
    d.line(k(*p), color, round(w * S), joint="curve")


def P(*p, fill=TEAL):
    d.polygon(k(*p), fill)


def head(x, y, a, color=INK, n=15):
    P(x, y, x - n * math.cos(a - 0.5), y - n * math.sin(a - 0.5), x - n * math.cos(a + 0.5), y - n * math.sin(a + 0.5), fill=color)


def A(*p, color=INK, w=4):
    x1, y1, x2, y2 = p[-4:]
    a = math.atan2(y2 - y1, x2 - x1)
    L(*p[:-2], x2 - 9 * math.cos(a), y2 - 9 * math.sin(a), color=color, w=w)
    head(x2, y2, a, color)


def dash(x1, y1, x2, y2, color=MID, w=3):
    n = max(1, int(math.dist((x1, y1), (x2, y2)) // 14))
    for i in range(n):
        a, b = i / n, (i + 0.55) / n
        L(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a, x1 + (x2 - x1) * b, y1 + (y2 - y1) * b, color=color, w=w)


def arc(x, y, r, a0, a1, color=INK, w=4):
    """a0'dan a1'e saat yönünde ok (0 = sağ, 90 = aşağı)."""
    d.arc(k(x - r, y - r, x + r, y + r), a0, a1 - 6, color, w * S)
    t = math.radians(a1)
    head(x + (r - w / 2) * math.cos(t), y + (r - w / 2) * math.sin(t), t + math.pi / 2 - 0.15, color)


def ok(x, y, s=20, color=TEAL):
    L(x - s, y, x - s * 0.3, y + s * 0.7, x + s, y - s * 0.8, color=color, w=7)


def no(x, y, s=16, color=RED):
    L(x - s, y - s, x + s, y + s, color=color, w=7)
    L(x - s, y + s, x + s, y - s, color=color, w=7)


def cells(x, y, vals, w=70, h=66, hi=(), fill=MINT, hifill=GOLD, size=30):
    for i, v in enumerate(vals):
        B(x + (i - (len(vals) - 1) / 2) * w, y, w, h, str(v), hifill if i in hi else fill, r=2, size=size)


def kisi(x, y, s=1.0, color=TEAL):
    d.ellipse(k(x - 17 * s, y - 45 * s, x + 17 * s, y - 11 * s), color)
    d.pieslice(k(x - 32 * s, y - 5 * s, x + 32 * s, y + 65 * s), 180, 360, color)


def ekran(x, y, w=150, h=100, text="", fill=WHITE, size=26):
    B(x, y, w, h, text, fill, INK, size, r=8, lw=5)
    P(x - w * 0.62, y + h / 2 + 16, x + w * 0.62, y + h / 2 + 16, x + w * 0.5, y + h / 2 + 2, x - w * 0.5, y + h / 2 + 2, fill=INK)


def sunucu(x, y, w=110, h=140):
    for i in range(3):
        yy = y + (i - 1) * h / 3
        B(x, yy, w, h / 3 - 6, fill=MINT, r=6)
        O(x + w / 2 - 18, yy, 5, fill=TEAL)
        L(x - w / 2 + 14, yy, x, yy, color=TEAL)


def db(x, y, w=130, h=130, text=""):
    e = 18
    d.rectangle(k(x - w / 2, y - h / 2, x + w / 2, y + h / 2), MINT)
    d.ellipse(k(x - w / 2, y + h / 2 - e, x + w / 2, y + h / 2 + e), MINT, TEAL, 3 * S)
    d.rectangle(k(x - w / 2 + 3, y + h / 2 - e, x + w / 2 - 3, y + h / 2), MINT)
    L(x - w / 2 + 1, y - h / 2, x - w / 2 + 1, y + h / 2, color=TEAL, w=3)
    L(x + w / 2 - 1, y - h / 2, x + w / 2 - 1, y + h / 2, color=TEAL, w=3)
    d.ellipse(k(x - w / 2, y - h / 2 - e, x + w / 2, y - h / 2 + e), WHITE, TEAL, 3 * S)
    if text:
        T(x, y + 10, text, 26, w=w - 12)


def belge(x, y, w=110, h=140, n=5, fill=WHITE, marks=None):
    B(x, y, w, h, fill=fill, line=INK, r=5)
    for i in range(n):
        yy = y - h / 2 + h * (i + 1) / (n + 1)
        L(x - w * 0.36, yy, x + w * (0.36 if i % 2 == 0 else 0.15), yy, color=(marks or {}).get(i, MID), w=5)


def disli(x, y, r=40, color=TEAL):
    for i in range(8):
        a = i * math.pi / 4
        L(x, y, x + r * math.cos(a), y + r * math.sin(a), color=color, w=r * 0.38)
    d.ellipse(k(x - r * 0.75, y - r * 0.75, x + r * 0.75, y + r * 0.75), color)
    d.ellipse(k(x - r * 0.32, y - r * 0.32, x + r * 0.32, y + r * 0.32), WHITE)


def cip(x, y, s=110, text="CPU"):
    for i in (-0.3, 0, 0.3):
        L(x + i * s, y - s * 0.66, x + i * s, y + s * 0.66, color=INK, w=6)
        L(x - s * 0.66, y + i * s, x + s * 0.66, y + i * s, color=INK, w=6)
    B(x, y, s, s, text, TEAL, INK, 32, WHITE, r=6)


def kilit(x, y, s=1.0, color=TEAL):
    d.arc(k(x - 22 * s, y - 50 * s, x + 22 * s, y - 2 * s), 180, 360, color, int(8 * s * S))
    L(x - 18 * s, y - 27 * s, x - 18 * s, y - 8 * s, color=color, w=8 * s)
    L(x + 18 * s, y - 27 * s, x + 18 * s, y - 8 * s, color=color, w=8 * s)
    B(x, y + 14 * s, 68 * s, 50 * s, fill=color, line=color, r=6)
    O(x, y + 12 * s, 6 * s, fill=WHITE, line=WHITE)


def anahtar(x, y, s=1.0, color=TEAL):
    d.ellipse(k(x - 50 * s, y - 20 * s, x - 10 * s, y + 20 * s), None, color, int(9 * s * S))
    L(x - 12 * s, y, x + 50 * s, y, x + 50 * s, y + 17 * s, color=color, w=9 * s)
    L(x + 32 * s, y, x + 32 * s, y + 14 * s, color=color, w=9 * s)


def bocek(x, y, s=1.0):
    for i in (-1, 0, 1):
        L(x - 36 * s, y + i * 20 * s - 4, x + 36 * s, y + i * 20 * s - 4, color=RED, w=5)
    d.ellipse(k(x - 21 * s, y - 28 * s, x + 21 * s, y + 34 * s), RED)
    d.ellipse(k(x - 13 * s, y - 44 * s, x + 13 * s, y - 20 * s), INK)


def mercek(x, y, r=40, color=INK):
    d.ellipse(k(x - r, y - r, x + r, y + r), None, color, 7 * S)
    L(x + r * 0.7, y + r * 0.7, x + r * 1.6, y + r * 1.6, color=color, w=11)


def saat(x, y, r=40):
    O(x, y, r, fill=WHITE, line=INK)
    L(x, y - r * 0.62, x, y, x + r * 0.45, y, color=TEAL, w=5)


def bulut(x, y, s=1.0, fill=MINT):
    parts = [(-75, 0, 45), (-25, -35, 55), (40, -20, 50), (85, 10, 36)]
    for grow, color in ((4, TEAL), (0, fill)):
        for px, py, r in parts:
            r = r * s + grow
            d.ellipse(k(x + px * s - r, y + py * s - r, x + px * s + r, y + py * s + r), color)
        d.rounded_rectangle(k(x - 95 * s - grow, y - 5 * s, x + 100 * s + grow, y + 46 * s + grow), 30 * s * S, color)


def graf(nodes, edges, hi=(), hiedge=(), r=30, color=GOLD):
    for a, b in edges:
        on = (a, b) in hiedge or (b, a) in hiedge
        L(*nodes[a][:2], *nodes[b][:2], color=RED if on else MID, w=8 if on else 4)
    for name, (x, y, *t) in nodes.items():
        O(x, y, r, t[0] if t else str(name), color if name in hi else MINT)


def cubuk(x, base, vals, hi=(), w=44, gap=12, unit=22, labels=True):
    n = len(vals)
    for i, v in enumerate(vals):
        cx = x + (i - (n - 1) / 2) * (w + gap)
        B(cx, base - v * unit / 2, w, v * unit, fill=GOLD if i in hi else MINT, r=3)
        if labels:
            T(cx, base + 22, str(v), 26)


def eksen(xl="veri", yl="süre"):
    A(90, 340, 580, 340)
    A(90, 340, 90, 50)
    T(540, 370, xl, 26)
    T(90, 28, yl, 26)


def egri(fn, color, w=6):
    L(*[c for i in range(41) for c in (90 + i * 11, 340 - fn(i / 40))], color=color, w=w)


def sinif(x, y, w, h, name, rows, fill=MINT):
    B(x, y, w, h, fill=WHITE, r=4)
    B(x, y - h / 2 + 24, w, 48, name, fill, r=4, size=26)
    for i, t in enumerate(rows):
        T(x, y - h / 2 + 72 + i * 34, t, 24, w=w - 14)


def akis(*names, y=200, w=None, fill=MINT, size=28):
    n = len(names)
    w = w or (600 - (n - 1) * 42) / n
    for i, t in enumerate(names):
        x = 320 + (i - (n - 1) / 2) * (w + 42)
        B(x, y, w, 90, t, fill, size=size)
        if i:
            A(x - w / 2 - 38, y, x - w / 2 - 4, y)


def halka(names, r=135, hi=(), w=150, y=200, x=320):
    n = len(names)
    for i in range(n):
        a = -90 + 360 * i / n
        gap = min(38, 150 / n)
        arc(x, y, r, a + gap, a + 360 / n - gap, TEAL, 6)
    for i, t in enumerate(names):
        a = math.radians(-90 + 360 * i / n)
        B(x + r * 1.18 * math.cos(a), y + r * math.sin(a), w, 58, t, GOLD if i in hi else MINT, size=25)


AGAC = {8: (320, 60), 3: (190, 170), 10: (450, 170), 1: (110, 290), 6: (270, 290), 14: (530, 290)}
AGAC_K = [(8, 3), (8, 10), (3, 1), (3, 6), (10, 14)]
GEZ = {"1": (320, 60), "2": (180, 180), "3": (460, 180), "4": (100, 310), "5": (260, 310), "6": (460, 310)}
GEZ_K = [("1", "2"), ("1", "3"), ("2", "4"), ("2", "5"), ("3", "6")]


def kalitim():
    B(320, 80, 220, 76, "Hayvan", GOLD)
    for x, t in ((160, "Kedi"), (480, "Köpek")):
        B(x, 260, 180, 76, t)
        A(x, 220, 320 + (x - 320) * 0.4, 122)
    T(320, 350, "özellikleri devralır", 28, MID)


def hata_ayikla():
    belge(210, 200, 220, 270, 7, marks={3: RED})
    bocek(400, 130, 1.1)
    A(355, 150, 310, 190, color=RED)
    A(400, 200, 400, 265)
    ok(400, 305, 30)
    T(500, 135, "hata", 30, RED)
    T(515, 305, "düzeltildi", 28, TEAL)


def nyp():
    sinif(320, 200, 260, 250, "Araba", ["renk", "hız", "sür( )", "dur( )"], GOLD)
    T(95, 158, "veri", 30, TEAL)
    A(130, 158, 184, 158)
    T(540, 226, "davranış", 30, TEAL)
    A(478, 226, 456, 226)
    dash(196, 199, 444, 199)


def yigin_islemi(vals):
    for i, v in enumerate(vals):
        B(320, 175 + i * 68, 220, 60, str(v), size=32)
    L(200, 145, 200, 348, 440, 348, 440, 145, w=5)


R = {
    # --- Bilgisayar mühendisliği ---
    "algoritma": lambda: (
        [B(320, 55 + i * 97, 330, 66, t) for i, t in enumerate(["1. Suyu kaynat", "2. Çayı ekle", "3. Demle", "4. Servis et"])],
        [A(320, 90 + i * 97, 320, 117 + i * 97) for i in range(3)]),
    "veri yapısı": lambda: (
        cells(150, 90, [4, 7, 9], 60, 60), T(150, 155, "dizi"),
        [O(400 + i * 90, 90, 28, str(v)) for i, v in enumerate([4, 7, 9])], [A(430 + i * 90, 90, 460 + i * 90, 90) for i in (0, 1)], T(490, 155, "liste"),
        graf({7: (320, 225), 4: (240, 310), 9: (400, 310)}, [(7, 4), (7, 9)], r=28), T(320, 365, "ağaç")),
    "dizi": lambda: (cells(320, 180, [12, 5, 8, 21, 3], 100, 90, hi=(2,), size=36),
                     [T(120 + i * 100, 255, str(i), 30, TEAL) for i in range(5)], T(320, 310, "sıra numarası (indeks)", 28, MID), T(320, 90, "dizi[2] = 8", 34)),
    "bağlı liste": lambda: ([(B(95 + i * 170, 190, 80, 80, t, r=4), B(155 + i * 170, 190, 40, 80, fill=GOLD, r=4)) for i, t in enumerate("ABC")],
                            [A(155 + i * 170, 190, 222 + i * 170, 190) for i in range(3)], T(590, 190, "son", 28, MID), T(320, 300, "her eleman sonrakini gösterir", 28, MID)),
    "yığın": lambda: ([B(320, 310 - i * 62, 220, 56, str(i + 1), GOLD if i == 3 else MINT) for i in range(4)],
                      L(196, 150, 196, 350, 444, 350, 444, 150), A(110, 50, 110, 105, 200, 105, color=TEAL), T(110, 28, "ekle", 28, TEAL),
                      A(440, 105, 530, 105, 530, 50, color=RED), T(530, 28, "çıkar", 28, RED), T(320, 60, "son giren ilk çıkar", 24, w=300)),
    "kuyruk": lambda: ([kisi(170 + i * 100, 190, 1.2, GOLD if i == 3 else TEAL) for i in range(4)], A(60, 200, 115, 200, color=TEAL), A(525, 200, 585, 200, color=RED),
                       T(75, 150, "girer", 28, TEAL), T(560, 150, "çıkar", 28, RED), T(320, 330, "ilk gelen ilk çıkar", 32)),
    "ikili arama ağacı": lambda: (graf(AGAC, AGAC_K, r=36, hi=(8,)), T(70, 170, "küçükler", 26, TEAL), T(570, 110, "büyükler", 26, RED)),
    "ikili arama": lambda: (T(320, 35, "13 nerede?", 32), cells(320, 105, [2, 5, 8, 13, 21], 80, 60, hi=(2,)), T(320, 165, "ortaya bak: 8 < 13, sağa geç", 26, MID),
                            cells(320, 250, [2, 5, 8, 13, 21], 80, 60, hi=(3,)), [no(160 + i * 80, 250, 22) for i in range(3)], ok(400, 315, 24)),
    "hash tablosu": lambda: (B(90, 200, 130, 70, "Ayşe", GOLD), A(158, 200, 210, 200), B(275, 200, 120, 90, "formül", WHITE), A(338, 200, 440, 200), T(385, 170, "2", 32, RED),
                             [(B(530, 80 + i * 80, 170, 74, "Ayşe" if i == 2 else "", GOLD if i == 2 else MINT, r=3), T(615 - 190, 80 + i * 80, str(i), 24, MID) if i != 2 else None) for i in range(4)]),
    "özyineleme": lambda: ([B(320, 200, 560 - i * 130, 340 - i * 84, "", [MINT, WHITE, GOLD, PINK][i]) for i in range(4)], T(320, 52, "f(3)"), T(320, 94, "f(2)"), T(320, 137, "f(1)"), T(320, 200, "f(0)", 30)),
    "zaman karmaşıklığı": lambda: (eksen(), egri(lambda t: 270 * t * t, RED), egri(lambda t: 130 * t, TEAL), T(425, 90, "O(n²)", 32, RED), T(555, 240, "O(n)", 32, TEAL)),
    "hızlı sıralama": lambda: (cells(320, 70, [7, 2, 9, 5, 8, 1], 70, 60, hi=(3,)), T(320, 125, "pivot: 5", 26, MID), A(270, 145, 180, 200), A(370, 145, 460, 200), A(320, 148, 320, 200),
                               cells(150, 240, [2, 1], 70, 60), cells(320, 240, [5], 70, 60, hi=(0,)), cells(500, 240, [7, 9, 8], 70, 60), T(150, 305, "küçükler", 26, TEAL), T(500, 305, "büyükler", 26, TEAL)),
    "graf": lambda: (graf({"A": (130, 110), "B": (330, 70), "C": (520, 150), "D": (220, 300), "E": (430, 310)}, [("A", "B"), ("B", "C"), ("A", "D"), ("D", "E"), ("B", "E"), ("C", "E")], r=38),
                     T(80, 210, "kenar", 26, MID), T(80, 50, "düğüm", 26, TEAL)),
    "derleyici": lambda: (belge(105, 180, 130, 170, 6), T(105, 300, "kod"), A(180, 180, 230, 180), B(320, 180, 170, 100, "derleyici", GOLD), A(410, 180, 460, 180), B(545, 180, 140, 170, "0110\n1001\n1100", WHITE, INK, 30), T(535, 300, "makine dili", 26), T(320, 350, "tümünü bir kerede çevirir", 28, MID)),
    "yorumlayıcı": lambda: ([(B(170, 80 + i * 85, 250, 62, f"satır {i + 1}", GOLD if i == 1 else MINT), A(300, 80 + i * 85, 400, 80 + i * 85)) for i in range(3)], ok(450, 80), T(515, 165, "çalışıyor", 30, TEAL), T(500, 250, "sırada", 28, MID), T(320, 345, "satır satır okur ve çalıştırır", 28, MID)),
    "işletim sistemi": lambda: ([B(130 + i * 190, 80, 170, 76, t) for i, t in enumerate(["oyun", "tarayıcı", "müzik"])], B(320, 200, 550, 84, "işletim sistemi", GOLD, size=34), B(320, 320, 550, 76, "donanım", GRAY, INK), [(A(130 + i * 190, 122, 130 + i * 190, 155), A(130 + i * 190, 245, 130 + i * 190, 279)) for i in range(3)]),
    "iş parçacığı": lambda: (B(320, 200, 580, 340, fill=WHITE, line=INK), T(320, 60, "program", 30), [(L(110, 130 + i * 80, 170, 110 + i * 80, 230, 150 + i * 80, 290, 110 + i * 80, 350, 150 + i * 80, 410, 130 + i * 80, color=c, w=7), A(405, 130 + i * 80, 450, 130 + i * 80, color=c, w=7), T(515, 130 + i * 80, f"iş {i + 1}", 30, c)) for i, c in enumerate([TEAL, RED, INK])]),
    "kilitlenme": lambda: (B(120, 90, 150, 76, "İş 1"), B(520, 310, 150, 76, "İş 2"), B(520, 90, 150, 76, "dosya", GOLD), B(120, 310, 150, 76, "yazıcı", GOLD), A(200, 90, 440, 90, color=RED), A(520, 130, 520, 268), A(440, 310, 200, 310, color=RED), A(120, 270, 120, 132), T(320, 65, "bekliyor", 26, RED), T(320, 338, "bekliyor", 26, RED), T(570, 200, "onda", 26, MID), T(70, 200, "onda", 26, MID), kilit(320, 205, 1.3, RED)),
    "önbellek": lambda: (cip(110, 180, 100), A(185, 180, 235, 180, color=TEAL, w=6), B(295, 180, 110, 90, "önbellek", GOLD, size=26), A(355, 180, 440, 180, color=RED), B(535, 180, 170, 220, "ana\nbellek"), T(295, 265, "yakın, hızlı", 26, TEAL), T(400, 145, "uzak", 24, RED)),
    "sanal bellek": lambda: (B(320, 90, 460, 80, "programın gördüğü bellek", GOLD), A(210, 132, 170, 210), A(430, 132, 470, 210), B(170, 260, 200, 90, "RAM"), db(470, 270, 170, 80, "disk"), T(320, 365, "disk, RAM gibi kullanılır", 26, MID)),
    "ana bellek": lambda: (B(320, 110, 480, 110, fill=TEAL, line=INK), [B(165 + i * 104, 100, 78, 62, fill=INK, line=INK, r=3) for i in range(4)], [L(105 + i * 33, 150, 105 + i * 33, 170, color=GOLD, w=10) for i in range(14)], T(170, 230, "açıkken"), T(470, 230, "kapanınca"), cells(170, 300, [7, 3, 9], 60, 60), cells(470, 300, ["", "", ""], 60, 60, fill=WHITE)),
    "işlemci": lambda: (cip(320, 190, 150), T(95, 165, "komut"), A(50, 195, 210, 195), A(430, 195, 590, 195), T(530, 165, "sonuç"), T(95, 230, "5 + 3", 30, TEAL), T(530, 230, "8", 34, TEAL)),
    "değişken": lambda: (B(320, 230, 220, 160, "18", GOLD, size=64), B(320, 125, 150, 56, "yaş", TEAL, color=WHITE, size=32), A(130, 230, 200, 230), T(90, 230, "19", 44, TEAL), T(320, 355, "içindeki değer değişebilir", 28, MID)),
    "fonksiyon": lambda: (T(75, 200, "5", 54, TEAL), A(110, 200, 180, 200), B(320, 200, 270, 150, "karesini al", GOLD, size=36), A(460, 200, 530, 200), T(580, 200, "25", 54, TEAL), T(320, 325, "istediğin kadar çağır", 28, MID)),
    "nesne yönelimli programlama": nyp,
    "kalıtım": kalitim,
    "veritabanı": lambda: (db(130, 190, 170, 170), A(230, 190, 290, 190), [B(445, 90 + i * 62, 290, 62, t, GOLD if i == 0 else WHITE, r=2) for i, t in enumerate(["No      Ad", "101    Ayşe", "102    Can", "103    Ece"])]),
    "SQL": lambda: (B(320, 75, 560, 80, "SELECT ad FROM ogrenci", WHITE, INK, 34), A(320, 120, 320, 165), db(320, 230, 140, 80), A(320, 300, 320, 330), T(320, 360, "Ayşe, Can, Ece", 32, TEAL)),
    "yapay sinir ağı": lambda: ([L(110, 110 + i * 90, 320, 65 + j * 90, color=MID, w=2) for i in range(3) for j in range(4)], [L(320, 65 + j * 90, 530, 155 + m * 90, color=MID, w=2) for j in range(4) for m in range(2)],
                                [O(110, 110 + i * 90, 28) for i in range(3)], [O(320, 65 + j * 90, 28, fill=GOLD) for j in range(4)], [O(530, 155 + m * 90, 28) for m in range(2)], T(110, 45, "girdi", 26), T(530, 90, "sonuç", 26)),
    "makine öğrenmesi": lambda: ([B(100, 90 + i * 100, 120, 80, t, MINT, size=28) for i, t in enumerate(["kedi", "kedi", "köpek"])], T(100, 365, "örnekler", 28, MID), A(170, 190, 235, 190), B(325, 190, 170, 120, "öğrenir", GOLD, size=34), A(415, 190, 475, 190), B(555, 190, 140, 90, "bu bir\nkedi", TEAL, color=WHITE), T(550, 270, "tahmin", 28, MID)),
    "hata ayıklama": hata_ayikla,
    "sözde kod": lambda: (B(320, 190, 480, 290, fill=WHITE, line=INK), T(320, 95, "EĞER yağmur varsa", 34), T(320, 165, "şemsiye al", 34, TEAL), T(320, 235, "DEĞİLSE", 34), T(320, 300, "şemsiye alma", 34, TEAL), T(320, 370, "günlük dile yakın", 26, MID)),
    "nesne": lambda: (P(120, 200, 180, 120, 340, 120, 400, 200, fill=RED), B(265, 225, 380, 80, fill=RED, line=RED, r=22), P(190, 195, 215, 140, 255, 140, 255, 195, fill=WHITE), P(270, 195, 270, 140, 325, 140, 355, 195, fill=WHITE), [O(x, 268, 34, fill=INK, line=GRAY) for x in (165, 365)],
                      T(545, 130, "renk: kırmızı", 26, w=170), T(545, 180, "hız: 90", 26), T(545, 250, "hareket eder", 26, TEAL, w=170), T(320, 355, "araba nesnesi", 30)),
    "döngü": lambda: (arc(320, 185, 120, -60, 250, TEAL, 9), T(320, 170, "adım at", 38), T(320, 218, "1, 2, 3 ... 10", 28, MID), T(320, 355, "koşul bitene kadar tekrar", 28)),
    "işaretçi": lambda: (B(140, 170, 180, 100, "adres: 204", GOLD, size=30), T(140, 90, "işaretçi"), A(235, 170, 390, 170, color=RED, w=6), B(490, 170, 180, 100, "42", size=50), T(490, 90, "veri"), T(490, 250, "bellek yeri 204", 26, MID), T(320, 340, "evin kendisi değil, adresi", 28, MID)),
    "parametre": lambda: (B(130, 110, 150, 80, "5", GOLD, size=44), B(130, 260, 150, 80, "3", GOLD, size=44), T(130, 185, "parametreler", 26, RED), A(210, 110, 285, 165), A(210, 260, 285, 205), B(390, 185, 200, 130, "topla", size=40), A(495, 185, 545, 185), T(585, 185, "8", 48, TEAL)),
    "veri tipi": lambda: ([(B(180, 80 + i * 115, 220, 84, a, GOLD, size=36), A(295, 80 + i * 115, 360, 80 + i * 115), T(480, 80 + i * 115, b, 34)) for i, (a, b) in enumerate([("42", "sayı"), ('"Merhaba"', "metin"), ("doğru", "doğru / yanlış")])]),
    "kabarcık sıralama": lambda: (cells(320, 110, [3, 8, 5, 9], 90, 76, hi=(1, 2), size=36), arc(320, 120, 75, 40, 140, RED, 5), T(320, 225, "8 > 5: yer değiştir", 28, RED), cells(320, 310, [3, 5, 8, 9], 90, 76, hi=(1, 2), size=36)),
    "birleştirmeli sıralama": lambda: (cells(320, 50, [6, 2, 8, 4], 64, 54), A(270, 80, 190, 115), A(370, 80, 450, 115), T(320, 100, "böl", 26, RED), cells(180, 145, [6, 2], 64, 54), cells(460, 145, [8, 4], 64, 54), A(180, 175, 180, 215), A(460, 175, 460, 215), T(320, 195, "sırala", 26, MID),
                                       cells(180, 245, [2, 6], 64, 54, hi=(0, 1)), cells(460, 245, [4, 8], 64, 54, hi=(0, 1)), A(190, 276, 270, 312), A(450, 276, 370, 312), T(320, 283, "birleştir", 26, TEAL), cells(320, 345, [2, 4, 6, 8], 64, 54, hi=(0, 1, 2, 3))),
    "eklemeli sıralama": lambda: (cells(260, 270, [2, 5, 8, 9], 90, 80, size=38), B(500, 100, 90, 80, "6", GOLD, size=38), A(455, 100, 260, 100, 260, 222, color=RED), T(260, 350, "sıralı bölüm", 28, MID), T(180, 70, "yerine yerleştir", 28, RED)),
    "seçmeli sıralama": lambda: (cells(320, 230, [7, 4, 1, 9], 100, 84, hi=(2,), size=38), A(370, 186, 370, 120, 170, 120, 170, 184, color=RED), T(270, 90, "en küçüğü başa koy", 30, RED), T(320, 320, "kalanlarda tekrarla", 28, MID)),
    "doğrusal arama": lambda: (T(320, 50, "9 nerede?", 34), cells(320, 170, [4, 7, 2, 9, 5], 100, 84, hi=(3,), size=38), [A(120 + i * 100, 265, 210 + i * 100, 265) for i in range(3)], [no(120 + i * 100, 315, 14) for i in range(3)], ok(420, 315, 22)),
    "alan karmaşıklığı": lambda: (eksen("veri", "bellek"), [B(180 + i * 130, 338 - h / 2, 80, h, fill=c) for i, (h, c) in enumerate([(60, MINT), (130, GOLD), (250, PINK)])], T(260, 80, "veri büyür,\nbellek artar", 28, MID)),
    "açgözlü algoritma": lambda: (T(320, 45, "en büyüğü seç", 32), [O(110 + i * 140, 160, r, t, GOLD if i == 0 else MINT, size=32) for i, (r, t) in enumerate([(62, "50"), (52, "25"), (44, "10"), (36, "5")])], A(110, 285, 110, 228, color=RED), T(320, 310, "o an en iyi görünen", 28, RED), T(320, 355, "sonuç her zaman en iyi olmayabilir", 24, MID)),
    "dinamik programlama": lambda: (B(170, 65, 200, 70, "büyük problem", GOLD, size=26), [(A(170, 102, x, 165), B(x, 200, 130, 66, t)) for x, t in ((95, "parça A"), (245, "parça B"))], B(500, 200, 200, 220, fill=WHITE, line=INK), T(500, 118, "sonuç defteri", 26), T(500, 180, "A = 7", 32, TEAL), T(500, 235, "B = 4", 32, TEAL), A(315, 200, 395, 200), T(320, 355, "aynı iş iki kez yapılmaz", 28, MID)),
    "böl ve yönet": lambda: (B(320, 60, 320, 66, "problem", GOLD), A(260, 95, 170, 150), A(380, 95, 470, 150), B(160, 185, 180, 62, "parça 1"), B(480, 185, 180, 62, "parça 2"), T(320, 185, "çöz", 28, MID), A(170, 220, 260, 285), A(470, 220, 380, 285), B(320, 320, 320, 66, "sonuç", TEAL, color=WHITE), T(320, 122, "böl", 26, RED), T(320, 250, "birleştir", 26, TEAL)),
    "en kısa yol": lambda: (graf({"A": (90, 200), "B": (270, 80), "C": (270, 320), "D": (550, 200)}, [("A", "B"), ("B", "D"), ("A", "C"), ("C", "D")], ("A", "D"), [("A", "B"), ("B", "D")], 38), T(160, 115, "2", 32, RED), T(430, 110, "3", 32, RED), T(160, 290, "4", 32, MID), T(430, 295, "6", 32, MID), T(430, 365, "2 + 3 < 4 + 6", 28)),
    "genişlik öncelikli arama": lambda: (graf(GEZ, GEZ_K, ("2", "3"), r=34), B(320, 180, 380, 90, fill=None, line=RED), T(560, 60, "1. kat", 26, MID), T(590, 180, "2. kat", 24, RED, 90), T(570, 310, "3. kat", 26, MID)),
    "derinlik öncelikli arama": lambda: (graf({"1": (320, 60), "2": (180, 180), "5": (460, 180), "3": (100, 310), "4": (260, 310), "6": (460, 310)}, [("1", "2"), ("1", "5"), ("2", "3"), ("2", "4"), ("5", "6")], ("1", "2", "3"), [("1", "2"), ("2", "3")], 34), T(105, 100, "önce\nsona kadar", 26, RED), T(565, 100, "sonra\ndiğer yol", 26, MID)),
    "durma problemi": lambda: (B(130, 180, 170, 100, "program"), A(220, 180, 275, 180), T(320, 180, "?", 90, RED), A(365, 165, 440, 110), A(365, 195, 440, 255), T(530, 105, "durur", 34, TEAL), T(530, 260, "hiç durmaz", 32, RED), T(320, 355, "her program için bilinemez", 28, MID)),
    "sonluluk": lambda: ([(B(85 + i * 120, 170, 90, 76, str(i + 1), size=36), A(132 + i * 120, 170, 158 + i * 120, 170)) for i in range(4)], B(573, 170, 98, 86, "SON", RED, RED, 34, WHITE), T(320, 290, "sınırlı sayıda adımda biter", 32)),
    "ayrık matematik": lambda: ([O(x, 120, 62, fill=None, line=c) for x, c in ((110, TEAL), (180, RED))], T(145, 215, "kümeler", 26), T(480, 100, "p VE q", 38), T(480, 150, "doğru / yanlış", 26, MID), T(480, 215, "mantık", 26), graf({"a": (230, 330, " "), "b": (320, 270, " "), "c": (410, 330, " ")}, [("a", "b"), ("b", "c"), ("a", "c")], r=18), T(510, 330, "graflar", 26)),
    "ikili sayı sistemi": lambda: (cells(320, 150, [1, 0, 1, 1], 100, 90, hi=(0, 2, 3), size=48), [T(170 + i * 100, 75, str(v), 30, MID) for i, v in enumerate([8, 4, 2, 1])], T(320, 260, "8 + 2 + 1 = 11", 40), T(320, 335, "yalnızca 0 ve 1", 28, MID)),
    "mantık kapısı": lambda: (L(110, 130, 250, 130), L(110, 230, 250, 230), L(400, 180, 540, 180), d.rounded_rectangle(k(240, 90, 410, 270), 88 * S, MINT, TEAL, 3 * S, corners=(False, True, True, False)), T(320, 180, "VE", 44), T(80, 130, "1", 44, TEAL), T(80, 230, "0", 44, RED), T(575, 180, "0", 44, RED), T(320, 335, "ikisi de 1 ise sonuç 1", 28, MID)),
    "yazmaç": lambda: (B(320, 185, 440, 280, fill=TEAL, line=INK), T(320, 75, "işlemci", 32, WHITE), [(B(230 + (i % 2) * 180, 155 + (i // 2) * 90, 150, 70, t, GOLD, size=32)) for i, t in enumerate(["12", "7", "19", "0"])], T(320, 365, "çok küçük, çok hızlı bellek", 28, MID)),
    "makine dili": lambda: (B(190, 180, 280, 200, "10110000\n01100001\n11001010", WHITE, INK, 42), A(335, 180, 420, 180), cip(515, 180, 110), T(320, 340, "işlemci doğrudan anlar", 28, MID)),
    "assembly dili": lambda: (B(170, 180, 260, 180, "MOV A, 5\nADD A, 3", GOLD, size=40), A(305, 180, 375, 180), B(500, 180, 230, 180, "10110000\n00000101", WHITE, INK, 36), T(170, 305, "kısa kelimeler"), T(500, 305, "makine dili")),
    "çekirdek": lambda: (O(320, 200, 180, fill=GRAY, line=MID), O(320, 200, 125, fill=MINT), O(320, 200, 66, "donanım", GOLD, size=28), T(320, 48, "programlar", 28), T(320, 104, "çekirdek", 30, TEAL)),
    "sistem çağrısı": lambda: (B(150, 180, 200, 110, "program", size=34), B(490, 180, 200, 110, "işletim\nsistemi", GOLD, size=32), A(255, 155, 385, 155, color=RED), A(385, 205, 255, 205, color=TEAL), T(320, 95, "“dosyayı aç”", 28, RED), T(320, 265, "dosya hazır", 28, TEAL)),
    "semafor": lambda: (T(320, 45, "boş yer: 1", 38, RED), [(B(170 + i * 150, 190, 130, 180, fill=WHITE, line=INK, r=2), B(170 + i * 150, 190, 74, 120, fill=TEAL, r=16) if i < 2 else None) for i in range(3)], T(470, 190, "boş", 32, MID), T(320, 330, "dolunca bekler", 32)),
    "yarış durumu": lambda: (B(320, 190, 150, 100, "sayı = ?", GOLD, size=32), B(95, 90, 140, 76, "iş 1"), B(545, 90, 140, 76, "iş 2"), A(165, 105, 250, 155, color=RED), A(475, 105, 390, 155, color=RED), T(95, 160, "+1 yazar", 26, RED), T(545, 160, "+5 yazar", 26, RED), T(320, 310, "sonuç, kimin önce\nbitirdiğine göre değişir", 28, MID)),
    "zamanlayıcı": lambda: (saat(100, 110, 50), T(380, 60, "işlemci kimde?", 30), [B(220 + i * 80, 130, 76, 76, t, c, size=30, r=2) for i, (t, c) in enumerate([("A", MINT), ("B", GOLD), ("A", MINT), ("C", PINK), ("B", GOLD)])], A(180, 200, 600, 200), T(390, 235, "zaman", 28, MID), T(320, 330, "sırayı ve süreyi belirler", 30)),
    "bilgisayar ağı": lambda: ([L(320, 190, x, y, color=TEAL, w=5) for x, y in ((120, 80), (520, 80), (120, 300), (520, 300))], [ekran(x, y, 120, 80) for x, y in ((120, 80), (520, 80), (120, 300), (520, 300))], O(320, 190, 48, "ağ", GOLD, size=36)),
    "protokol": lambda: (ekran(100, 180, 130, 90), ekran(540, 180, 130, 90), [(A(200, y, 440, y, color=c) if i % 2 == 0 else A(440, y, 200, y, color=c), T(320, y - 24, t, 26, c)) for i, (y, t, c) in enumerate([(100, "merhaba", TEAL), (180, "merhaba", RED), (260, "veri gönder", TEAL)])], T(320, 345, "ortak iletişim kuralları", 30)),
    "IP adresi": lambda: ([(ekran(130 + i * 190, 130, 130, 90), T(130 + i * 190, 235, f"192.168.1.{n}", 25, RED, 180)) for i, n in enumerate((10, 11, 12))], T(320, 325, "her cihazın bir numarası var", 30)),
    "yönlendirici": lambda: (B(320, 200, 210, 80, "yönlendirici", GOLD, size=28), L(250, 160, 235, 100, color=INK, w=6), L(390, 160, 405, 100, color=INK, w=6), A(110, 200, 210, 200), T(80, 170, "veri", 30, TEAL), A(430, 185, 500, 110, color=TEAL), A(430, 215, 500, 300, color=MID), B(560, 90, 120, 70, "ağ A"), B(560, 320, 120, 70, "ağ B", GRAY, MID), T(300, 330, "doğru yere gönderir", 28, MID)),
    "sunucu": lambda: (sunucu(500, 190, 160, 230), [ekran(100, y, 110, 70) for y in (80, 190, 300)], [(A(180, y - 8, 410, 180 + (y - 190) * 0.4), A(410, 200 + (y - 190) * 0.4, 180, y + 14, color=TEAL)) for y in (80, 190, 300)], T(500, 340, "cevap verir", 28, TEAL)),
    "istemci": lambda: (ekran(140, 180, 190, 130, "istemci", GOLD, 32), sunucu(530, 180, 120, 160), A(270, 155, 455, 155, color=RED), A(455, 210, 270, 210, color=TEAL), T(362, 125, "ister", 30, RED), T(362, 245, "alır", 30, TEAL), T(530, 295, "sunucu"), T(320, 355, "örnek: internet tarayıcısı", 28, MID)),
    "şifreleme": lambda: (B(100, 150, 160, 80, "merhaba", size=32), A(182, 150, 245, 150), kilit(320, 155, 1.5), A(395, 150, 455, 150), B(545, 150, 170, 80, "x7#kQ2!", PINK, RED, 32), anahtar(230, 310, 1.1, RED), T(430, 310, "anahtarı bilen okur", 28)),
    "birincil anahtar": lambda: ([(B(210, 80 + i * 72, 170, 72, a, GOLD, r=2, size=32), B(405, 80 + i * 72, 220, 72, b, GRAY if i == 0 else WHITE, r=2, size=30)) for i, (a, b) in enumerate([("No", "Ad"), ("101", "Ali"), ("102", "Ayşe"), ("103", "Ali")])], anahtar(65, 80, 0.9, RED), T(320, 365, "her satırda farklı", 28, RED)),
    "yabancı anahtar": lambda: ([B(130, 100 + i * 60, 200, 60, t, GOLD if i == 0 else WHITE, r=2) for i, t in enumerate(["Öğrenci No", "101", "102"])], [B(500, 100 + i * 60, 220, 60, t, GOLD if i == 0 else (PINK if i == 1 else WHITE), r=2) for i, t in enumerate(["Öğrenci No", "102", "101"])], A(388, 160, 234, 220, color=RED, w=6), T(130, 45, "Öğrenciler", 28, TEAL), T(500, 45, "Notlar", 28, TEAL), T(320, 325, "başka tablodaki kayda bağlar", 28, MID)),
    "normalizasyon": lambda: ([(B(95, 100 + i * 60, 120, 60, a, WHITE, r=2, size=26), B(215, 100 + i * 60, 120, 60, "Fizik", PINK, RED, r=2, size=26)) for i, a in enumerate(["Ali", "Ece", "Can"])], T(155, 45, "tekrar var", 28, RED), A(290, 160, 350, 160), [(B(415, 100 + i * 60, 90, 60, a, WHITE, r=2, size=26), B(490, 100 + i * 60, 60, 60, "1", GOLD, r=2, size=26)) for i, a in enumerate(["Ali", "Ece", "Can"])], B(415, 320, 60, 60, "1", GOLD, r=2), B(505, 320, 120, 60, "Fizik", MINT, r=2, size=26), A(490, 252, 425, 288, color=TEAL), T(470, 45, "bir kez yazılır", 28, TEAL)),
    "yapay zekâ": lambda: (B(320, 150, 200, 160, fill=TEAL, line=INK, r=30), [O(x, 135, 20, fill=WHITE, line=WHITE) for x in (275, 365)], L(280, 190, 360, 190, color=WHITE, w=8), L(320, 70, 320, 35, w=6), O(320, 28, 12, fill=RED, line=RED), [(B(x, 310, 180, 66, t, GOLD), L(320, 232, x, 276, color=MID)) for x, t in ((115, "öğrenir"), (320, "tanır"), (525, "karar verir"))]),
    "derin öğrenme": lambda: ([L(80 + c * 96, 80 + i * 70, 176 + c * 96, 80 + j * 70, color=MID, w=1) for c in range(5) for i in range(4) for j in range(4)], [O(80 + c * 96, 80 + i * 70, 21, fill=GOLD if 0 < c < 5 else MINT) for c in range(6) for i in range(4)], T(320, 350, "çok sayıda katman", 32)),
    "veri madenciliği": lambda: ([T(60 + (i * 47) % 260, 60 + (i * 83) % 260, str((i * 7) % 10), 26, MID) for i in range(26)], mercek(200, 180, 65, TEAL), A(345, 190, 420, 190), O(525, 190, 78, "değerli\nbilgi", GOLD, size=30), T(190, 365, "çok veri", 28)),
    "gömülü sistem": lambda: (B(200, 190, 260, 310, fill=GRAY, line=INK), O(200, 225, 88, fill=WHITE, line=INK), O(200, 225, 62, fill=MINT), O(100, 75, 14, fill=TEAL), O(145, 75, 14, fill=RED, line=RED), cip(500, 180, 100, "çip"), A(425, 180, 290, 75, color=RED), T(500, 300, "makinenin içindeki\nküçük bilgisayar", 26)),
    # --- Yazılım mühendisliği ---
    "yazılım mühendisliği": lambda: (akis("planla", "tasarla", "kodla", "test et", y=150, size=30), disli(230, 300, 45), disli(300, 325, 32, MID), T(475, 310, "düzenli yöntem", 32)),
    "yazılım yaşam döngüsü": lambda: ([B(120 + i * 200, 110, 150, 80, t, GOLD if i == 0 else MINT) for i, t in enumerate(["istek", "tasarım", "kodlama"])], [B(520 - i * 200, 270, 150, 80, t) for i, t in enumerate(["test", "yayın", "bakım"])],
                                      [A(198 + i * 200, 110, 242 + i * 200, 110) for i in (0, 1)], A(520, 152, 520, 227), [A(442 - i * 200, 270, 398 - i * 200, 270) for i in (0, 1)], A(120, 228, 120, 153), T(320, 360, "fikirden kullanım sonuna", 28, MID)),
    "gereksinim": lambda: (kisi(110, 210, 2.0), B(390, 150, 380, 140, "“Şifremi\nsıfırlayabileyim.”", WHITE, INK, 34, r=30), P(210, 170, 210, 200, 170, 205, fill=INK), T(390, 290, "yazılımdan istenen", 32, TEAL)),
    "gereksinim analizi": lambda: (kisi(80, 170, 1.4), T(180, 90, "ne istiyor?", 30, RED), A(140, 180, 215, 180), mercek(285, 165, 45), A(375, 180, 435, 180), belge(530, 180, 150, 200, 4), [ok(480, 142 + i * 40, 10) for i in range(4)], T(85, 285, "dinle"), T(300, 285, "netleştir"), T(530, 315, "yaz")),
    "işlevsel gereksinim": lambda: (T(320, 55, "ne yapmalı?", 38, RED), B(170, 180, 240, 90, "Şifre değiştir", GOLD, size=30), A(295, 180, 365, 180), B(485, 180, 220, 90, "yeni şifre\nkaydedildi", size=30), ok(485, 280, 32)),
    "işlevsel olmayan gereksinim": lambda: (T(320, 50, "nasıl olmalı?", 38, RED), saat(120, 170, 55), T(120, 275, "hızlı", 32), kilit(320, 180, 1.5), T(320, 275, "güvenli", 32), ekran(520, 165, 130, 90), ok(520, 165, 26), T(520, 275, "kolay", 32)),
    "paydaş": lambda: ([(L(320, 180, x, y, color=MID), kisi(x, y, 1.1), T(x, y + 62, t, 26)) for x, y, t in ((110, 90, "müşteri"), (530, 90, "kullanıcı"), (110, 280, "geliştirici"), (530, 280, "yönetici"))], B(320, 180, 170, 90, "proje", GOLD, size=36)),
    "şelale modeli": lambda: ([(B(110 + i * 105, 50 + i * 76, 170, 58, t, size=28), A(198 + i * 105, 50 + i * 76, 225 + i * 105, 50 + i * 76, 225 + i * 105, 94 + i * 76) if i < 4 else None) for i, t in enumerate(["istek", "tasarım", "kodlama", "test", "bakım"])], T(140, 330, "sırayla,\ngeri dönmeden", 26, MID)),
    "çevik yazılım geliştirme": lambda: ([(arc(115 + i * 205, 170, 65, -70, 230, TEAL, 7), T(115 + i * 205, 170, f"tur {i + 1}", 30)) for i in range(3)], [A(183 + i * 205, 170, 250 + i * 205, 170) for i in range(2)], T(320, 290, "küçük parça, sık geri bildirim", 32)),
    "scrum": lambda: (belge(80, 180, 100, 140, 4), T(80, 285, "işler"), A(140, 180, 190, 180), arc(310, 180, 90, -60, 240, TEAL, 8), T(310, 165, "sprint", 32), T(310, 205, "kısa dönem", 23, MID), A(420, 180, 465, 180), B(550, 180, 140, 100, "çalışan\nparça", GOLD), [kisi(265 + i * 45, 330, 0.65) for i in range(3)], T(460, 330, "küçük ekip", 26)),
    "sprint": lambda: (T(320, 50, "1-4 hafta", 40, RED), A(60, 100, 580, 100, color=MID), B(110, 170, 96, 74, "planla"), B(270, 170, 180, 74, "geliştir"), B(430, 170, 110, 74, "test"), A(490, 170, 520, 170), O(570, 170, 42, fill=GOLD), ok(570, 170, 20), T(320, 290, "sonunda çalışan bir ürün parçası", 30)),
    "kanban": lambda: ([(B(115 + i * 205, 200, 195, 340, fill=WHITE, line=INK), T(115 + i * 205, 58, t, 28)) for i, t in enumerate(["yapılacak", "yapılıyor", "bitti"])], [B(x, y, 150, 54, t, c, size=26) for x, y, t, c in ((115, 125, "ödeme", PINK), (115, 195, "rapor", PINK), (115, 265, "arama", PINK), (320, 125, "giriş", GOLD), (525, 125, "logo", MINT), (525, 195, "menü", MINT))]),
    "kullanıcı hikâyesi": lambda: (kisi(95, 200, 1.8), B(400, 190, 410, 260, fill=GOLD), T(400, 115, "Öğrenci olarak", 32), T(400, 185, "notlarımı görmek", 32, TEAL), T(400, 255, "istiyorum.", 32)),
    "ürün iş listesi": lambda: ([B(340, 65 + i * 80, 380, 66, t, c, size=30) for i, (t, c) in enumerate([("1. Giriş ekranı", GOLD), ("2. Ödeme", MINT), ("3. Rapor", MINT), ("4. Tema rengi", GRAY)])], A(95, 330, 95, 45, color=RED, w=6), T(95, 365, "önem", 30, RED)),
    "spiral model": lambda: (L(*[c for i in range(150) for c in (300 + (12 + i * 1.05) * math.cos(i * 0.126), 200 + (12 + i * 1.05) * math.sin(i * 0.126))], color=TEAL, w=7), dash(300, 30, 300, 375), dash(110, 200, 500, 200), [T(x, y, t, 27, c) for x, y, t, c in ((80, 50, "planla", INK), (520, 50, "riske bak", RED), (520, 345, "geliştir", INK), (80, 345, "değerlendir", INK))]),
    "prototip": lambda: (B(150, 180, 210, 220, fill=WHITE, line=MID), dash(70, 115, 230, 115), dash(70, 180, 230, 180), dash(110, 245, 190, 245), T(150, 325, "ilk örnek", 30, MID), A(275, 180, 360, 180), T(318, 145, "dene", 28, RED), B(490, 180, 210, 220, fill=WHITE, line=INK), B(490, 115, 160, 40, fill=TEAL), B(490, 180, 160, 50, fill=MINT), B(490, 245, 90, 38, fill=GOLD), T(490, 325, "son ürün", 30)),
    "yazılım mimarisi": lambda: (B(320, 65, 220, 70, "ekran", GOLD, size=30), B(320, 195, 220, 70, "iş kuralları", size=30), db(180, 330, 130, 50, ""), B(470, 325, 190, 70, "e-posta", size=30), A(320, 102, 320, 156), A(280, 232, 210, 286), A(370, 232, 440, 286), T(75, 330, "veri", 28), T(535, 130, "ana parçalar ve\nbağlantıları", 25, MID)),
    "katmanlı mimari": lambda: ([(P(110 + 60, 60 + i * 110, 590, 60 + i * 110, 530, 130 + i * 110, 110, 130 + i * 110, fill=c), T(345, 95 + i * 110, t, 32)) for i, (t, c) in enumerate([("görünüm", GOLD), ("iş kuralları", MINT), ("veri", GRAY)])], A(60, 80, 60, 330, color=RED)),
    "mikroservis": lambda: (B(130, 190, 180, 200, "tek büyük\nuygulama", GRAY, INK, 30), A(230, 190, 300, 190), [(B(x, y, 130, 90, t, c, size=28)) for x, y, t, c in ((390, 110, "ödeme", GOLD), (550, 110, "sepet", MINT), (390, 270, "arama", MINT), (550, 270, "üye", GOLD))], [dash(*p) for p in ((455, 110, 485, 110), (455, 270, 485, 270), (390, 155, 390, 225), (550, 155, 550, 225))]),
    "tasarım deseni": lambda: (B(320, 75, 240, 80, "hazır çözüm", GOLD, size=32), [(A(320 + (x - 320) * 0.3, 118, x, 200), B(x, 245, 160, 76, t)) for x, t in ((110, "proje A"), (320, "proje B"), (530, "proje C"))], T(320, 345, "aynı soruna aynı yol", 30, MID)),
    "UML": lambda: (sinif(150, 150, 190, 170, "Kitap", ["ad", "oku( )"]), O(480, 85, 70, "ödünç al", size=24), kisi(340, 95, 1.0), L(375, 90, 408, 88), L(430, 230, 430, 330), L(560, 230, 560, 330), B(430, 215, 90, 40, "A", GOLD, size=26), B(560, 215, 90, 40, "B", GOLD, size=26), A(430, 280, 560, 280), T(200, 330, "ortak çizim dili", 32)),
    "sınıf diyagramı": lambda: (sinif(150, 170, 210, 210, "Yazar", ["ad", "ülke", "yaz( )"]), sinif(490, 170, 210, 210, "Kitap", ["başlık", "sayfa", "aç( )"]), L(256, 170, 384, 170), T(320, 140, "yazar", 26, RED), T(320, 340, "sınıflar ve ilişkileri", 30, MID)),
    "kullanım durumu": lambda: (kisi(90, 180, 1.6), T(90, 310, "müşteri"), B(430, 195, 340, 330, fill=WHITE, line=INK), T(430, 55, "banka uygulaması", 26), [(d.ellipse(k(310, y - 36, 550, y + 36), MINT, TEAL, 3 * S), T(430, y, t, 28), L(145, 180, 310, y)) for y, t in ((120, "giriş yap"), (210, "para gönder"), (300, "hesabı gör"))]),
    "sıralama diyagramı": lambda: ([(B(110 + i * 210, 50, 170, 60, t, GOLD), dash(110 + i * 210, 82, 110 + i * 210, 380)) for i, t in enumerate(["kullanıcı", "uygulama", "veri"])], A(110, 145, 320, 145), T(215, 122, "1. iste", 26), A(320, 215, 530, 215), T(425, 192, "2. ara", 26), A(530, 285, 320, 285, color=TEAL), T(425, 262, "3. bulundu", 26, TEAL), A(320, 350, 110, 350, color=TEAL), T(215, 327, "4. göster", 26, TEAL)),
    "kapsülleme": lambda: (B(320, 190, 300, 320, fill=GRAY, line=INK, r=40), [O(x, y, 27, fill=TEAL) for x, y in ((260, 85), (320, 85), (380, 85))], T(320, 135, "düğmeler açık", 26, TEAL), B(320, 250, 240, 150, fill=INK, line=INK), kilit(320, 245, 1.0, WHITE), T(320, 303, "içi gizli", 26, WHITE), A(100, 85, 215, 85, color=TEAL), T(80, 55, "kullan", 28, TEAL)),
    "çok biçimlilik": lambda: (B(320, 65, 280, 76, "ses çıkar( )", GOLD, size=34), [(A(320 + (x - 320) * 0.35, 106, x, 175), B(x, 215, 170, 76, a, size=32), T(x, 300, b, 34, RED)) for x, a, b in ((150, "kedi", "miyav"), (490, "köpek", "hav"))], T(320, 365, "aynı komut, farklı sonuç", 28, MID)),
    "soyutlama": lambda: ([L(60 + i * 24, 80, 100 + (i * 53) % 190, 290, color=MID, w=2) for i in range(10)], [O(70 + (i * 61) % 210, 90 + (i * 47) % 190, 13, fill=GRAY, line=MID) for i in range(12)], T(170, 340, "tüm ayrıntılar", 28, MID), A(310, 185, 385, 185), O(500, 185, 85, "önemli\nolan", GOLD, size=34), T(500, 340, "sade görünüm", 28)),
    "arayüz": lambda: (B(120, 180, 180, 180, "parça 1", size=32), B(520, 180, 180, 180, "parça 2", size=32), B(320, 180, 64, 230, "", GOLD), A(214, 150, 285, 150), A(285, 210, 214, 210), A(354, 150, 426, 150), A(426, 210, 354, 210), T(320, 335, "arayüz: buluşma noktası", 30)),
    "kullanıcı arayüzü": lambda: (B(320, 195, 480, 330, fill=WHITE, line=INK), B(320, 58, 480, 56, "menü     dosya     yardım", GRAY, INK, 26), T(180, 140, "ad:", 30), B(370, 140, 260, 52, "Ayşe", WHITE, MID), B(320, 235, 220, 66, "Kaydet", TEAL, color=WHITE, size=32), P(395, 240, 395, 296, 410, 283, 424, 308, 434, 302, 421, 278, 438, 276, fill=INK), T(320, 330, "ekran, düğme, menü", 28, MID)),
    "SOLID ilkeleri": lambda: ([(B(80 + i * 120, 90, 100, 100, h, TEAL, color=WHITE, size=56)) for i, h in enumerate("SOLID")], [T(80 + i * 120, 195, t, 20, w=114) for i, t in enumerate(["tek\nsorumluluk", "eklemeye\naçık", "yerine\ngeçebilir", "küçük\narayüz", "soyuta\nbağlı"])], T(320, 310, "beş tasarım ilkesi", 34)),
    "bağlaşım": lambda: ([(graf({"a": (x - 75, 90, " "), "b": (x + 75, 90, " "), "c": (x - 75, 220, " "), "d": (x + 75, 220, " ")}, e, r=30)) for x, e in ((160, [("a", "b"), ("c", "d"), ("a", "c"), ("b", "d"), ("a", "d"), ("b", "c")]), (480, [("a", "b"), ("b", "d")]))], T(160, 295, "çok bağımlı", 30), T(480, 295, "az bağımlı", 30), no(160, 350, 17), ok(480, 350, 22)),
    "modül içi uyum": lambda: (B(165, 160, 240, 200, fill=WHITE, line=INK), [B(x, y, 95, 64, t, c, size=22) for x, y, t, c in ((110, 110, "ödeme", GOLD), (220, 110, "hava", PINK), (110, 210, "oyun", GRAY), (220, 210, "not", MINT))], B(475, 160, 240, 200, fill=WHITE, line=INK), [B(x, y, 95, 64, t, GOLD, size=22) for x, y, t in ((420, 110, "ödeme"), (530, 110, "iade"), (420, 210, "fatura"), (530, 210, "taksit"))], T(165, 295, "karışık işler", 28), T(475, 295, "aynı amaç", 28), no(165, 350, 17), ok(475, 350, 22)),
    "yazılım testi": lambda: (ekran(170, 165, 230, 150), bocek(170, 165, 0.9), mercek(185, 165, 65), [(B(480, 80 + i * 80, 230, 66, t, WHITE, INK, 28), (ok if i != 1 else no)(390, 80 + i * 80, 14)) for i, t in enumerate(["  giriş", "  ödeme", "  arama"])], T(320, 345, "hataları bul", 32)),
    "birim testi": lambda: ([B(120 + (i % 3) * 100, 100 + (i // 3) * 90, 92, 82, "", GOLD if i == 4 else GRAY, INK if i == 4 else MID, r=4) for i in range(9)], A(270, 190, 420, 190, color=RED, w=5), T(505, 150, "topla(2, 3)", 32), T(505, 195, "= 5", 34), ok(505, 250, 28), T(320, 365, "tek parça, tek başına", 28, MID)),
    "entegrasyon testi": lambda: (B(150, 170, 190, 110, "sepet", size=34), B(490, 170, 190, 110, "ödeme", GOLD, size=34), A(248, 150, 392, 150), A(392, 190, 248, 190), ok(320, 85, 28), T(320, 310, "parçalar birlikte çalışıyor mu?", 30)),
    "kabul testi": lambda: (ekran(160, 170, 210, 140, "ürün", size=36), A(285, 170, 365, 170), kisi(450, 185, 1.7), ok(560, 120, 36), T(450, 300, "müşteri onayı", 32), T(160, 300, "son test", 32)),
    "regresyon testi": lambda: (B(130, 90, 180, 74, "yeni özellik", GOLD, size=27), T(320, 90, "eklendi", 28, MID), [(B(130 + i * 190, 220, 165, 74, t, size=28), ok(130 + i * 190, 290, 20)) for i, t in enumerate(["giriş", "arama", "ödeme"])], T(320, 350, "eskiler hâlâ çalışıyor mu?", 30)),
    "kara kutu testi": lambda: (B(320, 180, 220, 180, "?", INK, INK, 90, WHITE), A(110, 180, 205, 180), A(435, 180, 530, 180), T(70, 180, "girdi", 30), T(585, 180, "çıktı", 30), T(320, 330, "içine bakılmaz", 32)),
    "beyaz kutu testi": lambda: (B(320, 175, 300, 270, fill=WHITE, line=INK), O(320, 80, 24), O(250, 175, 24, fill=GOLD), O(390, 175, 24), O(320, 270, 24, fill=GOLD), A(303, 98, 267, 153, color=RED), A(337, 98, 373, 153), A(267, 194, 303, 250, color=RED), A(373, 194, 337, 250), A(80, 175, 165, 175), A(475, 175, 560, 175), T(320, 350, "içindeki yollar denenir", 30)),
    "test güdümlü geliştirme": lambda: halka(["1. test yaz", "2. kod yaz", "3. düzenle"], hi=(0,), w=190, r=125, y=215),
    "sürüm kontrol sistemi": lambda: (L(80, 170, 560, 170, color=TEAL, w=6), [(O(110 + i * 140, 170, 34, f"v{i + 1}", GOLD if i == 3 else MINT)) for i in range(4)], arc(320, 205, 150, 25, 155, RED, 5), T(320, 85, "her değişiklik kayıtlı", 30), T(320, 310, "eski hâle dön", 28, RED)),
    "commit": lambda: (belge(120, 180, 150, 200, 6, marks={2: TEAL, 3: TEAL}), A(205, 180, 275, 180), B(440, 150, 310, 110, "“Giriş hatası\ndüzeltildi”", GOLD, size=30), L(300, 280, 590, 280, color=TEAL, w=6), [O(330 + i * 110, 280, 20, fill=GOLD if i == 2 else MINT) for i in range(3)], T(440, 335, "geçmişe kaydet", 28)),
    "kod birleştirme": lambda: (L(60, 260, 580, 260, color=TEAL, w=7), L(150, 260, 220, 130, 380, 130, 450, 260, color=RED, w=7), [O(x, 260, 22) for x in (90, 150)], [O(x, 130, 22, fill=PINK, line=RED) for x in (240, 360)], O(450, 260, 30, fill=GOLD), O(550, 260, 22), T(300, 85, "Ayşe'nin değişikliği", 28, RED), T(270, 300, "ana kod", 28, TEAL), T(470, 325, "birleşti", 30)),
    "kod incelemesi": lambda: (kisi(80, 190, 1.4), T(80, 300, "yazan", 28), A(140, 190, 190, 190), belge(300, 180, 180, 230, 7, marks={2: RED}), mercek(330, 160, 45, TEAL), A(480, 190, 415, 190), kisi(550, 190, 1.4, RED), T(550, 300, "okuyan", 28), T(320, 355, "başka biri değerlendirir", 28, MID)),
    "yeniden düzenleme": lambda: ([L(60 + (i * 37) % 60, 90 + i * 28, 160 + (i * 71) % 100, 80 + (i * 53) % 170, color=RED, w=6) for i in range(7)], T(155, 300, "karışık", 30), A(290, 170, 355, 170), [L(400 + (i % 3) * 25, 90 + i * 27, 560 - (i % 2) * 30, 90 + i * 27, color=TEAL, w=8) for i in range(7)], T(490, 300, "düzenli", 30), T(320, 360, "yaptığı iş aynı", 30, MID)),
    "teknik borç": lambda: (T(150, 60, "bugün", 30), T(480, 60, "sonra", 30), B(150, 260, 100, 60, fill=GOLD), T(150, 325, "hızlı, özensiz", 28), A(240, 230, 340, 200, color=RED, w=6), [B(480, 260 - i * 55, 150, 50, "ek iş", PINK, RED) for i in range(3)], T(480, 325, "fazladan emek", 28, RED)),
    "sürekli entegrasyon": lambda: ([(kisi(70, 80 + i * 110, 0.9), A(110, 85 + i * 110, 220, 185 + (i - 1) * 25)) for i in range(3)], B(290, 185, 130, 90, "ortak\nkod", GOLD), A(358, 185, 415, 185), disli(470, 185, 48), T(470, 265, "otomatik test", 26), ok(580, 185, 26), T(320, 365, "her değişiklikte", 28, MID)),
    "sürekli dağıtım": lambda: (akis("kod", "test", "paket", "yayın", y=160, size=32), ok(243, 240, 20), disli(255, 320, 34), T(440, 320, "otomatik ilerler", 30)),
    "DevOps": lambda: (d.ellipse(k(80, 90, 330, 290), None, TEAL, 16 * S), d.ellipse(k(310, 90, 560, 290), None, RED, 16 * S), T(205, 190, "geliştir", 34, TEAL), T(435, 190, "çalıştır", 34, RED), T(320, 345, "iki ekip birlikte", 32)),
    "konteyner": lambda: (B(200, 180, 290, 210, fill=TEAL, line=INK, r=4), [L(75 + i * 28, 90, 75 + i * 28, 270, color="#1d8486", w=4) for i in range(10)], [B(200, 120 + i * 62, 220, 52, t, GOLD, r=4, size=26) for i, t in enumerate(["uygulama", "kütüphaneler", "ayarlar"])], A(355, 180, 425, 180), [(ekran(510, y, 110, 64), ok(510, y, 14)) for y in (75, 180, 285)], T(200, 335, "tek paket", 30)),
    "bulut bilişim": lambda: (bulut(320, 125, 1.1), sunucu(280, 115, 75, 90), db(380, 118, 70, 50), [(A(x, 285, 320 + (x - 320) * 0.45, 190, color=TEAL)) for x in (130, 320, 510)], [ekran(x, 325, 100, 60) for x in (130, 320, 510)], T(545, 60, "internet", 28, MID)),
    "API": lambda: (B(100, 180, 160, 110, "program A", size=28), B(540, 180, 160, 110, "program B", size=28), B(320, 180, 120, 150, "API", GOLD, size=40), A(184, 155, 256, 155, color=RED), A(384, 155, 456, 155, color=RED), A(456, 205, 384, 205, color=TEAL), A(256, 205, 184, 205, color=TEAL), T(220, 80, "istek", 30, RED), T(420, 285, "sonuç", 30, TEAL), T(320, 350, "garson gibi taşır", 28, MID)),
    "açık kaynak": lambda: (belge(320, 170, 190, 230, 7, marks={1: TEAL, 4: TEAL}), [(kisi(x, y, 1.1), A(x + (45 if x < 320 else -45), y, 215 if x < 320 else 425, 170 + (y - 170) * 0.4)) for x, y in ((90, 90), (90, 260), (550, 90), (550, 260))], T(320, 345, "kod herkese açık", 32)),
    "yazılım bakımı": lambda: (ekran(320, 160, 230, 150), disli(320, 160, 50), [T(x, y, t, 30, c) for x, y, t, c in ((95, 90, "düzelt", RED), (550, 90, "güncelle", TEAL), (95, 240, "uyarla", TEAL))], [A(*p) for p in ((145, 100, 195, 125), (490, 100, 445, 125), (145, 230, 195, 205))], T(320, 330, "yayından sonra devam eder", 30)),
    "risk yönetimi": lambda: (P(150, 70, 60, 230, 240, 230, fill=GOLD), T(150, 180, "!", 90, RED), T(150, 275, "risk: gecikme", 28), A(265, 170, 355, 170), P(480, 65, 560, 95, 550, 180, 480, 240, 410, 180, 400, 95, fill=TEAL), ok(480, 150, 34, WHITE), T(480, 275, "önlem al", 30), T(320, 350, "sorun çıkmadan önce", 28, MID)),
    "maliyet kestirimi": lambda: (O(120, 120, 58, "TL", GOLD, size=42), saat(320, 120, 58), kisi(520, 115, 1.5), T(120, 215, "para", 32), T(320, 215, "zaman", 32), T(520, 215, "emek", 32), T(220, 120, "+", 50), T(420, 120, "+", 50), B(320, 315, 400, 70, "baştan tahmin et", size=32)),
    "Gantt şeması": lambda: ([(T(95, 95 + i * 70, t, 28), B(x + w / 2, 95 + i * 70, w, 44, fill=c, r=6)) for i, (t, x, w, c) in enumerate([("analiz", 180, 110, GOLD), ("tasarım", 260, 130, MINT), ("kodlama", 360, 160, MINT), ("test", 480, 100, PINK)])], [dash(180 + i * 100, 60, 180 + i * 100, 340) for i in range(5)], A(170, 350, 610, 350), T(390, 378, "zaman", 26, MID)),
    "dokümantasyon": lambda: (B(320, 190, 360, 250, fill=WHITE, line=INK), L(320, 66, 320, 314, w=4), T(230, 105, "Nasıl kurulur?", 24), T(410, 105, "Nasıl kullanılır?", 22, w=165), [(L(165, 145 + i * 34, 295, 145 + i * 34, color=MID, w=5), L(345, 145 + i * 34, 475, 145 + i * 34, color=MID, w=5)) for i in range(5)], T(320, 355, "yazılı açıklama", 30)),
    "yazılım kalitesi": lambda: ([(B(210, 70 + i * 78, 300, 62, t, size=30), ok(410, 70 + i * 78, 20)) for i, t in enumerate(["doğru", "güvenilir", "hızlı", "kolay kullanılır"])], P(*[c for i in range(10) for c in (530 + (70 if i % 2 == 0 else 30) * math.sin(i * math.pi / 5), 185 - (70 if i % 2 == 0 else 30) * math.cos(i * math.pi / 5))], fill=GOLD)),
    # --- Veri yapıları ve algoritma analizi ---
    "push": lambda: (yigin_islemi([3, 2, 1]), B(320, 60, 220, 60, "4", GOLD, size=32), A(320, 95, 320, 135, color=TEAL, w=6), T(530, 60, "en üste ekle", 30, TEAL)),
    "pop": lambda: (yigin_islemi([3, 2, 1]), B(320, 60, 220, 60, "4", PINK, RED, 32), A(320, 135, 320, 95, color=RED, w=6), T(530, 60, "en üstü al", 30, RED)),
    "öncelikli kuyruk": lambda: ([(B(130 + i * 130, 180, 110, 90, t, c, size=28), T(130 + i * 130, 250, n, 26, MID)) for i, (t, c, n) in enumerate([("acil", PINK, "1"), ("orta", GOLD, "2"), ("hafif", MINT, "3"), ("hafif", MINT, "4")])], A(75, 180, 25, 180, color=RED), T(320, 80, "önemli olan önce çıkar", 32), T(320, 320, "geliş sırası değil, önem sırası", 27, MID)),
    "dairesel kuyruk": lambda: ([O(320 + 125 * math.cos(math.radians(i * 60 - 90)), 190 + 125 * math.sin(math.radians(i * 60 - 90)), 36, t, GOLD if t else GRAY) for i, t in enumerate(["1", "2", "3", "4", "", ""])], arc(320, 190, 62, -60, 230, TEAL, 6), T(545, 80, "baş: 1", 28, RED), T(560, 290, "son: 4", 28, TEAL), T(320, 370, "sonu başına bağlı", 28, MID)),
    "çift yönlü bağlı liste": lambda: ([B(120 + i * 200, 170, 100, 90, t, size=36) for i, t in enumerate("ABC")], [(A(175 + i * 200, 150, 264 + i * 200, 150), A(264 + i * 200, 192, 175 + i * 200, 192, color=RED)) for i in (0, 1)], T(320, 290, "ileri ve geri gidilir", 32)),
    "dairesel bağlı liste": lambda: ([B(120 + i * 200, 150, 100, 90, t, size=36) for i, t in enumerate("ABC")], [A(175 + i * 200, 150, 264 + i * 200, 150) for i in (0, 1)], A(520, 200, 520, 265, 120, 265, 120, 202, color=RED), T(320, 320, "son eleman başa döner", 30)),
    "ağaç": lambda: (graf(GEZ, GEZ_K, hi=("1",)), T(440, 55, "kök", 30, RED), T(560, 310, "yaprak", 28, TEAL)),
    "düğüm": lambda: (graf({"a": (160, 190, " "), "b": (320, 100, "5"), "c": (480, 190, " "), "e": (320, 280, " ")}, [("a", "b"), ("b", "c"), ("a", "e"), ("e", "c")], hi=("b",), r=42), A(500, 65, 372, 90, color=RED), T(550, 45, "düğüm", 32, RED), T(320, 365, "bir veri tutar", 28, MID)),
    "kök düğüm": lambda: (graf(GEZ, GEZ_K, hi=("1",), r=34), A(480, 60, 362, 60, color=RED), T(545, 60, "kök", 36, RED)),
    "yaprak düğüm": lambda: (graf(GEZ, GEZ_K, hi=("4", "5", "6"), r=34), T(320, 375, "altında düğüm yok", 28, RED)),
    "ikili ağaç": lambda: (graf(GEZ, GEZ_K, r=34), T(130, 95, "sol", 30, TEAL), T(510, 95, "sağ", 30, TEAL), T(320, 375, "en fazla iki alt düğüm", 28, MID)),
    "AVL ağacı": lambda: (graf({1: (70, 70), 2: (130, 160), 3: (190, 250)}, [(1, 2), (2, 3)], r=32), no(130, 325, 17), A(250, 170, 340, 170, color=RED, w=6), T(295, 135, "döndür", 26, RED), graf({2: (480, 90), 1: (400, 220), 3: (560, 220)}, [(2, 1), (2, 3)], hi=(2,), r=32), ok(480, 315, 24), T(480, 365, "dengeli", 30)),
    "kırmızı siyah ağaç": lambda: ([L(*q, color=MID) for q in ((320, 70, 190, 190), (320, 70, 450, 190), (190, 190, 110, 310), (190, 190, 270, 310))], [O(x, y, 34, t, c, INK, 30, WHITE) for x, y, t, c in ((320, 70, "8", INK), (190, 190, "4", RED), (450, 190, "12", INK), (110, 310, "2", INK), (270, 310, "6", INK))], T(500, 320, "renkler dengeyi\nkorur", 28, MID)),
    "B ağacı": lambda: ([L(*q, color=MID) for q in ((280, 105, 120, 215), (320, 105, 320, 215), (360, 105, 520, 215))], cells(320, 80, [10, 20], 75, 60, fill=GOLD), cells(120, 245, [3, 7], 70, 60), cells(320, 245, [12, 17], 70, 60), cells(520, 245, [25, 40], 70, 60), T(320, 340, "bir düğümde birden çok değer", 28, MID)),
    "yığın ağacı": lambda: (graf({90: (320, 70), 60: (190, 190), 70: (450, 190), 20: (110, 310), 50: (270, 310), 30: (450, 310)}, [(90, 60), (90, 70), (60, 20), (60, 50), (70, 30)], hi=(90,), r=36), T(530, 65, "en büyük üstte", 28, RED)),
    "ağaç dolaşma": lambda: (graf(GEZ, GEZ_K, hi=("1",), r=30), A(270, 50, 150, 135, color=RED), A(110, 205, 60, 275, color=RED), T(530, 80, "1 → 2 → 4\n→ 5 → 3 → 6", 27, RED), T(320, 375, "her düğüme bir kez uğra", 28, MID)),
    "hash fonksiyonu": lambda: (B(100, 180, 140, 80, "Ayşe", size=32), A(175, 180, 235, 180), B(330, 180, 180, 110, "hash", GOLD, size=36), A(425, 180, 485, 180), B(540, 180, 90, 80, "3", size=40), T(100, 255, "veri", 28, MID), T(540, 255, "yer no", 28, MID), T(320, 340, "veriyi numaraya çevirir", 30)),
    "çakışma": lambda: (B(110, 110, 150, 74, "Ayşe", size=32), B(110, 270, 150, 74, "Mert", size=32), A(190, 115, 400, 178, color=RED), A(190, 265, 400, 202, color=RED), [B(480, 70 + i * 60, 150, 54, "", PINK if i == 2 else GRAY, RED if i == 2 else MID, r=3) for i in range(5)], T(480, 190, "aynı yer!", 28, RED), T(320, 370, "iki veri aynı yere geldi", 28, MID)),
    "komşuluk matrisi": lambda: (graf({"A": (110, 100), "B": (220, 200), "C": (110, 300)}, [("A", "B"), ("B", "C")], r=32), A(275, 200, 330, 200), [T(425 + i * 65, 70, c, 28, TEAL) for i, c in enumerate("ABC")], [T(370, 125 + i * 65, c, 28, TEAL) for i, c in enumerate("ABC")], [cells(490, 125 + i * 65, v, 65, 62, hi=[j for j, z in enumerate(v) if z]) for i, v in enumerate(([0, 1, 0], [1, 0, 1], [0, 1, 0]))], T(430, 335, "1: bağlı   0: değil", 28, MID)),
    "komşuluk listesi": lambda: (graf({"A": (110, 100), "B": (220, 200), "C": (110, 300)}, [("A", "B"), ("B", "C")], r=32), A(275, 200, 330, 200), [(B(390, 100 + i * 90, 60, 60, a, GOLD), A(424, 100 + i * 90, 462, 100 + i * 90), cells(465 + len(v) * 33, 100 + i * 90, v, 62, 56)) for i, (a, v) in enumerate((("A", ["B"]), ("B", ["A", "C"]), ("C", ["B"])))], T(320, 370, "kimin komşusu kim?", 28, MID)),
    "yönlü graf": lambda: ([O(x, y, 38, t, size=34) for x, y, t in ((130, 190, "A"), (320, 80, "B"), (510, 190, "C"), (320, 300, "D"))], [A(*q, color=RED, w=5) for q in ((165, 170, 284, 101), (356, 101, 475, 170), (475, 211, 356, 280), (284, 280, 165, 211))], T(320, 190, "tek yönlü", 30, MID)),
    "ağırlıklı graf": lambda: (graf({"A": (120, 190), "B": (320, 80), "C": (520, 190), "D": (320, 300)}, [("A", "B"), ("B", "C"), ("A", "D"), ("D", "C")], r=38), [T(x, y, t, 32, RED) for x, y, t in ((195, 105, "5 km"), (450, 105, "2 km"), (195, 278, "9 km"), (450, 278, "4 km"))]),
    "algoritma analizi": lambda: (belge(130, 180, 160, 210, 7), mercek(150, 170, 52), A(245, 180, 315, 180), saat(400, 115, 48), T(530, 115, "ne kadar\nsürer?", 28), cip(400, 255, 80, "bellek"), T(530, 255, "ne kadar\nyer tutar?", 28), T(130, 325, "kod", 30)),
    "asimptotik gösterim": lambda: (eksen(), egri(lambda t: 270 * t * t, RED), egri(lambda t: 150 * t, TEAL), T(470, 90, "n²", 34, RED), T(560, 190, "n", 34, TEAL), T(250, 90, "veri büyüdükçe\nnasıl artar?", 28)),
    "Omega gösterimi": lambda: (eksen(), egri(lambda t: 60 + 190 * t * t + 15 * math.sin(t * 14), INK), egri(lambda t: 130 * t * t, TEAL), T(345, 75, "algoritma", 28), T(500, 280, "alt sınır (Ω)", 30, TEAL), T(300, 370, "en az bu kadar iş", 26, MID)),
    "Theta gösterimi": lambda: (eksen(), egri(lambda t: 30 + 250 * t, RED, 4), egri(lambda t: 20 + 180 * t + 8 * math.sin(t * 16), INK), egri(lambda t: 110 * t, TEAL, 4), T(250, 110, "Θ", 80, GOLD), T(585, 75, "üst", 26, RED), T(585, 240, "alt", 26, TEAL), T(280, 370, "iki sınırın arasında", 26, MID)),
    "en kötü durum": lambda: (T(320, 65, "aranan: 9", 34), cells(320, 180, [4, 7, 2, 5, 9], 100, 86, hi=(4,), size=36), A(120, 260, 520, 260, color=RED, w=6), T(320, 310, "en sonda: 5 adım", 32, RED)),
    "en iyi durum": lambda: (T(320, 65, "aranan: 4", 34), cells(320, 180, [4, 7, 2, 5, 9], 100, 86, hi=(0,), size=36), A(120, 290, 120, 232, color=TEAL, w=6), T(320, 310, "en başta: 1 adım", 32, TEAL)),
    "ortalama durum": lambda: (T(320, 65, "aranan: 2", 34), cells(320, 180, [4, 7, 2, 5, 9], 100, 86, hi=(2,), size=36), A(120, 260, 320, 260, color=TEAL, w=6), T(320, 310, "genellikle ortalarda", 32)),
    "sabit zaman": lambda: (eksen(), egri(lambda t: 90, TEAL, 8), T(330, 210, "O(1)", 44, TEAL), T(330, 110, "süre hiç değişmez", 30)),
    "logaritmik zaman": lambda: (eksen(), egri(lambda t: 40 * math.log2(1 + 15 * t), TEAL, 8), T(430, 240, "O(log n)", 42, TEAL), T(330, 90, "çok yavaş artar", 30)),
    "doğrusal zaman": lambda: (eksen(), egri(lambda t: 240 * t, TEAL, 8), T(440, 260, "O(n)", 44, TEAL), T(250, 90, "aynı oranda artar", 30)),
    "karesel zaman": lambda: (eksen(), egri(lambda t: 280 * t * t, RED, 8), T(480, 260, "O(n²)", 44, RED), T(260, 100, "veri 2 kat,\nsüre 4 kat", 30)),
    "üstel zaman": lambda: (eksen(), egri(lambda t: 280 * (2 ** (8 * t) - 1) / 255, RED, 8), T(400, 180, "O(2ⁿ)", 44, RED), T(270, 90, "katlanarak artar", 30)),
    "özyineleme bağıntısı": lambda: (B(320, 90, 440, 86, "T(n) = 2·T(n/2) + n", GOLD, size=36), A(250, 137, 170, 205), A(390, 137, 470, 205), B(160, 245, 170, 70, "T(n/2)", size=32), B(480, 245, 170, 70, "T(n/2)", size=32), T(320, 340, "büyük iş = küçük işler + ek iş", 28, MID)),
    "ana teorem": lambda: (B(320, 85, 460, 84, "T(n) = a·T(n/b) + f(n)", GOLD, size=34), A(320, 130, 320, 185, color=RED), T(410, 157, "kural", 28, RED), B(320, 235, 330, 86, "O(n log n)", size=38), T(320, 335, "süreyi hazır kuralla bul", 30, MID)),
    "amortize analiz": lambda: (cubuk(320, 270, [1, 1, 1, 8, 1, 1, 1, 8], hi=(3, 7), unit=24), dash(90, 204, 560, 204, RED, 5), T(320, 45, "ara sıra pahalı", 30), T(595, 204, "ort.", 26, RED), T(320, 345, "maliyet paylaştırılır", 30, MID)),
    "yığın sıralaması": lambda: (graf({9: (170, 70), 6: (90, 190), 7: (250, 190)}, [(9, 6), (9, 7)], hi=(9,), r=38), A(300, 110, 385, 150, color=RED, w=6), T(385, 95, "en büyüğü al", 27, RED), cells(480, 200, ["", "", 9], 76, 72, hi=(2,)), T(320, 320, "sona koy, tekrarla", 32)),
    "sayma sıralaması": lambda: (cells(320, 70, [2, 1, 2, 3, 1, 2], 70, 62), [(T(200 + i * 120, 145, f"{v}'den", 28, MID), B(200 + i * 120, 190, 90, 54, f"{n} tane", GOLD, size=24)) for i, (v, n) in enumerate(((1, 2), (2, 3), (3, 1)))], A(320, 225, 320, 262, color=RED), cells(320, 305, [1, 1, 2, 2, 2, 3], 70, 62), T(320, 368, "say, sonra diz", 28)),
    "taban sıralaması": lambda: ([(T(115 + i * 205, 60, t, 28, RED), [B(115 + i * 205, 115 + j * 66, 120, 56, v, GOLD if i == 2 else MINT, size=32) for j, v in enumerate(vs)]) for i, (t, vs) in enumerate((("birler", ["42", "13", "25"]), ("onlar", ["13", "25", "42"]), ("sıralı", ["13", "25", "42"])))], A(185, 180, 250, 180), A(390, 180, 455, 180), T(320, 330, "basamak basamak sırala", 30)),
    "kararlı sıralama": lambda: ([B(125 + i * 130, 95, 110, 70, t, c, size=32) for i, (t, c) in enumerate((("5 a", GOLD), ("3", MINT), ("5 b", GOLD), ("1", MINT)))], A(320, 145, 320, 200), [B(125 + i * 130, 245, 110, 70, t, c, size=32) for i, (t, c) in enumerate((("1", MINT), ("3", MINT), ("5 a", GOLD), ("5 b", GOLD)))], T(320, 335, "a yine b'den önce", 32)),
    "topolojik sıralama": lambda: (akis("çorap", "ayakkabı", "dışarı", y=170, size=34), T(320, 70, "önce gereken, önce gelir", 32), T(320, 290, "işler doğru sırada", 30, MID)),
    "en küçük kapsayan ağaç": lambda: (graf({"A": (120, 80), "B": (420, 80), "C": (120, 280), "D": (420, 280)}, [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"), ("A", "D")], hi="ABCD", hiedge=[("A", "B"), ("A", "C"), ("C", "D")], r=36), [T(x, y, t, 30, c) for x, y, t, c in ((270, 50, "2", RED), (85, 180, "1", RED), (270, 312, "3", RED), (455, 180, "8", MID), (300, 165, "7", MID))], T(555, 180, "toplam\n6", 32, RED)),
    "geri izleme": lambda: (graf({"a": (90, 190, "başla"), "b": (290, 90, " "), "c": (290, 290, " "), "e": (520, 290, "çıkış")}, [("a", "b"), ("a", "c"), ("c", "e")], hi=("e",), hiedge=[("a", "c"), ("c", "e")], r=44), L(334, 90, 440, 90, color=MID), no(470, 90, 22), A(235, 70, 120, 128, color=INK), T(130, 60, "geri dön", 28)),
    "kaba kuvvet": lambda: ([(B(90 + i * 115, 150, 96, 80, t, GOLD if i == 4 else GRAY, INK if i == 4 else MID, 32), (ok if i == 4 else no)(90 + i * 115, 235, 20)) for i, t in enumerate(["000", "001", "002", "003", "004"])], T(320, 60, "hepsini tek tek dene", 34), T(320, 325, "basit ama yavaş", 30, MID)),
    "memoizasyon": lambda: (B(150, 100, 200, 80, "f(5) = ?", size=34), A(255, 100, 360, 100, color=RED), T(308, 65, "hesapla", 26, RED), B(480, 100, 200, 80, "120", GOLD, size=38), A(480, 145, 480, 215), db(480, 280, 170, 70, "f(5)=120"), B(150, 280, 200, 80, "f(5) = ?", size=34), A(385, 280, 255, 280, color=TEAL), T(320, 250, "hazır", 28, TEAL), T(150, 350, "ikinci kez", 26, MID)),
    "NP tam problem": lambda: (T(160, 65, "çözümü bul", 34), saat(160, 170, 62), T(160, 280, "çok uzun", 32, RED), L(320, 50, 320, 300, color=MID), T(480, 65, "çözümü kontrol et", 32), ok(480, 175, 52), T(480, 280, "hızlı", 32, TEAL)),
    "döngü değişmezi": lambda: (halka(["tur 1", "tur 2", "tur 3"], w=130, r=125, y=200), B(320, 205, 130, 66, "kural", GOLD, size=30), T(545, 60, "her turda\ndoğru", 30, TEAL), ok(545, 130, 24)),
}


def ciz(term):
    global d
    img = Image.new("RGB", (640 * S, 400 * S), WHITE)
    d = ImageDraw.Draw(img)
    R[term]()
    return img.resize(OUT, Image.LANCZOS)


if __name__ == "__main__":
    secilen = sys.argv[1:] or list(R)
    for term in secilen:
        ciz(term).quantize(64).save(FOLDER / dosya_adi(term), optimize=True)
    print(len(secilen), "görsel çizildi")

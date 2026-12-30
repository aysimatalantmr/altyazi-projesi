"""İngilizce terimlerin Türkçe okunuşunu yazılışından türetir ("stack" -> stek, steck, sitek).

Ses tanıma, derste okunuşuyla söylenen İngilizce kelimeyi çoğu zaman duyduğu gibi yazar.
Tek tek okunuş listesi tutmak yerine her harf öbeğinin alabileceği Türkçe yazımlar
bir düzenli ifadeye çevrilir; sözlüğe eklenen yeni terimler de kendiliğinden kapsanır.
"""
from __future__ import annotations

import re
from functools import lru_cache

# (harf öbeği, olası yazımlar). Uzun öbekler önce denenir; "$" kelime sonu, "^" kelime başı demektir.
_RULES: list[tuple[str, str]] = [
    ("tion$", "[şs][ıi]?[oı]?n"), ("tion", "[şs][ıi]?[oı]?n"), ("sion", "[şjs][ıi]?[oı]?n"),
    ("ture$", "ç[ıiu]r|ç[eö]r"), ("ough", "o|af|u"), ("augh", "o"), ("igh", "ay"), ("eigh", "ey"),
    ("^kn", "n"), ("^wr", "r"), ("^ps", "ps|s"), ("^psy", "say"),
    ("tch", "ç"), ("sch", "sk|ş"), ("ck", "k|ck"), ("ch", "ç|k|ş"), ("sh", "ş"), ("ph", "f"), ("th", "t|d|th"),
    ("wh", "v|w"), ("qu", "kv|kw|ku|kü|k"), ("gh", "g|"), ("dg", "c"), ("ng$", "ng|nk|n"),
    ("que$", "k"), ("ueue$", "yu|u|ü"), ("ce$", "s"), ("se$", "s|z"), ("ge$", "c|ç|j"), ("gue$", "g"), ("le$", "[ıi]?l"),
    ("ey$", "i|ey"), ("ay", "ey|ay"), ("ai", "ey|e"), ("au", "o|a"), ("aw", "o|av"), ("ea", "i|e|ey|ya"),
    ("ee", "i"), ("ei", "i|ey"), ("eu", "yu|u|ö"), ("ew", "yu|u"), ("ie", "i|ay|ay[ıie]"), ("iew", "yu|iv|yuv"), ("ia", "ya|ı|i|iya|ay[ıa]"), ("ign", "ayn|ign"), ("oa", "o"), ("oi", "oy|oyı|oi"),
    ("oo", "u|o"), ("ou", "au|av|a|u"), ("ow", "au|av|o|ov"), ("oy", "oy"), ("ui", "u|i|ui"), ("ue$", "yu|u|ü"),
    ("ear", "ör|er|[iı]r|ir"), ("are$", "er|eyr"), ("ure$", "yur|ur|[ıi]r|ör"), ("ire$", "ay[ıi]?r"), ("ore$", "or"),
    ("ere$", "ir|er"), ("er", "[ıi]r|er|ör"), ("ir", "ör|ir|ır"), ("ur", "ör|ur|ır"), ("or", "or|ır|ör"), ("ar", "ar|er|[ıi]r"),
    ("a", "a|e|ey|o|ı|i"), ("e$", "|e"), ("ed$", "d|t|[ıi]d|ed"), ("es$", "s|z|[ıi]z|[ıi]s|es"), ("e", "e|i|ı|"),
    ("i", "i|ı|ay"), ("o", "o|a|ı|ov"), ("u", "a|u|ü|yu|ı|ö|o"), ("y$", "i|ay"), ("^y", "y"), ("y", "i|ay|y"),
    ("ci", "si|say|sı|ş"), ("ce", "se|si|s"), ("cy", "si|say"), ("ge", "ce|ge|ci|c"), ("gi", "ci|gi|cay"),
    ("b", "b|p"), ("c", "k|c"), ("d", "d|t"), ("f", "f"), ("g", "g|c|k"), ("h", "h"), ("j", "c|j"), ("k", "k"),
    ("l", "l"), ("m", "m"), ("n", "n"), ("p", "p|b"), ("q", "k"), ("r", "r"), ("s", "s|z"), ("t", "t|d"),
    ("v", "v"), ("w", "v|w"), ("x", "ks|x|gz"), ("z", "z|s"),
]
_RULES.sort(key=lambda r: -len(r[0].strip("^$")) * 2 - ("^" in r[0] or "$" in r[0]))

_LETTERS = {  # büyük harfli kısaltmalar: İngilizce ya da Türkçe harf adlarıyla okunur
    "a": "ey|a", "b": "bi|be", "c": "si|ce", "d": "di|de", "e": "i|e", "f": "ef|fe", "g": "ci|ge", "h": "eyç|he",
    "i": "ay|i", "j": "cey|je", "k": "key|ke|ka", "l": "el|le", "m": "em|me", "n": "en|ne", "o": "o", "p": "pi|pe",
    "q": "kyu|kü|ku", "r": "ar|re", "s": "es|se", "t": "ti|te", "u": "yu|u", "v": "vi|ve", "w": "dabılyu|dabılyuu",
    "x": "eks|iks", "y": "vay|ye", "z": "zed|ze",
}


def _body(word: str) -> str:
    word = re.sub(r"([bcdfghjklmnpqrstvwxz])\1", r"\1", word)  # çift ünsüz tek okunur
    out, i = [], 0
    while i < len(word):
        for rule, sounds in _RULES:
            key = rule.strip("^$")
            if not word.startswith(key, i) or (rule[0] == "^" and i) or (rule[-1] == "$" and i + len(key) != len(word)):
                continue
            out.append(f"(?:{sounds})")
            i += len(key)
            break
        else:
            return ""  # İngilizce olmayan harf
        if i == 1 and word[0] == "s" and len(word) > 1 and word[1] in "tpkclmn":
            out.append("[ıi]?")  # stack -> sıtek
    return "".join(out)


@lru_cache(maxsize=4096)
def spoken_pattern(word: str, acronym: bool = False) -> re.Pattern | None:
    """Kelimenin olası okunuşlarını (eksiz) eşleyen desen."""
    if not re.fullmatch(r"[a-z]{3,}", word):
        return None
    body = "".join(f"(?:{_LETTERS[c]})" for c in word) if acronym else _body(word)
    return re.compile(body) if body else None


def spoken_suffix(heard: str, pattern: re.Pattern, suffix_ok) -> str | None:
    """`heard` bu kelimenin okunuşuysa aldığı eki ("stekin" -> "in", eksizse ""), değilse None döndürür."""
    # Desen birden çok yerde bitebilir; en uzun geçerli ek, kelimenin kendisini bozmadan ayrılır
    for cut in range(3, len(heard) + 1):
        if suffix_ok(heard[cut:]) and pattern.fullmatch(heard[:cut]):
            return heard[cut:]
    return None

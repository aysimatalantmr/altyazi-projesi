"""Sunucu açılırken konuşma tanımayı arka planda hazırlar.

Aksi hâlde modeller ilk "Başlat"ta, Türkçe kök bulucu da ilk cümlede yükleniyor ve
dersin başı onlarca saniye gecikiyordu. Hiçbir şey indirmez: model bilgisayarda yoksa atlar.
"""
from __future__ import annotations

import logging
import threading
import time

import numpy as np
from django.conf import settings

logger = logging.getLogger("asr.warmup")

_started = False
_lock = threading.Lock()


def models_are_local() -> bool:
    from faster_whisper.utils import download_model

    cfg = settings.ASR
    sizes = [cfg["MODEL_SIZE"]]
    if cfg["PARTIALS"] and cfg["PARTIAL_MODEL_SIZE"]:
        sizes.append(cfg["PARTIAL_MODEL_SIZE"])
    try:
        for size in sizes:
            download_model(size, local_files_only=True, cache_dir=cfg["MODEL_DIR"])
    except Exception:
        return False
    return True


def _warm_speech():
    from .transcriber import build_prompt, get_partial_transcriber, get_transcriber

    if not models_are_local():
        logger.warning("Whisper modeli bilgisayarda yok; ön hazırlık atlandı (python manage.py asr_hazirla)")
        return
    # İlk çözümleme belirgin biçimde yavaştır; onu da ders başlamadan yap
    noise = np.random.default_rng(0).normal(0, 0.01, 16000 * 2).astype(np.float32)
    prompt = build_prompt("Ders", [])
    get_transcriber().transcribe(noise, prompt, True)
    if settings.ASR["PARTIALS"]:
        get_partial_transcriber().transcribe(noise, prompt, False)


def _warm_glossary():
    from django.db import connection

    from glossary.matcher import get_patterns, warm_up
    from glossary.models import Domain

    warm_up()
    try:
        for pk in list(Domain.objects.values_list("pk", flat=True)):
            get_patterns(pk)
    finally:
        connection.close()


def run():
    started = time.monotonic()
    for step in (_warm_speech, _warm_glossary):
        try:
            step()
        except Exception:  # ön hazırlık başarısızsa ders yine de başlayabilmeli
            logger.exception("Ön hazırlık adımı başarısız: %s", step.__name__)
    logger.info("Konuşma tanıma kullanıma hazır (%.1f sn)", time.monotonic() - started)


def start():
    """Süreç başına bir kez arka planda çalışır; ASR_WARMUP=false ile kapanır."""
    global _started
    with _lock:
        if _started or not settings.ASR["WARMUP"]:
            return
        _started = True
    threading.Thread(target=run, name="asr-warmup", daemon=True).start()

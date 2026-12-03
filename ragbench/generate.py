"""Panggil LLM lewat API OpenAI-compatible, konfigurasi dari .env.

Tanpa library tambahan: cukup urllib. Kalau .env belum diisi, `LLM.siap`
bernilai False dan pemanggil bisa mundur ke mode ekstraktif (tanpa LLM).
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

from .data import ROOT

ENV_DEFAULT = ROOT / ".env"


def muat_env(path: Path = ENV_DEFAULT) -> dict[str, str]:
    """Parser .env sederhana: komentar, kutip, dan ${VAR} didukung."""
    if not path.exists():
        return {}
    hasil: dict[str, str] = {}
    for baris in path.read_text(encoding="utf-8").splitlines():
        baris = baris.strip()
        if not baris or baris.startswith("#") or "=" not in baris:
            continue
        kunci, nilai = baris.split("=", 1)
        hasil[kunci.strip()] = nilai.strip().strip('"').strip("'")

    for kunci, nilai in list(hasil.items()):
        hasil[kunci] = re.sub(r"\$\{(\w+)\}", lambda m: hasil.get(m.group(1), ""), nilai)
    return hasil


class LLM:
    def __init__(self, model: str | None = None, env: dict[str, str] | None = None):
        env = muat_env() if env is None else env
        self.key = (
            env.get("ALIBABA_TOKEN_PLAN_API_KEY")
            or env.get("DASHSCOPE_API_KEY")
            or os.environ.get("OPENAI_API_KEY", "")
        )
        self.base = (
            env.get("ALIBABA_TOKEN_PLAN_BASE_URL")
            or env.get("DASHSCOPE_BASE_URL")
            or os.environ.get("OPENAI_BASE_URL", "")
        ).rstrip("/")
        self.model = model or env.get("LLM_MODEL") or env.get("DASHSCOPE_MODEL") or "qwen3.7-plus"

    @property
    def siap(self) -> bool:
        return bool(self.key and self.base)

    def tanya(self, pesan: str, sistem: str | None = None, suhu: float = 0.2,
              maks_token: int = 500, timeout: int = 180) -> dict:
        if not self.siap:
            raise RuntimeError("API key / base URL belum ada di .env")

        isi = []
        if sistem:
            isi.append({"role": "system", "content": sistem})
        isi.append({"role": "user", "content": pesan})
        data = json.dumps({
            "model": self.model,
            "messages": isi,
            "temperature": suhu,
            "max_tokens": maks_token,
        }).encode()

        req = urllib.request.Request(
            f"{self.base}/chat/completions",
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.key}",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                jawab = json.load(r)
        except urllib.error.HTTPError as exc:
            pesan_error = exc.read().decode("utf-8", "ignore")[:300]
            raise RuntimeError(f"HTTP {exc.code}: {pesan_error}") from exc

        pilihan = jawab["choices"][0]["message"]["content"]
        pakai = jawab.get("usage", {})
        return {
            "teks": pilihan.strip(),
            "token_masuk": pakai.get("prompt_tokens"),
            "token_keluar": pakai.get("completion_tokens"),
            "model": jawab.get("model", self.model),
        }
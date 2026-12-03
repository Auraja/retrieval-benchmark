"""Dense retrieval: kalimat -> vektor -> cosine similarity.

Model: all-indo-e5-small-v4 (E5 kecil untuk bahasa Indonesia, ~118 juta
parameter). Dijalankan lewat onnxruntime, tanpa torch.

Catatan penting untuk E5: dokumen diberi awalan "passage: " dan query
"query: ". Tanpa itu skornya turun banyak.
"""

from __future__ import annotations

import hashlib
import time
from pathlib import Path

import numpy as np

from .data import FOLDER_INDEX
from .hf_onnx import ModelONNX

MODEL_DEFAULT = "LazarusNLP/all-indo-e5-small-v4"


class Encoder:
    def __init__(self, nama: str = MODEL_DEFAULT, verbose: bool = True):
        self.nama = nama
        self.model = ModelONNX(nama, verbose=verbose)
        # E5 dilatih dengan awalan; model lain tidak perlu.
        self.pakai_awalan = "e5" in nama.lower()

    @property
    def slug(self) -> str:
        return self.nama.replace("/", "__")

    def _awali(self, teks: list[str], jenis: str) -> list[str]:
        if not self.pakai_awalan:
            return teks
        awalan = "query: " if jenis == "query" else "passage: "
        return [awalan + t for t in teks]

    def _varians(self, keluaran: list[np.ndarray]) -> np.ndarray:
        """Ambil output 3D (satu vektor per token)."""
        for arr in keluaran:
            if arr.ndim == 3:
                return arr
        raise ValueError("model tidak mengeluarkan last_hidden_state")

    def encode(self, teks: list[str], jenis: str = "passage", batch: int = 16) -> np.ndarray:
        """Mean pooling (abaikan padding) lalu L2 normalisasi."""
        teks = self._awali(teks, jenis)
        hasil = []
        for i in range(0, len(teks), batch):
            potong = teks[i:i + batch]
            enc = self.model.tok.encode_batch(potong)
            hidden = self._varians(self.model.jalankan(enc))
            mask = np.array([e.attention_mask for e in enc], dtype=np.float32)[..., None]
            vec = (hidden * mask).sum(1) / np.clip(mask.sum(1), 1e-9, None)
            vec /= np.clip(np.linalg.norm(vec, axis=1, keepdims=True), 1e-9, None)
            hasil.append(vec.astype(np.float32))
        return np.concatenate(hasil, axis=0)


class DenseIndex:
    """Index vektor dokumen + pencarian cosine, cache di disk."""

    def __init__(self, dokumen: dict[str, str], encoder: Encoder,
                 folder: Path = FOLDER_INDEX, verbose: bool = True):
        self.encoder = encoder
        self.ids = list(dokumen)
        gabungan = "\u0000".join(self.ids) + "\u0001" + "\u0000".join(dokumen[k] for k in self.ids)
        sidik = hashlib.sha1(gabungan.encode()).hexdigest()[:10]
        self.path = folder / f"{encoder.slug}-{sidik}.npz"
        self.path.parent.mkdir(parents=True, exist_ok=True)

        if self.path.exists():
            with np.load(self.path) as arsip:
                self.vektor = arsip["vektor"]
            if verbose:
                print(f"[index] pakai cache {self.path.name} {self.vektor.shape}")
        else:
            mulai = time.perf_counter()
            self.vektor = encoder.encode([dokumen[k] for k in self.ids], "passage")
            np.savez_compressed(self.path, vektor=self.vektor)
            if verbose:
                print(f"[index] dibuat {self.path.name} {self.vektor.shape} "
                      f"dalam {time.perf_counter() - mulai:.1f}s")

    def rank(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        q = self.encoder.encode([query], "query")[0]
        skor = self.vektor @ q
        urut = np.argsort(-skor)[:k]
        return [(self.ids[i], float(skor[i])) for i in urut]
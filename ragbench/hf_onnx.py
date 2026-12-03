"""Unduh model HuggingFace versi ONNX dan jalankan dengan onnxruntime.

Kenapa ONNX, bukan transformers + torch?
- torch sudah terpasang di mesin ini, tapi versi transformers global bisa
  bentrok dengan huggingface-hub. ONNX melepas ketergantungan itu.
- Yang dibutuhkan hanya onnxruntime + tokenizers (dua-duanya sudah ada).
- Ukuran model sama, kecepatan inferensi di CPU biasanya sedikit lebih baik.

Model disimpan di data/model/<nama-repo>/ (model.onnx + tokenizer.json),
diunduh sekali dan dipakai ulang.
"""

from __future__ import annotations

import os
import shutil
import urllib.request
from pathlib import Path

import numpy as np
from tokenizers import Tokenizer

from .data import ROOT

FOLDER_MODEL = ROOT / "data" / "model"
URL = "https://huggingface.co/{repo}/resolve/main/{berkas}"


def unduh_model(repo: str, berkas: tuple[str, ...], verbose: bool = True) -> Path:
    folder = FOLDER_MODEL / repo.replace("/", "__")
    folder.mkdir(parents=True, exist_ok=True)
    for nama in berkas:
        target = folder / Path(nama).name
        if target.exists() and target.stat().st_size > 1_000_000:
            continue
        if verbose:
            print(f"[unduh] {repo}/{nama} (~{target.name}) ...", flush=True)
        tmp = target.with_suffix(target.suffix + ".part")
        req = urllib.request.Request(
            URL.format(repo=repo, berkas=nama),
            headers={"User-Agent": "retrieval-benchmark/0.2"},
        )
        with urllib.request.urlopen(req, timeout=120) as r, tmp.open("wb") as f:
            total = int(r.headers.get("Content-Length") or 0)
            sudah, lapor = 0, 0
            while True:
                blok = r.read(1 << 20)
                if not blok:
                    break
                f.write(blok)
                sudah += len(blok)
                if verbose and sudah - lapor >= 100 << 20:
                    lapor = sudah
                    persen = f" ({sudah / total:.0%})" if total else ""
                    print(f"   {sudah / 1e6:.0f} MB{persen}", flush=True)
        shutil.move(tmp, target)
        if verbose:
            print(f"[unduh] selesai {target.name} "
                  f"({target.stat().st_size / 1e6:.0f} MB)", flush=True)
    return folder


class ModelONNX:
    """Satu file ONNX + tokenizer-nya. Input nama disesuaikan otomatis."""

    def __init__(self, repo: str, verbose: bool = True):
        self.repo = repo
        folder = unduh_model(repo, ("onnx/model.onnx", "tokenizer.json"), verbose=verbose)
        self.nama_input: list[str] = []

        import onnxruntime as ort

        self.sesi = ort.InferenceSession(
            str(folder / "model.onnx"), providers=["CPUExecutionProvider"]
        )
        self.nama_input = [i.name for i in self.sesi.get_inputs()]
        self.nama_output = [o.name for o in self.sesi.get_outputs()]

        self.tok = Tokenizer.from_file(str(folder / "tokenizer.json"))
        self.tok.enable_truncation(max_length=512)
        self.tok.enable_padding()

    def jalankan(self, batch: list) -> list[np.ndarray]:
        ids = np.array([e.ids for e in batch], dtype=np.int64)
        mask = np.array([e.attention_mask for e in batch], dtype=np.int64)
        feed = {"input_ids": ids, "attention_mask": mask}
        if "token_type_ids" in self.nama_input:
            feed["token_type_ids"] = np.array([e.type_ids for e in batch], dtype=np.int64)
        feed = {k: v for k, v in feed.items() if k in self.nama_input}
        return self.sesi.run(None, feed)
"""Where every file comes from: its authors' URL at a pinned commit or revision, and the sha256 of the file that is read.

A file is downloaded once into ~/.cache/inola-evals/quote_sets/ (an archive is unpacked there) and checked against its sha256 on every load;
a file that differs is refused, never read. Nothing is stored in this repository.
"""
from __future__ import annotations

import hashlib
import shutil
import tarfile
import urllib.request
import zipfile
from pathlib import Path

CACHE = Path.home() / ".cache" / "inola-evals" / "quote_sets"

XQUAD = "https://raw.githubusercontent.com/google-deepmind/xquad/7d30520c717524000f0d9d2f9c10a069acd9d285/xquad.{}.json"
MULTISPAN = "https://raw.githubusercontent.com/haonan-li/MultiSpanQA/07f8b02340fd07d28fa15956720f92a6f61ba70a/data/{}/valid.json"
HF = "https://huggingface.co/datasets/{}/resolve/{}/{}"

# name -> (url, member inside the archive or None, sha256 of the file that is read)
FILES = {
    "squad2": ("https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json", None,
               "80a5225e94905956a6446d296ca1093975c4d3b3260f1d6c8f68bc2ab77182d8"),
    "multispanqa": (MULTISPAN.format("MultiSpanQA_data"), None, "9cbb0cfcc88ecbc2cbd6db699676de91b0d6fff11f60d3b9c5472a4f68e1f55a"),
    "multispanqa_expand": (MULTISPAN.format("MultiSpanQA_expand_data"), None, "0d988465b25de7b18e39714f291440dbdb8f04a528da6d4e64715a3d6b3f7ff1"),
    "qasper": ("https://qasper-dataset.s3.us-west-2.amazonaws.com/qasper-test-and-evaluator-v0.3.tgz", "qasper-test-v0.3.json",
               "6e29ad410e6e39aa1936017fb965b30a20eb2e7751997f55b97c9d281aa884e5"),
    "cuad": ("https://github.com/TheAtticusProject/cuad/raw/67faa0e6023b04fcaae6cc09497ab00e5d63a2a2/data.zip", "test.json",
             "007b6a40b0c65247f881627375c3d2e9b6aeeb5dfa89957494feed0765a1a073"),
    "quoref": ("https://quoref-dataset.s3-us-west-2.amazonaws.com/train_and_dev/quoref-train-dev-v0.1.zip", "quoref-dev-v0.1.json",
               "7ce660aba76c4bb6daabffacaeb1ab7b0a39cbf1d8a9c4e4436d35c9e2e8fdd2"),
    "drop": ("https://ai2-public-datasets.s3.amazonaws.com/drop/drop_dataset.zip", "drop_dataset_dev.json",
             "f25f09a9e939e946dbb37799b3b3e2c2a9f7416e524017cc4a79780f2ba6edca"),
    "hotpotqa": (HF.format("hotpotqa/hotpot_qa", "1908d6afbbead072334abe2965f91bd2709910ab", "distractor/validation-00000-of-00001.parquet"), None,
                 "c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6"),
    "tydi_goldp": (HF.format("google-research-datasets/tydiqa", "da78f23f9119363459acbaf46bf89426ff26c259",
                             "secondary_task/validation-00000-of-00001.parquet"), None,
                   "38760fbfc8fa4d0765026d56cfbb65a39231ad8cf5afef40f9c962a26bd3f94d"),
    **{f"xquad_{lang}": (XQUAD.format(lang), None, sha) for lang, sha in {
        "ar": "abdabd7afed5c635d99cca0f3f0d0c9d9ed0bc77451e963c2e4e0638c29e486d", "de": "990b5d746746ed65ed4702ea5f35f99ffa4e2f1c390c07d003642acd937916f9",
        "el": "821cf0f88e73fa258fd2f548b19b6ec39f7025059e16f6f9fc8cd797c9c3663e", "en": "e4c57d1c9143aaa1c5d265ba5987a65f4e69528d2a98f29d6e75019b10344f29",
        "es": "dcbae93ec3a9f4b9e78fd834a171d6f96c1a875e10e15b7530b7e4ef4971e37e", "hi": "df2cce3532b37e9beb8979704b5c9a4bf874358f105395a298b89427b43b9d24",
        "ro": "94f8d54e93ad2b7dd2e76dd921a666b5b8eff2d4379df9f179c42b445f09643f", "ru": "208d5b1aa154c52b1b5c5eda16281e455e8fd198cdb9af3f469f0d6037d973bf",
        "th": "5cdda11d0e1e075f7872abf4e6ae830388ce7f617964d542308e9ae4257e0f43", "tr": "92179a564774b7696100d144c1e10870d0a966b6fccbdd254a65b9d2ab1971cc",
        "vi": "f619a1eb11fb42d3ab0834259e488a65f585447ef6154437bfb7199d85161a04", "zh": "691d0b3359bc6b8faa8de931dfdfe21d50a65861ae348e32a0d1a0190b0c8835",
    }.items()},
    **{f"mlqa_{lang}": ("https://dl.fbaipublicfiles.com/MLQA/MLQA_V1.zip", f"dev-context-{lang}-question-{lang}.json", sha) for lang, sha in {
        "ar": "804d8e1a5355486d837432af08c68e33cf4ea16361142775f0ba700bcde91b40", "de": "c60546f273b3951da2e1fcad1f078d9d422f02b0a49e31fdeca41f6bd48e4b2e",
        "en": "85e0b48afa438f2938b6d74f3896133c87cb5f96e68d5280c5a36f67a6c56ab1", "es": "e9f057ed81a6ca652eda2f610a66d06cc9fe0944c0c3efd854fab1b60b6a687a",
        "hi": "36034fc6df13ee8955663550aa6ba014811094155c5392eb62014e4b02ffb391", "vi": "51ad1550db566e224e5ac8c149234d022bac92a68c32e38b4c3c83fc31e34e81",
        "zh": "8fad23a8bb5618361209c04313218eff96139682006ff533f8533eb3f2691486",
    }.items()},
}


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _download(url: str, to: Path) -> None:
    to.parent.mkdir(parents=True, exist_ok=True)
    part = to.with_suffix(to.suffix + ".part")
    with urllib.request.urlopen(url, timeout=600) as r, open(part, "wb") as f:
        shutil.copyfileobj(r, f)
    part.rename(to)


def _unpack(archive: Path, member: str, to: Path) -> None:
    """The archive member whose file name is `member` (wherever it sits inside) -> `to`."""
    if archive.name.endswith((".tgz", ".tar.gz")):
        with tarfile.open(archive) as t:
            m = next((m for m in t.getmembers() if m.isfile() and Path(m.name).name == member), None)
            src = t.extractfile(m) if m else None
            if src is None:
                raise FileNotFoundError(f"{member} is not in {archive.name}")
            with src, open(to, "wb") as f:
                shutil.copyfileobj(src, f)
        return
    with zipfile.ZipFile(archive) as z:
        name = next((n for n in z.namelist() if Path(n).name == member), None)
        if name is None:
            raise FileNotFoundError(f"{member} is not in {archive.name}")
        with z.open(name) as src, open(to, "wb") as f:
            shutil.copyfileobj(src, f)


def fetch(name: str) -> Path:
    """The verified local path of a set's file, downloaded (and unpacked) on first use."""
    url, member, sha = FILES[name]
    download = CACHE / "downloads" / hashlib.sha256(url.encode()).hexdigest()[:12] / url.rsplit("/", 1)[1]      # one file per URL
    path = CACHE / name / (member or download.name)
    if not path.exists():
        if not download.exists():
            print(f"downloading {url}", flush=True)
            _download(url, download)
        path.parent.mkdir(parents=True, exist_ok=True)
        if member:
            _unpack(download, member, path)
        else:
            shutil.copyfile(download, path)
    got = _sha256(path)
    if got != sha:
        raise SystemExit(f"refused: {path} has sha256 {got}, the pinned file is {sha} (remove it to download again)")
    return path

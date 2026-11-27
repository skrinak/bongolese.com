"""G2P bake-off for Bongolese M0 (spike S1).

Compares eSpeak NG, Epitran and CharsiuG2P against WikiPron on ten languages and
writes a dated scorecard to decisions/evals/.

Prerequisites
    brew install espeak-ng
    WikiPron TSVs and CC-CEDICT in scratch/wikipron/ (see DATA below; download
    with curl from raw.githubusercontent.com/CUNY-CL/wikipron/master/data/scrape/tsv/
    and www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz)
    Flite's lex_lookup on PATH for Epitran English: clone festvox/flite into
    scratch/flite-src, ./configure && make, then make lex_lookup in testsuite/

Run from the repository root
    PATH="$PWD/scratch/flite-src/testsuite:$PATH" \\
        uv run --project utils/g2p_bakeoff utils/g2p_bakeoff/bakeoff.py

Options
    --words N     words sampled per language (default 500)
    --seed S      sampling seed (default 20261127)
    --out PATH    output file (default decisions/evals/<today>-g2p-bakeoff.md,
                  with -2, -3 appended if it already exists)
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import importlib.metadata as md
import json
import logging
import random
import shutil
import subprocess
import sys
import time
import unicodedata
import urllib.request
import warnings
from dataclasses import dataclass, field
from pathlib import Path

warnings.filterwarnings("ignore")

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "scratch" / "wikipron"
CHARSIU_MODEL = "charsiu/g2p_multilingual_byT5_tiny_16_layers_100"
CHARSIU_TOKENIZER = "google/byt5-small"


@dataclass(frozen=True)
class Lang:
    name: str
    covers: str
    wikipron: str
    espeak: str | None
    epitran: str | None
    charsiu: str | None


LANGS = [
    Lang("English (US)", "English", "eng_latn_us_broad", "en-us", "eng-Latn", "eng-us"),
    Lang("Spanish (Castilian)", "Spanish", "spa_latn_ca_broad", "es", "spa-Latn", "spa"),
    Lang("French", "French", "fra_latn_broad", "fr-fr", "fra-Latn", "fra"),
    Lang("Yorùbá", "tonal", "yor_latn_broad", None, "yor-Latn", None),
    Lang("Zulu", "clicks", "zul_latn_broad", None, "zul-Latn", None),
    Lang("Arabic (MSA)", "abjad", "ara_arab_broad", "ar", "ara-Arab", "ara"),
    Lang("Mandarin", "Mandarin", "cmn_hani_standard_broad", "cmn", "cmn-Hant", "zho-t"),
    Lang("Japanese (hiragana)", "Japanese", "jpn_hira_narrow", "ja", "jpn-Hira", None),
    Lang("Hindi", "Hindi", "hin_deva_broad", "hi", "hin-Deva", "hin"),
    Lang("Swahili", "Swahili", "swa_latn_broad", "sw", "swa-Latn", None),
]

STRESS = {"ˈ", "ˌ"}
LENGTH = {"ː", "ˑ", "̆"}
TIE = {"͡", "͜", "‍"}
TONE_DIACRITICS = {
    "̀", "́", "̂", "̄", "̋", "̌", "̏",
    "᷄", "᷅", "᷆", "᷇", "᷈", "᷉",
}
TONE_LETTERS = {chr(c) for c in range(0x02E5, 0x02EA)}
DIGITS = set("0123456789") | set("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁽⁾")
DROP = set(" .‿-|‖()[]/")
NORMALISE_STRIPS = STRESS | LENGTH | TIE | TONE_DIACRITICS | TONE_LETTERS | DIGITS
FOLD_KEEP = {"\u0303"}
FOLD_MAP = {"g": "\u0261", "\u207f": "n", "\u1d5d": ""}


def fold(ipa: str) -> str:
    s = unicodedata.normalize("NFD", ipa)
    s = "".join(FOLD_MAP.get(ch, ch) for ch in s)
    return "".join(ch for ch in s if not unicodedata.combining(ch) or ch in FOLD_KEEP)


def segment(ipa: str, normalise: bool, folded: bool = False) -> list[str]:
    s = unicodedata.normalize("NFD", ipa)
    if folded:
        s = fold(s)
    if normalise:
        s = "".join(ch for ch in s if ch not in NORMALISE_STRIPS)
    tokens: list[str] = []
    join_next = False
    for ch in s:
        if ch in DROP:
            join_next = False
            continue
        if ch in STRESS:
            tokens.append(ch)
            join_next = False
            continue
        if ch in TONE_LETTERS or ch in DIGITS:
            if tokens and all(c in TONE_LETTERS or c in DIGITS for c in tokens[-1]):
                tokens[-1] += ch
            else:
                tokens.append(ch)
            join_next = False
            continue
        if ch in TIE:
            if tokens:
                tokens[-1] += ch
            join_next = True
            continue
        attaches = unicodedata.combining(ch) > 0 or unicodedata.category(ch) == "Lm" or ch in LENGTH
        if tokens and (attaches or join_next):
            tokens[-1] += ch
            join_next = False
            continue
        tokens.append(ch)
        join_next = False
    return [unicodedata.normalize("NFC", t) for t in tokens]


def edit_distance(a: list[str], b: list[str]) -> int:
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y))
        prev = cur
    return prev[-1]


def load_sample(lang: Lang, n: int, seed: int) -> tuple[list[str], dict[str, list[str]], int]:
    prons: dict[str, list[str]] = {}
    with open(DATA / f"{lang.wikipron}.tsv", encoding="utf-8") as fh:
        for row in csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE):
            if len(row) >= 2 and row[0] and row[1]:
                prons.setdefault(row[0], []).append(row[1].replace(" ", ""))
    words = sorted(prons)
    sample = random.Random(seed).sample(words, min(n, len(words)))
    return sample, prons, len(words)


@dataclass
class Score:
    supported: bool
    words: int = 0
    produced: int = 0
    switched: int = 0
    dist_raw: int = 0
    len_raw: int = 0
    dist_norm: int = 0
    len_norm: int = 0
    exact_norm: int = 0
    dist_fold: int = 0
    len_fold: int = 0
    seconds: float = 0.0
    examples: list[tuple[str, str, str]] = field(default_factory=list)
    note: str = ""


def score(words: list[str], refs: dict[str, list[str]], hyps: list[str], seconds: float, switched: int = 0) -> Score:
    sc = Score(True, words=len(words), seconds=seconds, switched=switched)
    for w, h in zip(words, hyps):
        if h.strip():
            sc.produced += 1
        best = None
        for r in refs[w]:
            rr, rn = segment(r, False), segment(r, True)
            hr, hn = segment(h, False), segment(h, True)
            rf, hf = segment(r, True, True), segment(h, True, True)
            cand = (edit_distance(rn, hn), len(rn), edit_distance(rr, hr), len(rr), edit_distance(rf, hf), len(rf))
            if best is None or cand[0] * max(best[1], 1) < best[0] * max(cand[1], 1):
                best = cand
        assert best is not None
        sc.dist_norm += best[0]
        sc.len_norm += best[1]
        sc.dist_raw += best[2]
        sc.len_raw += best[3]
        sc.dist_fold += best[4]
        sc.len_fold += best[5]
        if best[4] == 0:
            sc.exact_norm += 1
        if len(sc.examples) < 3:
            sc.examples.append((w, refs[w][0], h))
    return sc


def run_espeak(voice: str, words: list[str]) -> tuple[list[str], float, int]:
    t0 = time.perf_counter()
    out = subprocess.run(
        ["espeak-ng", "-q", "--ipa", "-v", voice],
        input="\n".join(words) + "\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    seconds = time.perf_counter() - t0
    out = [line.strip() for line in out]
    if len(out) != len(words):
        out = [
            subprocess.run(["espeak-ng", "-q", "--ipa", "-v", voice, w], capture_output=True, text=True).stdout.strip()
            for w in words
        ]
        seconds = time.perf_counter() - t0
    switched = sum(1 for h in out if "(" in h)
    cleaned = []
    for h in out:
        keep, depth = [], 0
        for ch in h:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth = max(depth - 1, 0)
            elif depth == 0:
                keep.append(ch)
        cleaned.append("".join(keep))
    return cleaned, seconds, switched


def run_epitran(code: str, words: list[str]) -> tuple[list[str], float]:
    import epitran

    kwargs = {"cedict_file": str(DATA / "cedict.txt")} if code.startswith("cmn-") else {}
    epi = epitran.Epitran(code, **kwargs)
    alt = epitran.Epitran("cmn-Hans", **kwargs) if code == "cmn-Hant" else None
    t0 = time.perf_counter()
    out = []
    for w in words:
        try:
            h = epi.transliterate(w)
            if alt is not None and any("\u4e00" <= ch <= "\u9fff" for ch in h):
                h = alt.transliterate(w)
            out.append(h)
        except Exception:
            out.append("")
    return out, time.perf_counter() - t0


_charsiu: tuple | None = None


def run_charsiu(code: str, words: list[str]) -> tuple[list[str], float]:
    global _charsiu
    import torch
    from transformers import AutoTokenizer, T5ForConditionalGeneration

    if _charsiu is None:
        torch.set_num_threads(4)
        _charsiu = (
            AutoTokenizer.from_pretrained(CHARSIU_TOKENIZER),
            T5ForConditionalGeneration.from_pretrained(CHARSIU_MODEL).eval(),
        )
    tok, model = _charsiu
    out: list[str] = []
    t0 = time.perf_counter()
    with torch.no_grad():
        for i in range(0, len(words), 64):
            batch = [f"<{code}>: {w}" for w in words[i : i + 64]]
            enc = tok(batch, padding=True, add_special_tokens=False, return_tensors="pt")
            gen = model.generate(**enc, num_beams=1, max_length=50)
            out.extend(tok.batch_decode(gen.tolist(), skip_special_tokens=True))
    return out, time.perf_counter() - t0


def environment() -> list[tuple[str, str, str, str]]:
    rows = []
    ver = subprocess.run(["espeak-ng", "--version"], capture_output=True, text=True).stdout.strip()
    voices = subprocess.run(["espeak-ng", "--voices"], capture_output=True, text=True).stdout.splitlines()[1:]
    codes = {line.split()[1] for line in voices if line.split()}
    lic = "unknown"
    if shutil.which("brew"):
        info = subprocess.run(["brew", "info", "--json=v2", "espeak-ng"], capture_output=True, text=True).stdout
        try:
            lic = json.loads(info)["formulae"][0]["license"]
        except (ValueError, KeyError, IndexError):
            pass
    rows.append(("eSpeak NG", ver.split(":")[1].split()[0] if ":" in ver else ver, lic,
                 f"{len(codes)} voice codes (languages and accents) from `espeak-ng --voices`"))
    import epitran

    maps = sorted({p.stem for p in (Path(epitran.__file__).parent / "data" / "map").glob("*.csv")})
    isos = {m.split("-")[0] for m in maps}
    for pkg, note in [
        ("epitran", f"{len(maps)} mapping files covering {len(isos)} ISO 639-3 codes, plus eng-Latn (Flite) and cmn-Hans/Hant (CC-CEDICT)"),
        ("panphon", "segmenter and feature table; not used for scoring here"),
        ("transformers", "runs CharsiuG2P"),
        ("torch", "runs CharsiuG2P"),
    ]:
        meta = md.metadata(pkg)
        rows.append((pkg, md.version(pkg), meta.get("License-Expression") or meta.get("License") or "unknown", note))
    charsiu_langs = "unknown"
    charsiu_lic = "unknown"
    try:
        with urllib.request.urlopen("https://raw.githubusercontent.com/lingjzhu/CharsiuG2P/main/lang_list.txt", timeout=20) as r:
            charsiu_langs = str(len({line.strip() for line in r.read().decode().splitlines() if line.strip()}))
        with urllib.request.urlopen("https://raw.githubusercontent.com/lingjzhu/CharsiuG2P/main/LICENSE", timeout=20) as r:
            first = r.read().decode().strip().splitlines()[0]
            charsiu_lic = "MIT" if "MIT" in first else first
    except OSError:
        pass
    rows.append(("CharsiuG2P", CHARSIU_MODEL, charsiu_lic,
                 f"{charsiu_langs} distinct language codes in the repo's lang_list.txt"))
    return rows


def pct(a: int, b: int) -> str:
    return f"{100 * a / b:.1f}%" if b else "—"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", type=int, default=500)
    ap.add_argument("--seed", type=int, default=20261127)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", force=True)

    today = dt.date.today().isoformat()
    out = args.out
    if out is None:
        base = ROOT / "decisions" / "evals" / f"{today}-g2p-bakeoff"
        out, k = base.with_suffix(".md"), 2
        while out.exists():
            out, k = Path(f"{base}-{k}.md"), k + 1

    has_lex = shutil.which("lex_lookup") is not None
    results: dict[tuple[str, str], Score] = {}
    sizes: dict[str, tuple[int, int]] = {}
    for lang in LANGS:
        words, refs, total = load_sample(lang, args.words, args.seed)
        sizes[lang.name] = (len(words), total)
        logger.info("%s: %d of %d words", lang.name, len(words), total)
        if lang.espeak:
            hyps, secs, sw = run_espeak(lang.espeak, words)
            results[(lang.name, "eSpeak NG")] = score(words, refs, hyps, secs, sw)
        else:
            results[(lang.name, "eSpeak NG")] = Score(False, note="no voice")
        if lang.epitran and (lang.epitran != "eng-Latn" or has_lex):
            hyps, secs = run_epitran(lang.epitran, words)
            results[(lang.name, "Epitran")] = score(words, refs, hyps, secs)
        else:
            results[(lang.name, "Epitran")] = Score(False, note="lex_lookup not on PATH" if lang.epitran else "no mapping")
        if lang.charsiu:
            hyps, secs = run_charsiu(lang.charsiu, words)
            results[(lang.name, "CharsiuG2P")] = score(words, refs, hyps, secs)
        else:
            results[(lang.name, "CharsiuG2P")] = Score(False, note="language not in model")

    engines = ["eSpeak NG", "Epitran", "CharsiuG2P"]
    cmd = "PATH=\"$PWD/scratch/flite-src/testsuite:$PATH\" uv run --project utils/g2p_bakeoff utils/g2p_bakeoff/bakeoff.py"
    if args.words != 500 or args.seed != 20261127:
        cmd += f" --words {args.words} --seed {args.seed}"
    lines = [
        "# Scorecard — text-to-IPA bake-off (M0 spike S1)",
        "",
        f"> **Generated artifact** — produced by `{cmd}` on {today}. Written once, never",
        "> hand-edited; re-running writes a new dated file.",
        "",
        "## Method",
        "",
        f"- Reference: WikiPron TSVs. Up to {args.words} distinct words sampled per language with seed {args.seed}; "
        "where WikiPron lists several pronunciations for a word, the closest one is scored.",
        "- Phone error rate (PER): token edit distance divided by reference length, summed over the sample. "
        "Both sides are segmented by the same rule: a base symbol plus its combining marks and modifier letters is one "
        "token; a tie bar or zero-width joiner joins the next symbol; stress marks are their own token; runs of tone "
        "letters or tone digits are one token; spaces, `.`, `‿`, `-`, `|`, `‖`, brackets and slashes are dropped.",
        "- **Raw PER** keeps everything else. **Normalised PER** first deletes stress marks (ˈ ˌ), length marks "
        "(ː ˑ and the breve ̆), tie bars (͡ ͜) and U+200D, tone diacritics (U+0300 ̀, U+0301 ́, U+0302 ̂, U+0304 ̄, "
        "U+030B ̋, U+030C ̌, U+030F ̏, U+1DC4–U+1DC9), tone letters (˥ ˦ ˧ ˨ ˩) and digits including superscripts.",
        "- **Folded PER** additionally removes every combining diacritic except the nasal tilde (so ̪ ̠ ̞ ̟ ̯ ̩ and "
        "the like go), and maps ASCII `g` to `ɡ`, `ⁿ` to `n` and drops `ᵝ`. It approximates a broad, phonemic "
        "comparison and is the fairest of the three when references are narrow and engines broad, or the reverse.",
        "- Exact: share of words whose folded output equals a reference exactly.",
        "- Produced: share of words for which the engine returned any output. For eSpeak NG, *switched* counts words "
        "it voiced through another language (it emits `(en)…(xx)` markers); those markers and their contents are "
        "removed before scoring.",
        "- Time: wall-clock per word. eSpeak NG runs as one batched process per language; Epitran in-process; "
        "CharsiuG2P on CPU with 4 threads, batches of 64, greedy decoding.",
        "",
        "## Results",
        "",
        "| Language | Covers | Sample | Engine | Produced | Raw PER | Normalised PER | Folded PER | Exact | ms/word |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for lang in LANGS:
        n, total = sizes[lang.name]
        for eng in engines:
            sc = results[(lang.name, eng)]
            if not sc.supported:
                lines.append(f"| {lang.name} | {lang.covers} | {n} of {total:,} | {eng} | unsupported ({sc.note}) | — | — | — | — | — |")
                continue
            produced = pct(sc.produced, sc.words)
            if sc.switched:
                produced += f" ({sc.switched} switched)"
            lines.append(
                f"| {lang.name} | {lang.covers} | {n} of {total:,} | {eng} | {produced} | "
                f"{pct(sc.dist_raw, sc.len_raw)} | {pct(sc.dist_norm, sc.len_norm)} | {pct(sc.dist_fold, sc.len_fold)} | "
                f"{pct(sc.exact_norm, sc.words)} | {1000 * sc.seconds / max(sc.words, 1):.2f} |"
            )
    lines += [
        "",
        "## Known biases in this comparison",
        "",
        "- **CharsiuG2P was trained on WikiPron among other sources**, so some sampled words are probably in its "
        "training data. Its scores are optimistic.",
        "- **Broad versus narrow references.** WikiPron Japanese is a narrow transcription (`a̠`, `o̞`, `ɯ̟`) while "
        "the engines are broad, which is why its folded PER drops so far. Castilian Spanish references are broad "
        "(`b d ɡ`) while eSpeak NG writes the allophones (`β ð ɣ`), which penalises eSpeak NG.",
        "- **Transcription conventions.** WikiPron Swahili writes `ɑ ɛ ɔ` and implosives where the engines write "
        "`a e o` and plain stops; Epitran English writes off-glides as `j w` (`daw` for `daʊ`) and syllabic `ɹ̩` "
        "for `ɚ`; Epitran French writes `ʀ` for `ʁ`. Every one of these counts as an error here.",
        "- **eSpeak NG Mandarin** writes tone as digits and writes tone 3 as `ɜ`, a real vowel symbol, so it cannot "
        "be stripped; it also writes aspiration as ASCII `h`. Its Mandarin scores mostly measure notation.",
        "- **WikiPron Mandarin** is mostly Traditional characters, and uniform sampling favours rare characters. "
        "Epitran ran `cmn-Hant` with a `cmn-Hans` fallback and CharsiuG2P ran `zho-t` for that reason.",
        "- **Arabic headwords are unvocalised**, so every engine must guess short vowels; this is the real-world "
        "condition for typed Arabic, not an artefact.",
        "- **Yorùbá headwords often lack tone marks** while the references carry them, so raw PER mostly counts "
        "missing tones; normalised PER is the meaningful figure.",
        "- **Swahili has only 307 usable words** in WikiPron, all of which were scored.",
        "- **Timing is not comparable across engines.** eSpeak NG was batched in a subprocess, Epitran is a table "
        "lookup in-process, and CharsiuG2P ran on CPU in batches.",
        "",
        "## Examples (first three sampled words)",
        "",
    ]
    for lang in LANGS:
        lines.append(f"**{lang.name}**")
        lines.append("")
        lines.append("| Engine | Word | WikiPron | Engine output |")
        lines.append("|---|---|---|---|")
        for eng in engines:
            sc = results[(lang.name, eng)]
            for w, r, h in sc.examples:
                lines.append(f"| {eng} | {w} | {r} | {h or '∅'} |")
        lines.append("")
    lines += [
        "## Environment",
        "",
        "| Component | Version | Licence | Notes |",
        "|---|---|---|---|",
    ]
    for name, ver, lic, note in environment():
        lines.append(f"| {name} | {ver} | {lic} | {note} |")
    lines += [
        "",
        f"Python {sys.version.split()[0]} on {sys.platform}. WikiPron files: "
        + ", ".join(f"`{lang.wikipron}.tsv`" for lang in LANGS)
        + ".",
        "",
    ]
    out.write_text("\n".join(lines), encoding="utf-8")
    logger.info("wrote %s", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

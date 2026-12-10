"""Genera l'audio MP3 di ogni puntata del Diario di Barovia con Edge TTS.

Per ogni puntata-NN.html crea:
  audio/puntata-NN.mp3   la lettura completa
  audio/puntata-NN.json  durata e istante d'inizio di ogni paragrafo (per evidenziarlo nel sito)

Rigenera solo le puntate il cui testo è cambiato (confronta l'impronta salvata nel json).
Uso: python scripts/genera_audio.py [--prova] [puntata-10.html ...]
  --prova  non chiama Edge TTS: crea toni di prova (per verificare lo script senza rete)
"""
import asyncio, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path
from bs4 import BeautifulSoup

RADICE = Path(__file__).resolve().parent.parent
AUDIO = RADICE / "audio"
VOCE = "it-IT-DiegoNeural"
PAUSA_S = 0.7          # silenzio tra un paragrafo e l'altro
BITRATE = "48k"
VERSIONE = 1           # aumentala per forzare la rigenerazione di tutto

# Stesse sostituzioni di js/ascolta.js
PRONUNCIA = [(r"\bStrahd\b", "Strad"), (r"\bIreena\b", "Irina")]

ROMANI = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
ORDINALI = ["", "prima", "seconda", "terza", "quarta", "quinta", "sesta", "settima",
            "ottava", "nona", "decima", "undicesima", "dodicesima", "tredicesima",
            "quattordicesima", "quindicesima", "sedicesima", "diciassettesima",
            "diciottesima", "diciannovesima", "ventesima"]


def da_romano(s):
    tot = 0
    for a, b in zip(s, s[1:] + " "):
        v = ROMANI.get(a, 0)
        tot += -v if ROMANI.get(b, 0) > v else v
    return tot


def blocchi(html):
    """Gli stessi blocchi, nello stesso ordine, che legge js/ascolta.js."""
    soup = BeautifulSoup(html, "html.parser")
    art = soup.select_one("article.chapter")
    if art is None:
        return None, []
    numero = art.select_one(".ch-num")
    out = []
    for el in art.find_all(["h3", "h4", "p", "li", "blockquote"]):
        if el.find_parent(["figure", "dialog"]):
            continue
        if el.name == "p" and el.find_parent(["blockquote", "li"]):
            continue
        c = BeautifulSoup(str(el), "html.parser")
        for b in c.select("button, .sigillo, small"):
            b.decompose()
        t = re.sub(r"\s+", " ", c.get_text()).strip()
        for a, b in PRONUNCIA:
            t = re.sub(a, b, t)
        if t:
            out.append(t)
    intro = None
    if numero:
        m = re.search(r"Puntata\s+([IVXLC]+)", numero.get_text())
        if m:
            n = da_romano(m.group(1))
            intro = f"Puntata {ORDINALI[n] if n < len(ORDINALI) else n}."
    return intro, out


def durata(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", str(f)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


async def sintesi(testo, dest, prova):
    if prova:
        sec = max(1.0, len(testo) / 15)
        ffmpeg("-f", "lavfi", "-i", f"sine=frequency=440:duration={sec:.2f}", "-ac", "1", "-ar", "24000", str(dest))
        return
    import edge_tts
    for tentativo in range(4):
        try:
            await edge_tts.Communicate(testo, VOCE).save(str(dest))
            if dest.stat().st_size > 0:
                return
        except Exception as e:  # rete instabile: riprova
            print(f"  tentativo {tentativo + 1} fallito: {e}")
        await asyncio.sleep(3 * (tentativo + 1))
    raise RuntimeError("Edge TTS non risponde")


async def genera(pagina, prova=False):
    html = pagina.read_text(encoding="utf-8")
    intro, testi = blocchi(html)
    if not testi:
        return False
    impronta = hashlib.sha256(json.dumps([VERSIONE, VOCE, intro, testi]).encode()).hexdigest()[:16]
    mp3 = AUDIO / (pagina.stem + ".mp3")
    meta = AUDIO / (pagina.stem + ".json")
    if mp3.exists() and meta.exists():
        try:
            if json.loads(meta.read_text())["impronta"] == impronta:
                print(f"{pagina.name}: invariata")
                return False
        except Exception:
            pass
    print(f"{pagina.name}: genero {len(testi)} blocchi")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        silenzio = tmp / "silenzio.wav"
        ffmpeg("-f", "lavfi", "-i", f"anullsrc=r=24000:cl=mono", "-t", str(PAUSA_S), str(silenzio))
        sequenza, inizi, t = [], [], 0.0
        pezzi = ([intro] if intro else []) + testi
        for i, testo in enumerate(pezzi):
            grezzo = tmp / f"{i:03d}.mp3"
            await sintesi(testo, grezzo, prova)
            wav = tmp / f"{i:03d}.wav"
            ffmpeg("-i", str(grezzo), "-ac", "1", "-ar", "24000", str(wav))
            if not (intro and i == 0):
                inizi.append(round(t, 2))
            sequenza += [wav, silenzio]
            t += durata(wav) + PAUSA_S
        elenco = tmp / "elenco.txt"
        elenco.write_text("".join(f"file '{f}'\n" for f in sequenza))
        AUDIO.mkdir(exist_ok=True)
        ffmpeg("-f", "concat", "-safe", "0", "-i", str(elenco), "-c:a", "libmp3lame",
               "-b:a", BITRATE, "-ar", "24000", "-ac", "1", str(mp3))
    meta.write_text(json.dumps({"impronta": impronta, "voce": VOCE, "durata": round(t, 2),
                                "blocchi": len(testi), "inizi": inizi}, ensure_ascii=False))
    return True


async def main():
    prova = "--prova" in sys.argv
    nomi = [a for a in sys.argv[1:] if not a.startswith("--")]
    pagine = [RADICE / n for n in nomi] if nomi else sorted(RADICE.glob("puntata-*.html"))
    cambiate = 0
    for p in pagine:
        cambiate += await genera(p, prova)
    print(f"Puntate rigenerate: {cambiate}")


if __name__ == "__main__":
    asyncio.run(main())

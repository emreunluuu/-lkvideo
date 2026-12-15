"""ElevenLabs: ses klonlama + klonlanmış sesle Türkçe seslendirme (REST, ek paket gerekmez).

Anahtar: ELEVENLABS_API_KEY ortam değişkeni ya da (bulut oturumunda) ağ proxy'si
`xi-api-key` başlığını kendisi ekler. Anahtar asla koda/depoya yazılmaz.
Klonlanmış sesin kimliği (gizli değildir) config/voice.json içinde tutulur.
"""
import json, os, subprocess, tempfile, urllib.request, urllib.error, uuid
from pathlib import Path

API = "https://api.elevenlabs.io"
ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "voice.json"
DEFAULTS = {"model": "eleven_multilingual_v2", "stability": 0.5, "similarity": 0.85,
            "style": 0.15, "speed": 0.95}
_ok = None


def _req(path, data=None, headers=None, method=None, timeout=120):
    h = {"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")}
    h.update(headers or {})
    return urllib.request.urlopen(urllib.request.Request(API + path, data=data, headers=h, method=method),
                                  timeout=timeout)


def config():
    return {**DEFAULTS, **(json.loads(CONFIG.read_text(encoding="utf-8")) if CONFIG.exists() else {})}


def available():
    """Klonlanmış ses tanımlı ve API anahtarı çalışıyor mu (tek sefer kontrol)."""
    global _ok
    if _ok is None:
        _ok = False
        if config().get("voice_id"):
            try:
                _req("/v1/user", timeout=20).close(); _ok = True
            except (urllib.error.URLError, TimeoutError) as e:
                print(f"  ElevenLabs erişilemedi ({e}).")
    return _ok


def clone(samples, name, description=""):
    """Ses örneklerinden Instant Voice Clone oluşturur, voice_id'yi config/voice.json'a yazar."""
    b = uuid.uuid4().hex
    parts = []
    for k, v in (("name", name), ("description", description), ("remove_background_noise", "true")):
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for p in map(Path, samples):
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="files"; filename="{p.name}"\r\n'
                     f'Content-Type: application/octet-stream\r\n\r\n'.encode() + p.read_bytes() + b"\r\n")
    body = b"".join(parts) + f"--{b}--\r\n".encode()
    with _req("/v1/voices/add", body, {"Content-Type": f"multipart/form-data; boundary={b}"}, "POST", 300) as r:
        vid = json.load(r)["voice_id"]
    CONFIG.parent.mkdir(exist_ok=True)
    cfg = config(); cfg.update({"voice_id": vid, "name": name})
    CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return vid


def synthesize(text, out_wav, voice):
    """text -> 48 kHz mono WAV, klonlanmış sesle. Süreyi (sn) döndürür, hata olursa None."""
    c = {**config(), **{k: v for k, v in voice.items() if k != "name"}}
    body = {"text": text, "model_id": c["model"], "language_code": "tr",
            "voice_settings": {"stability": c["stability"], "similarity_boost": c["similarity"],
                               "style": c["style"], "use_speaker_boost": True, "speed": c["speed"]}}
    try:
        with _req(f"/v1/text-to-speech/{c['voice_id']}?output_format=mp3_44100_192",
                  json.dumps(body).encode(), {"Content-Type": "application/json"}, "POST") as r:
            mp3 = r.read()
    except urllib.error.HTTPError as e:
        print(f"  ElevenLabs hatası ({e.code}: {e.read()[:200]!r}); sessiz anlatıma geçiliyor.")
        return None
    except (urllib.error.URLError, TimeoutError) as e:
        print(f"  ElevenLabs hatası ({e}); sessiz anlatıma geçiliyor.")
        return None
    with tempfile.NamedTemporaryFile(suffix=".mp3") as f:
        f.write(mp3); f.flush()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f.name, "-ac", "1", "-ar", "48000",
                        "-c:a", "pcm_s16le", str(out_wav)], check=True)
    import wave
    with wave.open(str(out_wav)) as w:
        return w.getnframes() / w.getframerate()


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Kendi sesini ElevenLabs'te klonla")
    ap.add_argument("samples", nargs="+", help="Ses örnekleri (mp3/wav/m4a), toplam 1-3 dk temiz kayıt")
    ap.add_argument("--name", default="Kanal Sesi")
    a = ap.parse_args()
    print("voice_id:", clone(a.samples, a.name, "Türkçe belgesel anlatıcı sesi"), "->", CONFIG)

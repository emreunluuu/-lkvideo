"""Senaryodan tam video üretir.

Kullanım:
  python3 pipeline/build.py videos/istanbul-gizemi/script.json            # tam video
  python3 pipeline/build.py videos/istanbul-gizemi/script.json --stills   # sadece kontrol kareleri
  python3 pipeline/build.py ... --format horizontal                       # 16:9 sürüm
  python3 pipeline/build.py ... --draft                                   # hızlı düşük kalite önizleme
"""
import argparse, datetime, json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tts, audio, render  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LEAD, TAIL, FIRST_LEAD = 0.30, 0.45, 0.20


def word_times(text, t0, dur):
    """Kelime zamanlarını karakter uzunluğuna göre dağıtır."""
    words = text.split()
    weights = [len(re.sub(r"\W", "", w)) + 2 + (3 if re.search(r"[.,:;!?…]$", w) else 0) for w in words]
    tot, t, out = sum(weights), t0, []
    for w, k in zip(words, weights):
        d = dur * k / tot
        out.append({"w": w, "t0": round(t, 3), "t1": round(t + d, 3)})
        t += d
    return out


def chunks(words, max_words=3):
    """2–4 kelimelik altyazı parçaları; noktalama işaretinde böl."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or re.search(r"[.,:;!?…]$", w["w"]):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    res = []
    for i, c in enumerate(out):
        t1 = c[-1]["t1"]
        if i + 1 < len(out):
            t1 = min(out[i + 1][0]["t0"], t1 + 0.35)
        res.append({"t0": c[0]["t0"], "t1": round(t1, 3), "words": c})
    return res


def srt(chs):
    def ts(s):
        h, m = int(s // 3600), int(s % 3600 // 60)
        return f"{h:02}:{m:02}:{s % 60:06.3f}".replace(".", ",")
    return "\n".join(f"{i}\n{ts(c['t0'])} --> {ts(c['t1'])}\n{' '.join(w['w'] for w in c['words'])}\n"
                     for i, c in enumerate(chs, 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--format", choices=["vertical", "horizontal"])
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()

    S = json.load(open(a.script, encoding="utf-8"))
    fmt = a.format or S.get("format", "vertical")
    W, H = (1080, 1920) if fmt == "vertical" else (1920, 1080)
    if a.draft:
        W, H = W // 2, H // 2
    out = Path(a.out or ROOT / "output" / f"{datetime.date.today()}-{S['id']}-{fmt}")
    (out / "voice").mkdir(parents=True, exist_ok=True)

    # 1) Seslendirme ve zaman çizelgesi
    prov = None if a.stills else tts.provider()
    use_tts = prov is not None
    print("Seslendirme:", {"elevenlabs": "ElevenLabs klon ses", "google": "Google TTS (" + S["voice"]["name"] + ")",
                           None: "YOK (tahmini süre, sessiz anlatım)"}[prov])
    t, scenes, words, voice_clips = 0.0, [], [], []
    for i, sc in enumerate(S["scenes"]):
        lead = FIRST_LEAD if i == 0 else LEAD
        wav = out / "voice" / f"{i:02}.wav"
        vd = tts.synthesize(sc["narration"], wav, S["voice"]) if use_tts else None
        if vd is None:
            vd = tts.estimate_duration(sc["narration"], S["voice"].get("rate", .95))
        else:
            voice_clips.append((t + lead, str(wav)))
        dur = round(lead + vd + TAIL, 3)
        ws = word_times(sc["narration"], t + lead, vd)
        words += ws
        scenes.append({**{k: v for k, v in sc.items() if k != "narration"}, "start": round(t, 3), "dur": dur})
        t += dur
    total = round(t, 3)
    chs = chunks(words)
    print(f"Toplam süre: {total:.1f} sn, {len(scenes)} sahne")

    data = {"width": W, "height": H, "fps": 30, "scale3d": 0.75 if not a.draft else 1.0, "seed": S.get("seed", 1),
            "accent": S.get("accent"), "grade": S.get("grade", {}), "title": S["title"], "thumbText": S.get("thumbText"),
            "scenes": scenes, "chunks": chs, "total": total}
    (out / "timeline.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    # 2) Kontrol kareleri + kapak
    stills = [(s["start"] + min(3.0, s["dur"] * .6), str(out / f"kare_{i:02}.jpg"), False) for i, s in enumerate(scenes)]
    stills.append((scenes[0]["start"] + 1.5, str(out / "kapak.jpg"), True))
    if a.stills:
        render.render(data, stills=stills)
        print("Kareler:", out); return

    # 3) Ses tasarımı + miks
    mix = out / "ses_miks.wav"
    audio.build_mix(S, scenes, total, voice_clips, mix)

    # 4) Görüntü
    silent = out / "goruntu.mp4"
    print("3D render başlıyor…")
    render.render(data, out_mp4=silent, stills=stills)

    # 5) Birleştir (−14 LUFS)
    final = out / f"{S['id']}-{fmt}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(mix),
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", str(final)], check=True)
    silent.unlink()

    # 6) Altyazı + yayın bilgileri
    (out / f"{S['id']}.srt").write_text(srt(chs), encoding="utf-8")
    meta = dict(S.get("meta", {}))
    meta.update({"format": fmt, "duration_sec": total, "voice": (prov or "yok") if voice_clips else "yok",
                 "approved": False, "sources": S.get("sources", []),
                 "synthetic_content_disclosure": True})
    (out / "yayin.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Hazır:", final)
    if not voice_clips:
        print("NOT: Seslendirme yok. ElevenLabs klon sesi (config/voice.json) ya da GOOGLE_TTS_API_KEY ekleyip tekrar çalıştır.")


if __name__ == "__main__":
    main()

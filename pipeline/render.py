"""3D motoru headless Chrome'da çalıştırıp kareleri ffmpeg'e aktarır."""
import asyncio, base64, json, os, shutil, subprocess, sys, time
from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent / "engine" / "render.html"
GL_ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
           "--ignore-gpu-blocklist", "--disable-gpu-sandbox"]


def _chrome():
    for p in [os.environ.get("CHROME_PATH"), "/usr/bin/google-chrome", shutil.which("google-chrome"),
              shutil.which("chromium"), shutil.which("chromium-browser")]:
        if p and Path(p).exists():
            return p
    return None  # Playwright'ın kendi Chromium'u


async def _open(p, data):
    exe = _chrome()
    browser = await p.chromium.launch(executable_path=exe, args=GL_ARGS) if exe else await p.chromium.launch(args=GL_ARGS)
    page = await browser.new_page()
    page.on("console", lambda m: print("[chrome]", m.text) if m.type == "error" else None)
    await page.add_init_script(f"window.__DATA = {json.dumps(data, ensure_ascii=False)};")
    await page.goto(ENGINE.as_uri())
    for _ in range(4000):   # ağır sahnelerde motorun hazırlanması uzun sürebilir
        st = await page.evaluate("[window.__ready||false, window.__error||null, window.__fontOK]")
        if st[1]:
            raise RuntimeError("Motor hatası:\n" + st[1])
        if st[0]:
            if not st[2]:
                print("UYARI: Montserrat yazı tipi bulunamadı, yedek yazı tipi kullanılıyor.")
            return browser, page
        await asyncio.sleep(0.1)
    raise TimeoutError("Motor hazır olmadı")


def _extract_clips(data):
    """Sahnelerdeki harici klipleri (Blender/ComfyUI .mp4 veya kare klasörü) W×H JPEG karelere ayırır."""
    import tempfile
    W, H, fps = data["width"], data["height"], data["fps"]
    res = {}
    for i, sc in enumerate(data["scenes"]):
        src = sc.get("clip")
        if not src:
            continue
        d = Path(tempfile.mkdtemp(prefix=f"klip{i:02}_"))
        inp = ["-framerate", str(fps), "-pattern_type", "glob", "-i", str(Path(src) / "*.png")] if Path(src).is_dir() else ["-i", src]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-vf",
                        f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}",
                        "-q:v", "2", str(d / "%05d.jpg")], check=True)
        res[i] = sorted(d.glob("*.jpg"))
        if not res[i]:
            raise RuntimeError(f"Klipten kare çıkmadı: {src}")
    return res


def _clip_url(data, clips, t):
    i = next((k for k, s in enumerate(data["scenes"]) if s["start"] <= t < s["start"] + s["dur"]), len(data["scenes"]) - 1)
    if i not in clips:
        return None
    sc = data["scenes"][i]
    fr = clips[i]
    k = min(int((t - sc["start"]) * data["fps"] * sc.get("clipSpeed", 1.0)), len(fr) - 1)  # klip kısaysa son kare bekler
    return "data:image/jpeg;base64," + base64.b64encode(fr[k].read_bytes()).decode()


async def _set_clip(page, data, clips, t, last):
    if not clips:
        return None
    url = _clip_url(data, clips, t)
    if url != last:
        await page.evaluate("u=>setClipFrame(u)", url)
    return url


def _decode(url):
    return base64.b64decode(url.split(",", 1)[1])


async def _render(data, out_mp4, stills, frames):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        browser, page = await _open(p, data)
        clips = _extract_clips(data)
        last = None
        for t, path, thumb in stills:
            last = await _set_clip(page, data, clips, t, last)
            url = await page.evaluate("([t,th])=>renderFrame(0,{t:t,thumb:th,q:.95})", [t, thumb])
            Path(path).write_bytes(_decode(url))
        if out_mp4:
            fps = data["fps"]
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps),
                   "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(out_mp4)]
            ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            t0 = time.time()
            for i in frames:
                last = await _set_clip(page, data, clips, i / fps, last)
                url = await page.evaluate("i=>renderFrame(i)", i)
                ff.stdin.write(_decode(url))
                if i % (fps * 5) == 0:
                    el = time.time() - t0
                    print(f"  kare {i}/{frames[-1]}  ({el:.0f} sn)", flush=True)
            ff.stdin.close()
            if ff.wait() != 0:
                raise RuntimeError("ffmpeg kodlama hatası")
        await browser.close()


def render(data, out_mp4=None, stills=(), frames=None):
    """data: motor verisi; stills: [(zaman, dosya, kapak_mı)]"""
    if out_mp4 and frames is None:
        frames = list(range(int(round(data["total"] * data["fps"]))))
    asyncio.run(_render(data, out_mp4, list(stills), frames or []))


if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    render(d, stills=[(float(x), f"/tmp/still_{x}.jpg", False) for x in sys.argv[2:]])

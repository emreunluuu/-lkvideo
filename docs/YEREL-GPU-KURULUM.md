# Yerel (GPU) üretim — kurulum ve devir notu

Bilgisayar: Windows, Palit RTX 5060 Ti 16 GB. Amaç: gerçekçi karakterli piramit Shorts'u (ve sonraki videolar).

## Neden yerel?
Buluttaki motor (engine/render.html) prosedürel WebGL: şekiller silindir/küre; gerçek yüz/el üretemez.
Yerelde GPU ile iki araç kullanılacak:
1. **Blender** (ücretsiz): sahne, kamera, taşlar, Nil, kızak, rampa — gerçek ışık (Cycles/Eevee), dokular, iskeletli insan modelleri.
2. **ComfyUI** (yerel yapay zekâ): gerçekçi Mısırlı yüzler/karakter görüntüleri ve kısa görüntüden-videoya klipler.
Mevcut pipeline (seslendirme bölme, altyazı, ses tasarımı, kinetik yazılar, −14 LUFS miks) aynen kullanılır;
sadece görüntü kaynağı Blender/ComfyUI çıktısı olur.

## Kurulacaklar (sırayla)
1. Claude masaüstü uygulaması (güncel sürüm) → bu repoyla yerel Claude Code oturumu.
2. Git, Python 3.11+, ffmpeg (PATH'te).
3. NVIDIA sürücüsü (güncel; RTX 50 serisi için en yeni Studio/Game Ready).
4. Blender 4.x LTS (blender.org).
5. ComfyUI (Windows portable, NVIDIA; RTX 50 serisini destekleyen güncel sürüm).
6. Modeller (16 GB VRAM'e uygun, fp8/quantize sürümler). Her modelin **lisansı ticari kullanım için kontrol edilecek**
   (YouTube para kazanma). Görüntüden-videoya için Apache 2.0 lisanslı modeller tercih edilecek.

## Kurallar (değişmez)
- Bilgiler `bilgi-dogrulayici` ile doğrulanır; telifli görsel/marka yok; gerçek görseller Wikimedia (lisanslı, kaynaklı).
- Gerçekçi yapay zekâ görüntüsü → YouTube'da "değiştirilmiş veya sentetik içerik" kutusu işaretlenir.
- Gerçek kişiye benzeyen yüz üretilmez; Atatürk/yaşayan kişi yok.
- Bu kanal Muamma/İhbar'dan bağımsız.

## Devam noktası
- Senaryo, doğrulama ve sahne listesi: `videos/piramitler-nasil-yapildi/` (script.json, SENARYO.md, img/KAYNAKLAR.md)
- Araştırmalar: `research/2026-12-02-*.md`
- Kullanıcının referans yüz fotoğrafları: Mısırlı genç erkek (uzun dalgalı siyah saç, küpe, altın-turkuaz yaka),
  firavun tarzı nemes başlık + sürmeli gözler. Her işçi benzer ama farklı olacak.
- Seslendirme: ElevenLabs, kullanıcı kaydeder (hız 1.05), tek dosya → sahnelere bölünür.

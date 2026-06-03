---
name: commercial-studio
description: Genera comerciales / anuncios de producto con IA — b-roll cinematográfico con Veo 3, imágenes con Imagen 4, voz en off con ElevenLabs, música con ElevenLabs Music, y ensamblaje con ffmpeg. Úsalo cuando el usuario quiera crear un comercial, anuncio, spot, teaser o video promocional de un producto o plataforma. Combina clips generados (Veo) con screencast real del producto (webapp-demo-recorder) para mostrar "el producto y su uso".
---

# commercial-studio

Pipeline para producir comerciales cortos (15–30s) de productos/SaaS con IA.

## Receta de un comercial

1. **Guion** (lo escribe Claude): hook → problema → producto → beneficio → CTA.
2. **B-roll cinematográfico** → `scripts/veo.py` (Veo 3) para la emoción/contexto que genera la necesidad.
3. **Producto real en uso** → la skill `webapp-demo-recorder` (screencast auténtico de la UI).
4. **Imágenes / end-cards** → `scripts/imagen.py` (Imagen 4) — fondo; el TEXTO del end-card se renderiza como PNG vía HTML→screenshot (ffmpeg suele venir sin `drawtext`).
5. **Voz en off** → `scripts/voice.py` (ElevenLabs, voz grave/dramática para trailers).
6. **Música** → `scripts/music.py` (ElevenLabs Music).
7. **Ensamblaje** → `scripts/assemble.py` (ffmpeg, manejado por una spec JSON).

## Setup

```bash
cp .env.example .env   # rellena GEMINI_API_KEY (Veo3+Imagen4) y ELEVENLABS_API_KEY
# requiere: ffmpeg + curl en el PATH (python3 stdlib, sin pip)
```

## Uso típico (lo orquesta Claude)

```bash
export $(grep -v '^#' .env | xargs)
python3 scripts/veo.py "dark data center, red alert, dolly-in, cinematic" hook.mp4
python3 scripts/voice.py "Cada empresa tiene una puerta abierta..." voz/01.mp3 bill
python3 scripts/music.py "dark tense electronic trailer score" music.mp3 30000
python3 scripts/assemble.py spec.json comercial.mp4
```

Ver `examples/dark-arca.py` para un comercial completo de 30s end-to-end.

## Notas

- **Veo 3** es async (~1 min/clip) y **de pago** (~$0.40–0.75/s; usa `veo-3.0-fast` para iterar).
- La key de Google va contra `generativelanguage.googleapis.com` (Veo 3/3.1 + Imagen 4). Usamos REST/curl porque el SDK `google-genai` puede fallar por arquitectura (pydantic x86/arm).
- Formato: 16:9 (web/YouTube) o 9:16 (Reels/TikTok) vía `aspect`.

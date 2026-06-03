# commercial-studio

> Genera **comerciales de producto con IA**: b-roll cinematográfico (**Veo 3**), imágenes (**Imagen 4**), voz en off (**ElevenLabs**), música (**ElevenLabs Music**) y ensamblaje (**ffmpeg**). Skill para [Claude Code](https://claude.com/claude-code), también usable standalone.

![Veo 3](https://img.shields.io/badge/Veo-3-red) ![ElevenLabs](https://img.shields.io/badge/ElevenLabs-voice%2Bmusic-black) ![License](https://img.shields.io/badge/license-MIT-blue)

> ⚠️ **v0.1 — base para iterar.** Funciona end-to-end (ver `examples/dark-arca.py`) y se irá afinando.

## Qué hace

Produce spots cortos (15–30s) combinando **clips generados por IA** (para la emoción/contexto que crea la necesidad) con **screencast real del producto** (vía la skill `webapp-demo-recorder`), + voz + música, ensamblado en un MP4.

```
Guion (Claude) → b-roll (Veo 3) + screencast (webapp-demo-recorder)
              → voz (ElevenLabs) + música (ElevenLabs Music)
              → ensamblaje (ffmpeg) → comercial.mp4
```

## Setup

```bash
cp .env.example .env     # GEMINI_API_KEY (Veo3+Imagen4 de AI Studio) + ELEVENLABS_API_KEY
# Requisitos: ffmpeg + curl en el PATH. Python 3 stdlib (sin pip).
export $(grep -v '^#' .env | xargs)
```

## Módulos (`scripts/`)

| Script | Hace |
|---|---|
| `veo.py` | Genera un clip de video con Veo 3 (async, long-running). |
| `imagen.py` | Genera una imagen con Imagen 4 (end-cards, posters, fondos). |
| `voice.py` | Voz en off con ElevenLabs (voces default + `eleven_v3` multilingüe). |
| `music.py` | Música de fondo con el modelo de música de ElevenLabs. |
| `assemble.py` | Ensambla escenas + end-card + voz + música desde una spec JSON. |

Cada uno es importable (`from scripts.veo import generate_clip`) y tiene CLI.

## Ejemplo end-to-end

```bash
python3 examples/dark-arca.py        # genera un comercial de 30s para "Dark ARCA" (red-team con IA)
```

## Notas

- **Veo 3** es async (~1 min/clip) y **de pago** (~$0.40–0.75/s). Usa `veo-3.0-fast` para iterar barato.
- Llamamos a Google vía **REST/curl** (no el SDK `google-genai`, que puede romper por arquitectura pydantic x86/arm en Apple Silicon).
- El **texto de los end-cards** se renderiza como PNG (HTML→screenshot) porque muchos ffmpeg vienen sin `drawtext`.

## Roadmap (afinando poco a poco)

- [ ] Renderer de end-card con texto integrado (HTML→PNG)
- [ ] Integración directa con `webapp-demo-recorder` para el screencast del producto
- [ ] Presets de *vibe* (corporativo, dark/thriller, aspiracional)
- [ ] Formato 9:16 vertical para redes
- [ ] *Ducking* de música bajo la voz (sidechain)
- [ ] Voces nativas en español

## Licencia

MIT

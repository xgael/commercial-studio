"""Comercial de 30s para 'Dark ARCA' (red-team / seguridad ofensiva con IA).

Ejemplo end-to-end de la skill. Requiere GEMINI_API_KEY + ELEVENLABS_API_KEY en el entorno.
El end-card con texto se renderiza aparte (HTML→screenshot) y se usa si existe endcard_final.png.

    export $(grep -v '^#' ../.env | xargs)
    python3 examples/dark-arca.py
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import veo, voice, music, assemble  # noqa: E402

DIR = os.path.expanduser("~/Documentos/dark-arca-ad")
os.makedirs(f"{DIR}/voz", exist_ok=True)

CLIPS = [
    ("hook.mp4",    "Cinematic dark data center at night, server racks, pulsing red warning light, haze, slow dolly-in, photorealistic, no readable text"),
    ("threat.mp4",  "Dark room with monitors showing abstract red code and breach warnings, hooded hacker silhouette from behind, glitch, ominous, no readable text"),
    ("product.mp4", "Futuristic AI cybersecurity command center, holographic network map scanned by autonomous agents, blue and red data streams, cinematic, no readable text"),
    ("resolve.mp4", "Glowing digital shield over a network grid, red vulnerabilities turning green and sealing, secure padlock, triumphant, cinematic, no readable text"),
]
LINES = [
    "Cada empresa tiene una puerta abierta... que no puede ver.",
    "Y los atacantes la encuentran antes que tú.",
    "Dark ARCA lanza agentes de inteligencia artificial que atacan tu sistema como un hacker real.",
    "Encuentra cada brecha, la explota, y te dice cómo cerrarla. En minutos.",
    "Dark ARCA. Hackéate antes que ellos.",
]
MUSIC_PROMPT = ("Dark cinematic electronic trailer score, ominous pulsing bass, glitchy tense synths, "
                "rising suspense building to an impact hit, intense, instrumental, no vocals")


def main():
    for fn, p in CLIPS:
        print("▶ Veo:", fn, flush=True); veo.generate_clip(p, f"{DIR}/{fn}")
    for i, line in enumerate(LINES, 1):
        print("▶ Voz:", i, flush=True); voice.generate_voice(line, f"{DIR}/voz/{i:02d}.mp3", voice_id="bill")
    print("▶ Música", flush=True); music.generate_music(MUSIC_PROMPT, f"{DIR}/music.mp3", 30000)

    spec = {
        "size": [1280, 720],
        "scenes": [
            {"clip": f"{DIR}/hook.mp4", "duration": 6},
            {"clip": f"{DIR}/threat.mp4", "duration": 7},
            {"clip": f"{DIR}/product.mp4", "duration": 8},
            {"clip": f"{DIR}/resolve.mp4", "duration": 6},
        ],
        "narration": [
            {"audio": f"{DIR}/voz/01.mp3", "at_ms": 400},
            {"audio": f"{DIR}/voz/02.mp3", "at_ms": 6500},
            {"audio": f"{DIR}/voz/03.mp3", "at_ms": 13300},
            {"audio": f"{DIR}/voz/04.mp3", "at_ms": 21000},
            {"audio": f"{DIR}/voz/05.mp3", "at_ms": 26800},
        ],
        "music": {"path": f"{DIR}/music.mp3", "volume": 0.30},
    }
    ec = f"{DIR}/endcard_final.png"  # render aparte: fondo + "DARK ARCA" + tagline
    if os.path.exists(ec):
        spec["endcard"] = {"image": ec, "duration": 3}

    out = f"{DIR}/dark-arca-comercial.mp4"
    assemble.assemble(spec, out)
    print("✅", out)


if __name__ == "__main__":
    main()

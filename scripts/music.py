"""Background music via the ElevenLabs Music model. Reads ELEVENLABS_API_KEY from env.

CLI:  python3 music.py "<prompt>" out.mp3 [length_ms=30000]
"""
import os, json, subprocess, sys


def generate_music(prompt, output, length_ms=30000, api_key=None):
    key = api_key or os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise RuntimeError("Set ELEVENLABS_API_KEY in the environment")
    open("/tmp/_m_body.json", "w").write(json.dumps({"prompt": prompt, "music_length_ms": int(length_ms)}))
    code = subprocess.run(["curl", "-s", "-X", "POST", "https://api.elevenlabs.io/v1/music",
        "-H", f"xi-api-key: {key}", "-H", "Content-Type: application/json",
        "-d", "@/tmp/_m_body.json", "-o", output, "-w", "%{http_code}"],
        capture_output=True, text=True).stdout.strip()
    if code != "200":
        raise RuntimeError(f"Music failed HTTP {code}")
    return output


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: python3 music.py <prompt> <output.mp3> [length_ms=30000]"); sys.exit(1)
    length = int(sys.argv[3]) if len(sys.argv) > 3 else 30000
    print("✅", generate_music(sys.argv[1], sys.argv[2], length_ms=length))

"""Voiceover via ElevenLabs TTS. Reads ELEVENLABS_API_KEY from env.

CLI:  python3 voice.py "<text>" out.mp3 [voice_id] [model]
"""
import os, json, subprocess, sys

# A few stable ElevenLabs default voices (American English; speak other languages via eleven_v3):
VOICES = {
    "bill": "pqHfZKP75CvOlQylNhV4",      # deep, older, authoritative (good for dramatic/trailer)
    "brian": "nPczCjzI2devNBz1zQrb",     # deep narration
    "sarah": "EXAVITQu4vr4xnSDxMaL",     # soft female, news
    "jessica": "cgSgspJ2msm6clMCkdW9",   # expressive female
}


def generate_voice(text, output, voice_id="pqHfZKP75CvOlQylNhV4", model="eleven_v3",
                   stability=0.4, similarity=0.7, api_key=None):
    key = api_key or os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise RuntimeError("Set ELEVENLABS_API_KEY in the environment")
    vid = VOICES.get(voice_id, voice_id)
    open("/tmp/_v_body.json", "w").write(json.dumps({
        "text": text, "model_id": model,
        "voice_settings": {"stability": stability, "similarity_boost": similarity, "use_speaker_boost": True}}))
    code = subprocess.run(["curl", "-s", "-X", "POST",
        f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
        "-H", f"xi-api-key: {key}", "-H", "Content-Type: application/json", "-H", "Accept: audio/mpeg",
        "-d", "@/tmp/_v_body.json", "-o", output, "-w", "%{http_code}"],
        capture_output=True, text=True).stdout.strip()
    if code != "200":
        raise RuntimeError(f"TTS failed HTTP {code}: {open(output).read()[:200] if os.path.exists(output) else ''}")
    return output


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: python3 voice.py <text> <output.mp3> [voice=bill] [model=eleven_v3]"); sys.exit(1)
    voice = sys.argv[3] if len(sys.argv) > 3 else "bill"
    model = sys.argv[4] if len(sys.argv) > 4 else "eleven_v3"
    print("✅", generate_voice(sys.argv[1], sys.argv[2], voice_id=voice, model=model))

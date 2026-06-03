"""Still image generation via Imagen 4 (Gemini API). Reads GEMINI_API_KEY from env.

Useful for end-cards / posters / backgrounds. CLI:
    python3 imagen.py "<prompt>" out.png [aspect=16:9] [model]
"""
import os, json, subprocess, base64, sys

BASE = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_MODEL = "imagen-4.0-generate-001"  # also: imagen-4.0-ultra-generate-001, imagen-4.0-fast-generate-001


def generate_image(prompt, output, model=DEFAULT_MODEL, aspect="16:9", api_key=None):
    key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("Set GEMINI_API_KEY (or GOOGLE_API_KEY) in the environment")
    open("/tmp/_img_body.json", "w").write(json.dumps(
        {"instances": [{"prompt": prompt}], "parameters": {"sampleCount": 1, "aspectRatio": aspect}}))
    r = subprocess.run(["curl", "-s", "-X", "POST",
        f"{BASE}/models/{model}:predict?key={key}",
        "-H", "Content-Type: application/json", "-d", "@/tmp/_img_body.json"],
        capture_output=True, text=True).stdout
    try:
        preds = json.loads(r).get("predictions", [])
    except Exception:
        preds = []
    if not preds or not preds[0].get("bytesBase64Encoded"):
        raise RuntimeError(f"Imagen failed: {r[:300]}")
    open(output, "wb").write(base64.b64decode(preds[0]["bytesBase64Encoded"]))
    return output


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: python3 imagen.py <prompt> <output.png> [aspect=16:9] [model]"); sys.exit(1)
    aspect = sys.argv[3] if len(sys.argv) > 3 else "16:9"
    model = sys.argv[4] if len(sys.argv) > 4 else DEFAULT_MODEL
    print("✅", generate_image(sys.argv[1], sys.argv[2], model=model, aspect=aspect))

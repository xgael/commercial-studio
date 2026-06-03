"""Veo 3 video generation via the Gemini API (generativelanguage.googleapis.com).

Reads the API key from GEMINI_API_KEY (or GOOGLE_API_KEY). Uses curl under the hood
to avoid SDK/architecture issues. Async long-running op with polling + download.

CLI:  python3 veo.py "<prompt>" out.mp4 [aspect=16:9] [model]
"""
import os, json, subprocess, time, re, sys

BASE = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_MODEL = "veo-3.0-fast-generate-001"  # cheaper/faster; use veo-3.0-generate-001 for top quality


def _key(api_key=None):
    k = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not k:
        raise RuntimeError("Set GEMINI_API_KEY (or GOOGLE_API_KEY) in the environment")
    return k


def _curl(args, binary=False):
    r = subprocess.run(["curl", "-s", *args], capture_output=True)
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


def generate_clip(prompt, output, model=DEFAULT_MODEL, aspect="16:9", api_key=None, timeout=400):
    """Generate one video clip and save it to `output`. Returns the output path."""
    key = _key(api_key)
    open("/tmp/_veo_body.json", "w").write(json.dumps(
        {"instances": [{"prompt": prompt}], "parameters": {"aspectRatio": aspect, "sampleCount": 1}}))
    r = _curl(["-X", "POST", f"{BASE}/models/{model}:predictLongRunning?key={key}",
               "-H", "Content-Type: application/json", "-d", "@/tmp/_veo_body.json"])
    try:
        name = json.loads(r).get("name")
    except Exception:
        name = None
    if not name:
        raise RuntimeError(f"Veo launch failed: {r[:300]}")
    st = {}
    for _ in range(15, timeout, 15):
        time.sleep(15)
        try:
            st = json.loads(_curl([f"{BASE}/{name}?key={key}"]))
        except Exception:
            st = {}
        if st.get("done"):
            break
    if not st.get("done"):
        raise RuntimeError("Veo generation timed out")
    if "error" in st:
        raise RuntimeError(f"Veo error: {json.dumps(st['error'])[:300]}")
    m = re.search(r'"(?:uri|fileUri)"\s*:\s*"([^"]+)"', json.dumps(st.get("response", {})))
    if not m:
        raise RuntimeError(f"No video URI in response: {json.dumps(st.get('response', {}))[:300]}")
    uri = m.group(1)
    _curl(["-L", "-o", output, uri + (("&" if "?" in uri else "?") + f"key={key}&alt=media")], binary=True)
    if not os.path.exists(output) or os.path.getsize(output) < 10000:
        raise RuntimeError("Downloaded clip is empty/too small")
    return output


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: python3 veo.py <prompt> <output.mp4> [aspect=16:9] [model]"); sys.exit(1)
    aspect = sys.argv[3] if len(sys.argv) > 3 else "16:9"
    model = sys.argv[4] if len(sys.argv) > 4 else DEFAULT_MODEL
    print("✅", generate_clip(sys.argv[1], sys.argv[2], model=model, aspect=aspect))

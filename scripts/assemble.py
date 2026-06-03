"""Assemble a commercial from a spec: video scenes + end-card + voiceover + music → mp4.

ffmpeg under the hood. Text end-cards should be rendered as PNGs beforehand (e.g. via
HTML→screenshot) because some ffmpeg builds ship without the drawtext filter.

Spec (JSON or dict):
{
  "size": [1280, 720],
  "scenes":   [{"clip": "hook.mp4", "duration": 6}, ...],
  "endcard":  {"image": "endcard.png", "duration": 3},
  "narration":[{"audio": "voz/01.mp3", "at_ms": 400}, ...],
  "music":    {"path": "music.mp3", "volume": 0.30}
}

CLI:  python3 assemble.py spec.json out.mp4
"""
import subprocess, os, json, sys


def _run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("ffmpeg error:\n" + r.stderr[-1000:])


def _dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", f], capture_output=True, text=True).stdout.strip() or 0)


def assemble(spec, output, workdir="/tmp/cs_build"):
    os.makedirs(workdir, exist_ok=True)
    w, h = spec.get("size", [1280, 720])
    scale = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps=30"

    segs = []
    for i, sc in enumerate(spec["scenes"]):
        out = f"{workdir}/seg{i}.mp4"
        _run(["ffmpeg", "-y", "-i", sc["clip"], "-t", str(sc["duration"]), "-an", "-vf", scale,
              "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", out])
        segs.append(out)
    if spec.get("endcard"):
        ec = spec["endcard"]; out = f"{workdir}/seg_ec.mp4"
        _run(["ffmpeg", "-y", "-loop", "1", "-i", ec["image"], "-t", str(ec.get("duration", 3)),
              "-vf", scale + ",fade=t=in:st=0:d=0.4", "-c:v", "libx264", "-preset", "fast",
              "-crf", "20", "-pix_fmt", "yuv420p", out])
        segs.append(out)

    with open(f"{workdir}/concat.txt", "w") as fp:
        for s in segs: fp.write(f"file '{s}'\n")
    silent = f"{workdir}/silent.mp4"
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{workdir}/concat.txt", "-c", "copy", silent])
    total = _dur(silent)

    inputs, parts, labels, idx = [], [], [], 0
    if spec.get("music"):
        m = spec["music"]; inputs += ["-i", m["path"]]
        parts.append(f"[{idx}:a]volume={m.get('volume', 0.3)},afade=t=out:st={max(0, total-2):.1f}:d=2[m]")
        labels.append("[m]"); idx += 1
    for nar in spec.get("narration", []):
        inputs += ["-i", nar["audio"]]; off = int(nar["at_ms"])
        parts.append(f"[{idx}:a]adelay={off}|{off}[n{idx}]"); labels.append(f"[n{idx}]"); idx += 1

    if labels:
        audio = f"{workdir}/audio.m4a"
        fc = ";".join(parts) + ";" + "".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest[a]"
        _run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[a]", "-t", str(total), audio])
        _run(["ffmpeg", "-y", "-i", silent, "-i", audio, "-map", "0:v", "-map", "1:a",
              "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", output])
    else:
        _run(["ffmpeg", "-y", "-i", silent, "-c", "copy", output])
    return output


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: python3 assemble.py <spec.json> <out.mp4>"); sys.exit(1)
    print("✅", assemble(json.load(open(sys.argv[1])), sys.argv[2]))

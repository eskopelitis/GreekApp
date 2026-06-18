import argparse
import json
import time
from pathlib import Path

import requests


def main():
    parser = argparse.ArgumentParser(description="Benchmark the DirectML Whisper sidecar.")
    parser.add_argument("audio", help="Path to a WAV/WebM/MP3 clip to transcribe")
    parser.add_argument("--url", default="http://127.0.0.1:8011", help="Whisper server URL")
    parser.add_argument("--language", default="el")
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()

    audio = Path(args.audio)
    if not audio.exists():
        raise SystemExit(f"Audio file not found: {audio}")

    health = requests.get(args.url.rstrip("/") + "/health", timeout=5).json()
    print("health:", json.dumps(health, ensure_ascii=False))

    timings = []
    transcript = ""
    for i in range(args.runs):
        started = time.perf_counter()
        with audio.open("rb") as f:
            files = {"audio": (audio.name, f, "audio/wav")}
            data = {"language": args.language}
            result = requests.post(args.url.rstrip("/") + "/inference", files=files, data=data, timeout=120)
        result.raise_for_status()
        payload = result.json()
        elapsed = time.perf_counter() - started
        timings.append(elapsed)
        transcript = payload.get("transcript", "")
        safe_transcript = transcript.encode("ascii", "backslashreplace").decode("ascii")
        print(f"run {i + 1}: {elapsed:.3f}s server={payload.get('seconds')}s transcript={safe_transcript!r}")

    print(f"avg: {sum(timings) / len(timings):.3f}s")
    print("verdict:", "usable" if sum(timings) / len(timings) <= 2.0 else "slow")


if __name__ == "__main__":
    main()

"""Benchmark Chatterbox Multilingual Greek TTS latency on this machine.

Run with the 3.11 env:
  tools/chatterbox-env/Scripts/python.exe tools/bench_chatterbox.py
"""
import sys
import time

SENTENCE = "Καλημέρα! Τι θα ήθελες να πιεις σήμερα το πρωί;"  # ~9 words


def main():
    t0 = time.time()
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    print(f"[import] {time.time()-t0:.1f}s  torch.cuda={torch.cuda.is_available()}")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[device] {device}")

    t1 = time.time()
    model = ChatterboxMultilingualTTS.from_pretrained(device=device)
    print(f"[load model] {time.time()-t1:.1f}s")

    # Cold synth
    t2 = time.time()
    wav = model.generate(SENTENCE, language_id="el")
    cold = time.time() - t2
    print(f"[synth COLD] {cold:.2f}s for {len(SENTENCE)} chars")

    # Warm synth (x3 avg)
    times = []
    for _ in range(3):
        t = time.time()
        model.generate(SENTENCE, language_id="el")
        times.append(time.time() - t)
    warm = sum(times) / len(times)
    print(f"[synth WARM avg] {warm:.2f}s  (runs={', '.join(f'{x:.2f}' for x in times)})")

    print("\n==== VERDICT ====")
    print(f"warm latency for a ~9-word Greek sentence: {warm:.2f}s")
    print("usable-for-conversation (<=~2s):", "YES" if warm <= 2.0 else "NO")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[bench] FAILED: {type(exc).__name__}: {exc}")
        sys.exit(1)

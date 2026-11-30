"""Semantic chunking demo on the Brightleaf policy docs.

Idea: start a new chunk wherever the MEANING changes between neighbouring sentences.

  1. Strip the markdown headings, so the doc looks like unstructured prose.
  2. Split the text into sentences.
  3. Embed each sentence (with one neighbour on each side, to smooth out noise).
  4. Measure the cosine distance between each sentence and the next.
  5. Wherever the distance is in the top X% (a "topic jump"), cut.
  6. Compare the cuts with the real `## POL-...` boundaries we removed, to see how well it did.

Usage:
  python3 scripts/semantic_chunk_demo.py policies/01_returns.md
  python3 scripts/semantic_chunk_demo.py policies/01_returns.md --percentile 70 --buffer 0

Read-only: it only queries the databricks-gte-large-en embedding endpoint (CLI profile "dev").
Uses only the standard library.
"""

import argparse
import json
import math
import re
import subprocess

PROFILE = "dev"
EMBED_ENDPOINT = "databricks-gte-large-en"


# ---------- 1. Load the doc and throw away its structure ----------

def load_sentences(path):
    """Return a list of (sentence, true_section_id) pairs.

    The true section id is kept ONLY for scoring at the end. The chunker never sees it.
    """
    sentences = []
    section = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("# ") or line.startswith("Policy ID:"):
                continue  # doc title / metadata line: drop it
            if line.startswith("## "):
                section = line[3:].split()[0]  # e.g. "POL-RET-4"; remember it, but drop the heading
                continue
            for s in split_sentences(line):
                sentences.append((s, section))
    return sentences


def split_sentences(text):
    # Split after . ! or ? followed by whitespace and an uppercase letter / digit / quote / backtick.
    # Good enough for these docs. Note that "$7.95" is not split, because no space follows the dot.
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"`(])', text)
    return [p.strip() for p in parts if p.strip()]


# ---------- 2. Embeddings ----------

def embed(texts):
    """Call the Databricks embedding endpoint through the CLI. Returns one vector per text."""
    vectors = []
    for i in range(0, len(texts), 16):  # small batches
        batch = texts[i:i + 16]
        out = subprocess.run(
            ["databricks", "serving-endpoints", "query", EMBED_ENDPOINT,
             "--json", json.dumps({"input": batch}), "-p", PROFILE, "-o", "json"],
            capture_output=True, text=True, check=True,
        )
        data = json.loads(out.stdout)["data"]
        vectors.extend(d["embedding"] for d in sorted(data, key=lambda d: d["index"]))
    return vectors


def cosine_distance(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return 1 - dot / (na * nb)  # 0 = same meaning, bigger = more different


# ---------- 3. The semantic chunker ----------

def semantic_chunks(sentences, buffer=1, percentile=80):
    """Group sentences into chunks. Returns (chunks, distances, threshold).

    buffer:     how many neighbours on each side to include when embedding a sentence.
                Single sentences are noisy ("This fee is waived."); a small window gives
                each embedding more context.
    percentile: cut where the distance is above this percentile of all distances.
                Higher = fewer, bigger chunks.
    """
    n = len(sentences)
    if n < 2:
        return [sentences], [], 0.0

    # Sentence i is embedded together with its neighbours i-buffer .. i+buffer.
    windows = [" ".join(sentences[max(0, i - buffer): i + buffer + 1]) for i in range(n)]
    vectors = embed(windows)

    # distances[i] = how different sentence i is from sentence i+1
    distances = [cosine_distance(vectors[i], vectors[i + 1]) for i in range(n - 1)]

    threshold = percentile_value(distances, percentile)

    chunks, current = [], [sentences[0]]
    for i, d in enumerate(distances):
        if d > threshold:          # topic jump -> close the current chunk
            chunks.append(current)
            current = []
        current.append(sentences[i + 1])
    chunks.append(current)
    return chunks, distances, threshold


def percentile_value(values, p):
    s = sorted(values)
    k = (len(s) - 1) * p / 100
    lo, hi = math.floor(k), math.ceil(k)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


# ---------- 4. Run it and score it ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--buffer", type=int, default=1)
    ap.add_argument("--percentile", type=float, default=80)
    args = ap.parse_args()

    pairs = load_sentences(args.path)
    sentences = [s for s, _ in pairs]
    true_sections = [sec for _, sec in pairs]

    chunks, distances, threshold = semantic_chunks(sentences, args.buffer, args.percentile)

    print(f"{len(sentences)} sentences -> {len(chunks)} chunks  "
          f"(buffer={args.buffer}, cut when distance > {threshold:.4f}, the p{args.percentile:g})\n")

    print("Distance between each sentence and the next (* = we cut here, | = real section boundary):")
    for i, d in enumerate(distances):
        cut = "*" if d > threshold else " "
        real = "|" if true_sections[i] != true_sections[i + 1] else " "
        bar = "#" * int(d * 400)
        print(f"  {i:>2}->{i + 1:<2} {d:.4f} {cut}{real} {bar}")

    print("\nChunks:")
    idx = 0
    for c_num, chunk in enumerate(chunks, 1):
        secs = sorted(set(true_sections[idx: idx + len(chunk)]))
        idx += len(chunk)
        print(f"\n--- chunk {c_num}  ({len(chunk)} sentences, from real sections: {', '.join(secs)})")
        for s in chunk:
            print(f"    {s}")

    real_breaks = {i for i in range(len(distances)) if true_sections[i] != true_sections[i + 1]}
    our_breaks = {i for i, d in enumerate(distances) if d > threshold}
    hits = real_breaks & our_breaks
    print(f"\nScore: found {len(hits)} of {len(real_breaks)} real boundaries; "
          f"{len(our_breaks - real_breaks)} extra cuts inside a section.")


if __name__ == "__main__":
    main()

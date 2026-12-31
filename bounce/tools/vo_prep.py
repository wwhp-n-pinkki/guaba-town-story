"""Prepare an external voiceover: tighten pauses, speed to a target length, force-align every word.

    python bounce/tools/vo_prep.py <clip_dir> <script.txt> [target_seconds=89] [max_pause=0.22]

Reads <clip_dir>/audio/vo_raw.(mp3|wav). Writes <clip_dir>/audio/vo.wav (48 kHz mono) and
<clip_dir>/timings.json = {"words": [...], "times": [[start, end], ...], "duration": ...}.

English: tokens are whitespace words, force-aligned with pocketsphinx.
Chinese: tokens are jieba 词组. The times come from the voice's own word boundaries
(audio/vo_raw.boundaries.json, written by audio_tools/make_voice.py), pushed through the same pause
cuts as the audio and divided by the tempo change, so every time is an exact time in the sped-up vo.wav.
Without a boundaries file the time is shared out by character count.
"""
import difflib
import json
import os
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
import narrate as N  # noqa: E402
import zh_text as Z  # noqa: E402

clip, script = sys.argv[1], sys.argv[2]
target = float(sys.argv[3]) if len(sys.argv) > 3 else 89.0
maxp = float(sys.argv[4]) if len(sys.argv) > 4 else 0.22
A = os.path.join(clip, "audio")
raw = [os.path.join(A, f) for f in sorted(os.listdir(A))
       if f.startswith("vo_raw") and f.lower().endswith((".mp3", ".wav"))][0]
SR = N.SR


def read(path, sr):
    tmp = os.path.join(A, "_tmp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(sr), "-ac", "1", tmp], check=True)
    f = wave.open(tmp)
    a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    f.close()
    return a


def write(path, a, sr):
    w = wave.open(path, "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


def tidy_map(a, sr, max_pause):
    """Same as narrate.tidy (trim the ends, cap inner pauses) but also returns warp(t): the time in the
    tightened audio of an event that was at t seconds in the raw audio."""
    hop = int(sr * 0.01)
    db = N.envelope_db(a, sr)
    loud = db > np.percentile(db, 95) - 38
    idx = np.nonzero(loud)[0]
    if len(idx) == 0:
        return a, (lambda t: t)
    s0 = max(0, idx[0] * hop - int(0.01 * sr))
    e0 = min(len(a), (idx[-1] + 1) * hop + int(0.03 * sr))
    b = a[s0:e0]
    db = N.envelope_db(b, sr)
    quiet = np.append(db < np.percentile(db, 95) - 38, False)
    parts, pos, q0, fade, cuts = [], 0, None, int(sr * 0.004), []
    for i, v in enumerate(quiet):
        if v and q0 is None:
            q0 = i
        if not v and q0 is not None:
            qs, qe = q0 * hop, i * hop
            q0 = None
            if (qe - qs) / sr > max_pause + 0.03:
                keep = int(max_pause * sr / 2)
                seg = b[pos:qs + keep].copy()
                seg[-fade:] *= np.linspace(1, 0, fade)
                parts.append(seg)
                cuts.append((qs + keep, qe - keep))
                pos = qe - keep
    parts.append(b[pos:].copy())
    out = np.concatenate(parts)

    def warp(t):
        u = min(max(t * sr - s0, 0.0), float(len(b)))
        removed = sum(max(0.0, min(u, ce) - cs) for cs, ce in cuts if u > cs)
        return (u - removed) / sr

    return out, warp


def boundary_char_times(bounds, warp, speed):
    """WordBoundary events (seconds of the raw audio) -> [(char, start, end)] in the final vo.wav timeline."""
    out = []
    for b in bounds:
        t0 = warp(float(b["offset"])) / speed
        t1 = warp(float(b["offset"]) + float(b["duration"])) / speed
        chars = [c for c in str(b.get("text", "")) if Z.is_spoken_char(c)]
        n = max(1, len(chars))
        for k, ch in enumerate(chars):
            out.append((ch, t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n))
    return out


def times_from_boundaries(text, sp, bounds, warp, speed, dur):
    """Per-token [start, end] from the voice's own word boundaries, or None when they do not match the text."""
    ev = boundary_char_times(bounds, warp, speed)
    sc = [(i, c) for i, c in enumerate(text) if Z.is_spoken_char(c)]
    if not ev or not sc:
        return None
    T = [None] * len(sc)
    sm = difflib.SequenceMatcher(None, [c for _, c in sc], [e[0] for e in ev], autojunk=False)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            T[i + k] = [ev[j + k][1], ev[j + k][2]]
    if sum(1 for x in T if x) < 0.6 * len(sc):
        return None
    # characters the voice's boundaries skipped: share the gap between their neighbours
    i = 0
    while i < len(T):
        if T[i]:
            i += 1
            continue
        j = i
        while j < len(T) and not T[j]:
            j += 1
        s = T[i - 1][1] if i else 0.0
        e = T[j][0] if j < len(T) else dur
        for k in range(i, j):
            T[k] = [s + (e - s) * (k - i) / (j - i), s + (e - s) * (k - i + 1) / (j - i)]
        i = j
    pos = {idx: T[k] for k, (idx, _c) in enumerate(sc)}
    out = []
    for _tok, c0, c1 in sp:
        tc = [pos[q] for q in range(c0, c1) if q in pos]
        out.append([tc[0][0], tc[-1][1]] if tc else None)
    return out


def times_by_weight(toks, dur):
    ws = [Z.weight(t) for t in toks]
    tot = sum(ws) or 1.0
    t, out = 0.0, []
    for w in ws:
        d = dur * w / tot
        out.append([t, t + d])
        t += d
    return out


def settle(times, dur):
    """Monotonic, non-empty times (the same fix narrate.finish applies to aligned words)."""
    for i in range(len(times)):
        if i:
            times[i][0] = max(times[i][0], times[i - 1][0] + 0.034)
        times[i][1] = max(times[i][1], times[i][0] + 0.02)
    return times


text = open(script, encoding="utf8").read()
a0 = read(raw, SR)
a, warp = tidy_map(a0, SR, maxp)
d0 = len(a) / SR
speed = min(1.25, max(1.0, d0 / target))
tight = os.path.join(A, "_tight.wav")
write(tight, a, SR)
out48 = os.path.join(A, "vo.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tight, "-filter:a", "atempo=%.4f" % speed, "-ar", "48000",
                "-ac", "1", out48], check=True)
a = read(out48, SR)
dur = len(a) / SR

if Z.has_cjk(text):
    sp = Z.spans(text)
    toks = [t for t, _, _ in sp]
    meta = os.path.join(A, "vo_raw.boundaries.json")
    bounds = json.load(open(meta, encoding="utf8")) if os.path.exists(meta) else []
    T = times_from_boundaries(text, sp, bounds, warp, speed, dur) if bounds else None
    if T is not None and all(x is not None for x in T):
        src = "edge WordBoundary (%d events)" % len(bounds)
    else:
        T = times_by_weight(toks, dur)
        src = "character count (no usable word boundaries)"
    T = settle(T, dur)
    tm = dict(words=toks, times=[[round(s, 3), round(e, 3)] for s, e in T], duration=round(dur, 3),
              timing_source=src, tempo=round(speed, 4))
    json.dump(tm, open(os.path.join(clip, "timings.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print("raw %.2fs  tidy %.2fs  tempo x%.3f  final %.3fs  words %d  times from %s" % (
        len(a0) / SR, d0, speed, dur, len(toks), src))
else:
    toks = text.split()
    T = N.fill(N.aligner()(a, toks), toks, dur)
    json.dump(dict(words=toks, times=[[round(s, 3), round(e, 3)] for s, e in T], duration=round(dur, 3)),
              open(os.path.join(clip, "timings.json"), "w"), indent=0)
    miss = sum(1 for x in N.aligner()(a, toks) if x is None)
    print("raw %.1fs  tidy %.1fs  speed %.3f  final %.1fs  words %d  unaligned %d" % (
        len(read(raw, SR)) / SR, d0, speed, dur, len(toks), miss))

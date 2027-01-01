# -*- coding: utf-8 -*-
"""Mixed voices for the 《瓜巴镇》 clips.

    python my-notes/_guaba_voice.py <clip_dir> [--only-breeze]

Beats marked "voice": "edge" (the 「...」 character lines) -> Microsoft edge voice 云希 (unchanged, speed +10%),
with its own word boundaries. All other beats (narration) -> local Breeze-TTS server (voice "dafeiyu",
http://127.0.0.1:8137). Writes <clip>/audio/vo.wav (48k mono), <clip>/timings.json and <clip>/audio/mixed_meta.json.
Parts are cached in <clip>/audio/parts/ (key = voice + text hash).
"""
import asyncio
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
import zh_text as Z  # noqa: E402

SR = 48000
EDGE_VOICE = "zh-CN-YunxiNeural"
EDGE_RATE = "+10%"
BREEZE_URL = "http://127.0.0.1:8137/v1/audio/speech"
BREEZE_VOICE = "dafeiyu"
BREEZE_INSTR = "用活泼、自然、偏快的语速讲短视频旁白，干脆利落，不要拖长音。"
LEAD, GAP, TAIL = 0.12, 0.30, 0.35
MAXP = 0.24


def read_wav(path, sr=SR):
    tmp = path + ".48k.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(sr), "-ac", "1", tmp], check=True)
    f = wave.open(tmp)
    a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    f.close()
    os.remove(tmp)
    return a


def write_wav(path, a, sr=SR):
    w = wave.open(path, "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


def envelope_db(a, sr, hop_s=0.01):
    hop = int(sr * hop_s)
    n = max(1, len(a) // hop)
    e = np.sqrt(np.mean(a[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    return 20 * np.log10(e + 1e-9)


def tidy_map(a, sr, max_pause):
    """Trim the ends, cap inner pauses at max_pause; returns (tightened audio, warp(t) mapping raw seconds -> new)."""
    hop = int(sr * 0.01)
    db = envelope_db(a, sr)
    loud = db > np.percentile(db, 95) - 38
    idx = np.nonzero(loud)[0]
    if len(idx) == 0:
        return a, (lambda t: t)
    s0 = max(0, idx[0] * hop - int(0.01 * sr))
    e0 = min(len(a), (idx[-1] + 1) * hop + int(0.03 * sr))
    b = a[s0:e0]
    db = envelope_db(b, sr)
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


def boundary_char_times(bounds, warp, speed=1.0):
    out = []
    for b in bounds:
        t0 = warp(float(b["offset"])) / speed
        t1 = warp(float(b["offset"]) + float(b["duration"])) / speed
        s = str(b.get("text", ""))
        # strip whitespace / quotes but keep every other char position the aligner sees (it compares spoken chars)
        for ch in s:
            if Z.is_spoken_char(ch):
                out.append([ch, t0, t1])
    # an edge event may cover several chars: share its span evenly among them
    ev = []
    for b in bounds:
        t0 = warp(float(b["offset"])) / speed
        t1 = warp(float(b["offset"]) + float(b["duration"])) / speed
        chars = [c for c in str(b.get("text", "")) if Z.is_spoken_char(c)]
        n = max(1, len(chars))
        for k, ch in enumerate(chars):
            ev.append((ch, t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n))
    return ev


def times_from_boundaries(text, sp, bounds, warp, dur):
    import difflib
    ev = boundary_char_times(bounds, warp)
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


def times_by_weight(toks, dur, t0=0.0):
    ws = [Z.weight(t) for t in toks]
    tot = sum(ws) or 1.0
    t, out = t0, []
    for w in ws:
        d = dur * w / tot
        out.append([t, t + d])
        t += d
    return out


def synth_edge(text, out_wav, bounds_json):
    import edge_tts

    async def run():
        audio, bounds = [], []
        async for ch in edge_tts.Communicate(text, EDGE_VOICE, rate=EDGE_RATE, boundary="WordBoundary").stream():
            if ch["type"] == "audio":
                audio.append(ch["data"])
            elif ch["type"] == "WordBoundary":
                bounds.append(dict(offset=round(ch["offset"] / 1e7, 4), duration=round(ch["duration"] / 1e7, 4),
                                   text=ch["text"]))
        raw = out_wav + ".mp3"
        open(raw, "wb").write(b"".join(audio))
        json.dump(bounds, open(bounds_json, "w", encoding="utf8"), ensure_ascii=False)
        return raw

    raw = asyncio.run(run())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ar", str(SR), "-ac", "1", out_wav], check=True)
    os.remove(raw)


def synth_breeze(text, out_wav, seed, instr=None):
    body = json.dumps({"model": "tts-1", "voice": BREEZE_VOICE, "response_format": "wav", "input": text,
                       "instructions": instr or BREEZE_INSTR, "seed": seed}).encode("utf8")
    req = urllib.request.Request(BREEZE_URL, data=body, headers={"Content-Type": "application/json"})
    data = urllib.request.urlopen(req, timeout=600).read()
    raw = out_wav + ".24k.wav"
    open(raw, "wb").write(data)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ar", str(SR), "-ac", "1", out_wav], check=True)
    os.remove(raw)


def process_beat(i, b, pdir):
    text = b["text"]
    voice = b.get("voice", "breeze")
    toks = Z.tokenize(text)
    extra = (b.get("breeze_instr") or "") + "|" + str(b.get("breeze_speed") or "")
    h = hashlib.md5((voice + "|" + text + ("|" + extra if extra != "|" else "")).encode("utf8")).hexdigest()[:10]
    part = os.path.join(pdir, "b%02d_%s_%s.wav" % (i, voice, h))
    if not os.path.exists(part):
        wav = part + ".src.wav"
        if voice == "edge":
            for attempt in range(4):
                try:
                    synth_edge(text, wav, wav + ".bounds.json")
                    break
                except Exception as e:  # noqa: BLE001
                    print("edge retry %d beat %d: %s" % (attempt + 1, i, e), flush=True)
                    time.sleep(2)
            else:
                raise RuntimeError("edge failed for beat %d" % i)
        else:
            t0 = time.time()
            synth_breeze(text, wav, 100 + i, instr=b.get("breeze_instr"))
            print("breeze beat %d: %d chars, %.1fs gen" % (i, len(text), time.time() - t0), flush=True)
    if voice == "edge":
        raw = read_wav(part + ".src.wav")
        bounds = json.load(open(part + ".src.wav.bounds.json", encoding="utf8"))
        tight, warp = tidy_map(raw, SR, MAXP)
        # edge already reads at +10 %; keep the same for the part
        write_wav(part, tight)
        sp = Z.spans(text)
        T = times_from_boundaries(text, sp, bounds, warp, len(tight) / SR)
        if T is None or any(x is None for x in T):
            T = times_by_weight(toks, len(tight) / SR)
            src = "weights"
        else:
            src = "edgeWB"
        return dict(i=i, voice=voice, text=text, toks=toks, wav=part, dur=len(tight) / SR, times=T, src=src)
    else:
        raw = read_wav(part + ".src.wav")
        tight, warp = tidy_map(raw, SR, MAXP)
        dur = len(tight) / SR
        # normalise very slow takes: Breeze sometimes drags (target >= 4.6 spoken chars / s), cap the boost at 1.22x
        nsp = sum(1 for c in text if Z.is_spoken_char(c))
        rate = nsp / max(0.1, dur)
        spd = 1.0
        if rate < 4.6 and dur > 1.2:
            spd = min(1.22, 4.6 / rate)
        want = float(b.get("breeze_speed") or 1.0)
        if want > 1.02:
            spd = max(spd, min(1.6, want))
        if spd > 1.02:
            tmp = part + ".tmp.wav"
            write_wav(tmp, tight)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-filter:a", "atempo=%.4f" % spd, "-ar", str(SR),
                            "-ac", "1", part], check=True)
            os.remove(tmp)
            tight = read_wav(part)
            dur = len(tight) / SR
        else:
            write_wav(part, tight)
        T = times_by_weight(toks, dur)
        return dict(i=i, voice=voice, text=text, toks=toks, wav=part, dur=dur, times=T, src="weights%s" % ("" if spd <= 1.02 else "(atempo %.2f)" % spd))


def main(clip):
    plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
    beats = plan["beats"]
    adir = os.path.join(clip, "audio")
    pdir = os.path.join(adir, "parts")
    os.makedirs(pdir, exist_ok=True)
    from concurrent.futures import ThreadPoolExecutor
    nworkers = 2 if "--serial" not in sys.argv else 1
    with ThreadPoolExecutor(nworkers) as ex:
        results = list(ex.map(lambda ib: process_beat(ib[0], ib[1], pdir), list(enumerate(beats))))
    # assemble
    lead = np.zeros(int(LEAD * SR), np.float32)
    gap = np.zeros(int(GAP * SR), np.float32)
    tail = np.zeros(int(TAIL * SR), np.float32)
    chunks = [lead]
    pos = LEAD
    t0s, words, times, meta = [], [], [], []
    for r in results:
        a = read_wav(r["wav"])
        voiced = a[np.abs(a) > 0.01]
        if len(voiced):
            g = min(2.5, max(0.4, 10 ** (-20 / 20) / (np.sqrt(np.mean(voiced * voiced)) + 1e-9)))
            a = a * g
        t0s.append(pos)
        for tok, (s, e) in zip(r["toks"], r["times"]):
            words.append(tok)
            times.append([round(pos + s, 3), round(pos + e, 3)])
        meta.append(dict(i=r["i"], voice=r["voice"], t0=round(pos, 3), t1=round(pos + r["dur"], 3), text=r["text"],
                         src=r["src"]))
        chunks.append(a)
        chunks.append(gap)
        pos += r["dur"] + GAP
    chunks.append(tail)
    vo = np.concatenate(chunks)
    dur = len(vo) / SR
    write_wav(os.path.join(adir, "vo.wav"), vo)
    # voice stats
    rms = lambda x: float(20 * np.log10(np.sqrt(np.mean(x * x)) + 1e-9))
    print("clip", os.path.basename(clip), "dur %.2fs" % dur)
    for r in results:
        a = read_wav(r["wav"])
        print("  b%02d %-6s %5.2fs rms %5.1f dB  %-10s %s" % (r["i"], r["voice"], r["dur"], rms(a), r["src"], r["text"][:26]))
    tm = dict(words=words, times=times, duration=round(dur, 3),
              timing_source="mixed: edge WordBoundary (character lines) + Breeze weights (narration)", tempo=1.0)
    json.dump(tm, open(os.path.join(clip, "timings.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
    json.dump(meta, open(os.path.join(adir, "mixed_meta.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    if plan.get("sentence_captions"):                 # whole-sentence subtitle list for story_render.py
        caps = []
        for i, b in enumerate(beats):
            if b.get("no_caption"):
                continue
            text = b["text"].replace("「", "").replace("」", "")
            if text.endswith("。"):
                text = text[:-1]
            hl = [h for h in (b.get("hl") or []) if h in text]
            caps.append(dict(t0=round(max(0.0, meta[i]["t0"] - 0.06), 3), t1=round(meta[i]["t1"] + 0.24, 3),
                             text=text, hl=hl))
        json.dump(caps, open(os.path.join(clip, "sentence_caps.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    # stale single-voice artefacts from earlier runs
    for stale in ("vo_raw.mp3", "vo_raw.wav", "vo_raw.boundaries.json", "captions.json"):
        p = os.path.join(adir, stale)
        if os.path.exists(p):
            os.remove(p)


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))

# -*- coding: utf-8 -*-
"""Writes <clip>/extras.json for the five 《瓜巴镇》 clips (title cards, 区=蛆 cards, verdict card, ending title,
post-credit tail, flashback montage, white-flash transitions) and the continuous BGM (audio/music.mp3 + offsets).

Needs every clip's audio/mixed_meta.json (run _guaba_voice.py first) and the clips' timings.json.
"""
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = os.path.join(ROOT, "bounce", "clips")
BGM = os.path.join(ROOT, "assets", "generated", "bgm", "DR_MARIO_FEVER_FEVER_CLEAR.mp3")
ORDER = ["06_guaba_rules", "07_guaba_tft", "08_guaba_naruto", "09_guaba_ygo", "10_guaba_friends"]
YEL, WHT, RED = "#FFD21E", "#FFFFFF", "#D91E2B"
FPS = 24


def meta(clip):
    return json.load(open(os.path.join(CLIPS, clip, "audio", "mixed_meta.json"), encoding="utf8"))


def tl(m, i, frac=0.0):
    """time at fraction frac inside beat i's own audio."""
    return m[i]["t0"] + (m[i]["t1"] - m[i]["t0"]) * frac


def dur(clip):
    return json.load(open(os.path.join(CLIPS, clip, "timings.json"), encoding="utf8"))["duration"]


def card(t0, t1, lines, **kw):
    d = {"op": "card", "t0": round(max(0.0, t0), 3), "t1": round(t1, 3), "lines": lines}
    d.update(kw)
    return d


def mini_card(t0, t1):
    return card(t0, t1, [{"text": "区（qū）= 蛆", "size": 0.058, "color": "#FFE14D", "y": 0.865, "stroke": 0.09}],
                box={"color": "#101010", "alpha": 0.78, "outline": YEL}, pop=0.10, fade=0.08)


def title(text, t0, t1, size=0.09, sub=None):
    lines = [{"text": text, "size": size, "color": YEL, "y": 0.225, "stroke": 0.12}]
    if sub:
        lines.append({"text": sub, "size": 0.048, "color": WHT, "y": 0.305, "stroke": 0.1})
    return card(t0, t1, lines, pop=0.14, fade=0.16)


def fade(t0, t1, a0, a1):
    return {"op": "white_fade", "t0": round(t0, 3), "t1": round(t1, 3), "a0": a0, "a1": a1}


def build():
    specs = {}
    total = 0.0
    durs = {c: dur(c) for c in ORDER}
    tail10 = 0.9
    for k, clip in enumerate(ORDER):
        m = meta(clip)
        D = durs[clip]
        ops = []
        if clip == "06_guaba_rules":
            ops.append(title("瓜巴镇·臭区组合", 0.0, m[0]["t0"] + 2.5, size=0.086, sub="第一集 · 规矩"))
            ops.append(mini_card(tl(m, 3, 0.45), m[4]["t1"] + 0.15))
        elif clip == "07_guaba_tft":
            ops.append(title("第一局 · 云顶之弈", m[0]["t0"] + 0.05, m[0]["t1"] - 0.05, size=0.092))
            ops.append(mini_card(tl(m, 9, 0.52), m[9]["t1"] + 0.55))
        elif clip == "08_guaba_naruto":
            ops.append(title("第二局 · 火影忍者", m[0]["t0"] + 0.05, m[0]["t1"] - 0.05, size=0.092))
            ops.append(mini_card(tl(m, 4, 0.42), m[4]["t1"] + 0.5))
        elif clip == "09_guaba_ygo":
            ops.append(title("第三局 · 游戏王编年史", m[0]["t0"] + 0.05, m[0]["t1"] - 0.05, size=0.078))
            ops.append(card(m[5]["t0"] + 0.30, m[5]["t1"] + 0.28,
                            [{"text": "时间到 · 判负", "size": 0.085, "color": WHT, "y": 0.43, "stroke": 0.06}],
                            box={"color": RED, "alpha": 0.93, "outline": WHT}, pop=0.12, shake=0.012, fade=0.1))
            ops.append(mini_card(tl(m, 7, 0.48), m[7]["t1"] + 0.45))
        elif clip == "10_guaba_friends":
            # flashback montage fills beat 0 (0 .. m[0].t1) with three excerpts from earlier clips
            n_target = int(round(m[0]["t1"] * FPS))
            srcs = [("07_guaba_tft", 7, 0.28), ("08_guaba_naruto", 3, 0.30), ("09_guaba_ygo", 6, 0.25)]
            counts = [n_target // 3, n_target // 3, n_target - 2 * (n_target // 3)]
            sources = []
            for (sc, bi, frac), cnt in zip(srcs, counts):
                sm = meta(sc)
                f0 = int(round(tl(sm, bi, frac) * FPS)) + 1
                sources.append({"clip": sc, "frame0": f0, "count": cnt})
            ops.append({"op": "montage", "t0": 0.0, "sources": sources})
            # flash on each montage cut
            acc = 0
            for cnt in counts[:-1]:
                acc += cnt
                ops.append(fade(acc / FPS, acc / FPS + 0.12, 0.85, 0.0))
            # ending title over the selfie
            t_start = tl(m, 2, 0.30)
            ops.append(card(t_start, m[2]["t1"] + 0.10, [
                {"text": "《瓜巴镇·臭区组合》", "size": 0.082, "color": YEL, "y": 0.40, "stroke": 0.12},
                {"text": "每天睡醒，记得喊瓜巴", "size": 0.043, "color": WHT, "y": 0.475, "stroke": 0.1}],
                pop=0.16, fade=0.06))
        # transitions between segments: flash to white at the end of 06-09, and out of white at the start of 07-10
        if clip != "10_guaba_friends":
            ops.append(fade(D - 0.10, D + 0.001, 0.0, 0.9))
        if clip != "06_guaba_rules":
            ops.append(fade(0.0, 0.13, 0.9, 0.0))
        spec = {"ops": ops, "music_offset": round(total, 3)}
        if clip == "10_guaba_friends":
            spec["tail"] = tail10
            spec["tail_card"] = {"text": "今天，你喊瓜巴了吗？", "color": "#FFFFFF", "size": 0.062,
                                 "sub": "《瓜巴镇·臭区组合》", "sub_color": "#9CA3AF", "sub_size": 0.032}
        specs[clip] = spec
        total += D + (tail10 if clip == "10_guaba_friends" else 0.0)
    for clip, spec in specs.items():
        d = os.path.join(CLIPS, clip)
        json.dump(spec, open(os.path.join(d, "extras.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
        shutil.copyfile(BGM, os.path.join(d, "audio", "music.mp3"))
        print("%-18s dur %.2fs  offset %5.2fs  ops %d" % (clip, durs[clip], spec["music_offset"], len(spec["ops"])))
    print("full film duration %.2fs (BGM %.2fs)" % (total, 98.27))


if __name__ == "__main__":
    build()

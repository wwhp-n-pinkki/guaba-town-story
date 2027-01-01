# -*- coding: utf-8 -*-
"""extras.json for the five 《瓜巴镇·串子牛子》 clips + continuous BGM (audio/music.mp3 + offsets).

Needs every clip's audio/mixed_meta.json and timings.json (run _guaba_voice.py first).
"""
import json
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = os.path.join(ROOT, "bounce", "clips")
BGM = os.path.join(ROOT, "assets", "generated", "bgm", "DR_MARIO_FEVER_FEVER_CLEAR.mp3")
ORDER = ["11_cz_chuanzi", "12_cz_genshin", "13_cz_wuwa", "14_cz_hsr", "15_cz_hour"]
YEL, WHT, RED = "#FFD21E", "#FFFFFF", "#D91E2B"
FPS = 24


def meta(clip):
    return json.load(open(os.path.join(CLIPS, clip, "audio", "mixed_meta.json"), encoding="utf8"))


def tl(m, i, frac=0.0):
    return m[i]["t0"] + (m[i]["t1"] - m[i]["t0"]) * frac


def dur(clip):
    return json.load(open(os.path.join(CLIPS, clip, "timings.json"), encoding="utf8"))["duration"]


def card(t0, t1, lines, **kw):
    d = {"op": "card", "t0": round(max(0.0, t0), 3), "t1": round(t1, 3), "lines": lines}
    d.update(kw)
    return d


def title(text, t0, t1, size=0.08, sub=None):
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
    tail = 0.5
    for clip in ORDER:
        m = meta(clip)
        D = durs[clip]
        ops = []
        if clip == "11_cz_chuanzi":
            ops.append(title("瓜巴镇·串子牛子", 0.0, m[0]["t0"] + 2.6, size=0.084, sub="第二集 · 串子"))
            ops.append(card(tl(m, 2, 0.50), m[3]["t1"] + 0.10,
                            [{"text": "一小时没串 = 变区", "size": 0.058, "color": "#FFE14D", "y": 0.865, "stroke": 0.09}],
                            box={"color": "#101010", "alpha": 0.78, "outline": YEL}, pop=0.10, fade=0.08))
        elif clip == "12_cz_genshin":
            ops.append(fade(0.0, 0.13, 0.9, 0.0))
            ops.append(title("第一串 · 感觉不如原神", m[0]["t0"] + 0.05, m[0]["t1"] - 0.05, size=0.078))
        elif clip == "13_cz_wuwa":
            ops.append(fade(0.0, 0.13, 0.9, 0.0))
            ops.append(title("第二串 · 感觉不如鸣潮", m[0]["t0"] + 0.05, m[0]["t1"] - 0.05, size=0.078))
        elif clip == "14_cz_hsr":
            ops.append(fade(0.0, 0.13, 0.9, 0.0))
            ops.append(title("第三串 · 感觉不如星穹铁道", m[0]["t0"] + 0.05, m[0]["t1"] - 0.05, size=0.068))
        elif clip == "15_cz_hour":
            ops.append(fade(0.0, 0.13, 0.9, 0.0))
            ops.append(title("第四串 · 一小时不串", m[0]["t0"] + 0.05, m[0]["t1"] - 0.05, size=0.08))
            # countdown 10..1 from the start of beat 4 ("只剩最后十秒") to "时间到" inside beat 10
            t_cd0 = m[4]["t0"] + 0.10
            t_shi = tl(m, 10, 0.30)                 # 咔嚓——时间到 · 闹钟响的那一刻
            step = (t_shi - t_cd0) / 10.0
            for k, n in enumerate(range(10, 0, -1)):
                ops.append(card(t_cd0 + k * step, t_cd0 + (k + 1) * step,
                                [{"text": str(n), "size": 0.115, "color": "#FF4D4D", "y": 0.115, "x": 0.86,
                                  "stroke": 0.1}],
                                box={"color": "#101010", "alpha": 0.55, "outline": "#FFD21E"}, pop=0.04, fade=0.02))
            ops.append(card(t_shi, t_shi + 0.85,
                            [{"text": "时间到！", "size": 0.09, "color": WHT, "y": 0.42, "stroke": 0.06}],
                            box={"color": RED, "alpha": 0.93, "outline": WHT}, pop=0.10, shake=0.012, fade=0.08))
            ops.append(fade(t_shi, t_shi + 0.16, 0.95, 0.0))
            # white flash into the quiet last beat
            ops.append(fade(m[11]["t0"] - 0.10, m[11]["t0"] + 0.16, 0.95, 0.0))
            # ending title over the last beat
            t_start = tl(m, 11, 0.22)
            ops.append(card(t_start, m[11]["t1"] + 0.12, [
                {"text": "《瓜巴镇·串子牛子》", "size": 0.08, "color": YEL, "y": 0.38, "stroke": 0.12},
                {"text": "在瓜巴镇，千万别问牛子‘这游戏好玩吗’", "size": 0.04, "color": WHT, "y": 0.455, "stroke": 0.1}],
                pop=0.16, fade=0.06))
            # final beat: black card, big white 瓜巴 (spoken by 大肥鱼)
            b = m[12]
            # the beat's video runs until the clip's timings duration D (voice tail), then the appended tail frames
            # (tail_card 瓜巴) continue the very same card -> black + 瓜巴 must cover the whole span up to D
            t_end = D + 0.001
            ops.append({"op": "black", "t0": round(b["t0"] - 0.04, 3), "t1": round(t_end, 3)})
            # one continuous 瓜巴 card: pop-in on the beat, then the tail frames continue the exact same card
            # (same y 0.47 / stroke 0.06 / size 0.20 as tail_card, no fade-out) -> it appears only once
            ops.append(card(b["t0"] + 0.04, t_end,
                            [{"text": "瓜巴", "size": 0.20, "color": WHT, "y": 0.47, "stroke": 0.06}],
                            pop=0.14))
        if clip != "15_cz_hour":
            ops.append(fade(D - 0.10, D + 0.001, 0.0, 0.9))
        spec = {"ops": ops, "music_offset": round(total, 3)}
        if clip == "15_cz_hour":
            spec["tail"] = tail
            spec["tail_card"] = {"text": "瓜巴", "color": "#FFFFFF", "size": 0.20}
        specs[clip] = spec
        total += D + (tail if clip == "15_cz_hour" else 0.0)
    for clip, spec in specs.items():
        d = os.path.join(CLIPS, clip)
        json.dump(spec, open(os.path.join(d, "extras.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
        shutil.copyfile(BGM, os.path.join(d, "audio", "music.mp3"))
        print("%-16s dur %.2fs  offset %5.2fs  ops %d" % (clip, durs[clip], spec["music_offset"], len(spec["ops"])))
    print("full film duration %.2fs" % total)


if __name__ == "__main__":
    build()

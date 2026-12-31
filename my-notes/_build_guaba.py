# -*- coding: utf-8 -*-
"""Builds the five 《瓜巴镇·臭区组合》 clips (script.txt + plan.json + story.py).

v3 (2026-01-01): speaker names are no longer spoken before their lines (lines are just 「...」);
beats in 「」 are voiced by the edge voice (云希, unchanged), the rest (narration) by the local Breeze voice
"dafeiyu" (see _guaba_voice.py). Actions anchor on words with "@词" / "@词#k" (k-th occurrence), resolved to "wN"
here so re-tokenising after a script edit never breaks an anchor.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
import zh_text as Z  # noqa: E402

CLIPS = os.path.join(ROOT, "bounce", "clips")
STUB = '''import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import plan_story  # noqa: E402
FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))
'''
CAST = {"yule": "red", "laocai": "jax", "yingrong": "theo", "ben": "ben"}
M = {"yule": [-5.2, 0.6, 0], "laocai": [0, 0.9, 0], "yingrong": [5.2, 0.6, 0]}


def place3():
    return {k: list(v) for k, v in M.items()}


def face(who, f, at=0):
    return {"who": who, "do": "face", "face": f, "at": at}


def plain(*who):
    return [face(w, w, 0) for w in who]


def sh(at, on, size="medium", height="chest", az=0, **kw):
    d = {"at": at, "on": on, "size": size, "height": height, "az": az}
    d.update(kw)
    return d


def maggot(mid, scale=1.5, wiggle=16, **kw):
    d = {"id": mid, "style": "maggot", "scale": scale, "wiggle": wiggle}
    d.update(kw)
    return d


clips = {}

# ------------------------------------------------------------------ 06 第 0 段《瓜巴镇的规矩》
clips["06_guaba_rules"] = [
    {"text": "瓜巴镇有个铁规矩：不管是谁，每天睡醒第一句话，必须喊一声——瓜巴！", "set": "school_front",
     "place": {"laocai": [0, 0.9, 0], "yule": [-5.2, 0.6, 0], "yingrong": [10.6, 0.6, 90]},
     "do": [{"who": "yingrong", "do": "run", "to": [5.2, 0.6], "at": 0}] + plain("yule", "laocai", "yingrong") + [
         {"who": "yingrong", "do": "turn", "yaw": 0, "at": "@喊一声"},
         {"who": "laocai", "do": "hop", "at": "@瓜巴"}, {"who": "yule", "do": "hop", "at": "@瓜巴"}],
     "life": [0, 0],
     "shots": [sh(0, "yingrong", "medium", "chest", 0, follow=True, move="push", amount=0.45),
               sh("@规矩", "laocai"), sh("@第一句", "yule"),
               sh("@喊一声", ["yule", "laocai", "yingrong"], "group", "chest", 0, world_az=True)]},
    {"text": "要是忘了喊，那这一天，他就会变成——区。", "set": "bedroom",
     "place": {"ben": [0, 0.3, 0]},
     "do": [face("ben", "neutral", 0), face("ben", "worried", "@忘"),
            {"who": "ben", "do": "look", "turn": 30, "nod": 8, "at": "@他"}, face("ben", "worried", "@变成")],
     "life": [0, 0],
     "shots": [sh(0, "ben"), sh("@他", "ben", "close")]},
    {"text": "「啊……今天星期几来着？」", "set": "bedroom",
     "place": {"ben": [0, 0.3, 0]},
     "do": [face("ben", "worried", 0), {"who": "ben", "do": "look", "turn": 25, "nod": 12, "at": "@星期"}],
     "life": [0, 0],
     "shots": [sh(0, "ben", "medium")]},
    {"text": "就像这样。", "set": "bedroom",
     "place": {"ben": [0, 0.3, 0]},
     "do": [face("ben", "worried", 0), {"who": "ben", "do": "turkey", "id": "m1", "at": "@这样"}],
     "turkeys": [maggot("m1")],
     "life": [0, 0],
     "shots": [sh(0, "ben", "medium", "chest", 0, punch="@这样")]},
    {"text": "没错，区就是蛆。", "set": "bedroom",
     "place": {},
     "do": [],
     "turkeys": [maggot("m1", scale=1.6, wiggle=18, at=[0, 0.3, 0], show=0)],
     "life": [0, 0],
     "shots": [sh(0, {"x": 0, "y": 0.3}, "medium")]},
    {"text": "而娱乐、影融、牢菜三个人，是镇上出了名的赌博仙人。", "set": "school_front",
     "place": place3(),
     "do": plain("yule", "laocai", "yingrong") + [
         {"who": "yule", "do": "hop", "at": "@娱乐"}, {"who": "yingrong", "do": "hop", "at": "@影融"},
         {"who": "laocai", "do": "hop", "at": "@牢菜"}, {"who": "yule", "do": "point", "at": "@赌博"}],
     "life": [0, 0],
     "shots": [sh(0, ["yule", "laocai", "yingrong"], "group", "chest", 0, world_az=True),
               sh("@人", ["yule", "yingrong"]), sh("@出了名", ["laocai", "yingrong"])]},
    {"text": "他们每天睁开眼睛第一件事，就是凑到一起赌一把。", "set": "cafeteria",
     "place": place3(),
     "do": plain("yule", "laocai", "yingrong") + [
         {"who": "yule", "do": "look", "turn": -25, "at": "@凑"}, {"who": "laocai", "do": "look", "turn": 25, "at": "@凑"},
         {"who": "yingrong", "do": "look", "turn": 25, "at": "@凑"}, face("yingrong", "grin", "@赌"),
         {"who": "yule", "do": "hop", "at": "@赌"}],
     "life": [0, 0],
     "shots": [sh(0, ["yule", "laocai", "yingrong"], "wide", "high", 0, world_az=True), sh("@睁开眼睛", "yule"),
               sh("@凑", ["laocai", "yingrong"])]},
    {"text": "「老规矩，谁输，明天睡醒不许说瓜巴。」", "set": "cafeteria",
     "place": place3(),
     "do": [face("yule", "smug", "@老规矩"), {"who": "yule", "do": "point", "xy": [0, 0.9], "at": "@谁"},
            face("yingrong", "smug", "@明天"), face("laocai", "worried", "@睡醒")],
     "life": [0, 0],
     "shots": [sh(0, "yule", "close", "chest", 0, punch="@谁"), sh("@明天", ["laocai", "yingrong"])]},
    {"text": "「当一整天区。」", "set": "cafeteria",
     "place": place3(),
     "do": [face("laocai", "grin", "@当"), {"who": "laocai", "do": "hop", "at": "@区"}],
     "life": [0, 0],
     "shots": [sh(0, "laocai", "close")]},
    {"text": "「成交。」", "set": "cafeteria",
     "place": place3(),
     "do": [face("yingrong", "grin", "@成交"), {"who": "yingrong", "do": "hop", "at": "@成交"}],
     "life": [0, 0],
     "shots": [sh(0, "yingrong", "close", "chest", 0, punch="@成交")]},
]

# ------------------------------------------------------------------ 07 第 1 段《云顶之弈》
clips["07_guaba_tft"] = [
    {"text": "第一局，云顶之弈。", "set": "cafeteria",
     "place": {"yule": [-5.2, 0.6, 0], "laocai": [0, 0.9, 0], "yingrong": [10.6, 0.6, 90]},
     "do": [{"who": "yingrong", "do": "run", "to": [5.2, 0.6], "at": 0}] + plain("yule", "laocai", "yingrong"),
     "life": [0, 0],
     "shots": [sh(0, "yingrong", "medium", "chest", 0, follow=True, move="push", amount=0.45)]},
    {"text": "影融和娱乐早就串通好了，一左一右，专门卡牢菜的牌。", "set": "cafeteria",
     "place": place3(),
     "do": [face("yule", "smug", "@娱乐"), face("yingrong", "smug", "@串通"),
            {"who": "yule", "do": "point", "xy": [0, 0.9], "at": "@一左一右"},
            {"who": "yingrong", "do": "point", "xy": [0, 0.9], "at": "@一左一右"}, face("laocai", "shock", "@卡牢")],
     "life": [0, 0],
     "shots": [sh(0, "yule", "close"), sh("@娱乐", "yingrong", "close"), sh("@一左一右", "laocai", "medium", "chest", 0, punch="@卡牢")]},
    {"text": "牢菜左等右等，一张想要的牌都没拿到。", "set": "cafeteria",
     "place": place3(),
     "do": [face("laocai", "worried", "@左"), {"who": "laocai", "do": "look", "turn": -30, "at": "@左"},
            {"who": "laocai", "do": "look", "turn": 30, "at": "@右"}, face("laocai", "shock", "@一张")],
     "life": [0, 0],
     "shots": [sh(0, "laocai", "medium", "chest", 0, move="push", amount=0.3), sh("@一张", "laocai", "close")]},
    {"text": "「我的牌呢？我那么大一张牌呢？」", "set": "cafeteria",
     "place": place3(),
     "do": [face("laocai", "worried", "@我"), {"who": "laocai", "do": "look", "nod": 10, "at": "@牌"},
            face("laocai", "shock", "@那么"), {"who": "laocai", "do": "hop", "at": "@一张"}],
     "life": [0, 0],
     "shots": [sh(0, "laocai", "close", "chest", 0, punch="@那么")]},
    {"text": "输得干干净净。", "set": "cafeteria",
     "place": place3(),
     "do": [face("yingrong", "smug", 0), face("yule", "grin", 0), face("laocai", "sad", 0)],
     "life": [0, 0],
     "shots": [sh(0, ["yule", "laocai", "yingrong"], "medium", "chest", 0, world_az=True)]},
    {"text": "「承让承让。」", "set": "cafeteria",
     "place": place3(),
     "do": [face("yingrong", "smug", "@承"), {"who": "yingrong", "do": "nod", "at": "@承"},
            {"who": "yingrong", "do": "nod", "at": "@承#2"}],
     "life": [0, 0],
     "shots": [sh(0, "yingrong", "close")]},
    {"text": "「明天见咯，区总。」", "set": "cafeteria",
     "place": place3(),
     "do": [face("yule", "grin", "@明天"), {"who": "yule", "do": "wave", "at": "@明天"},
            {"who": "yule", "do": "point", "xy": [0, 0.9], "at": "@区"}],
     "life": [0, 0],
     "shots": [sh(0, "yule", "close")]},
    {"text": "「你们俩给我等着！」", "set": "cafeteria",
     "place": place3(),
     "do": [face("laocai", "furious", "@你们"), {"who": "laocai", "do": "point", "xy": [-2.0, 4.0], "at": "@给"}],
     "life": [0, 0],
     "shots": [sh(0, "laocai", "close", "chest", 0, punch="@给")]},
    {"text": "气得牢菜脸都红了。可规矩就是规矩。", "set": "cafeteria",
     "place": place3(),
     "do": [face("laocai", "furious", 0), face("yule", "smug", "@可"), face("yingrong", "smug", "@可")],
     "life": [0, 0],
     "shots": [sh(0, ["yule", "laocai", "yingrong"], "medium", "chest", 0, world_az=True), sh("@可", "laocai", "close")]},
    {"text": "第二天，牢菜信守承诺，当了一整天区。", "set": "bedroom",
     "place": {"laocai": [0, 0.3, 0]},
     "do": [face("laocai", "worried", "@第二天"), {"who": "laocai", "do": "turkey", "id": "m2", "at": "@当"}],
     "turkeys": [maggot("m2")],
     "life": [0, 0],
     "shots": [sh(0, "laocai", "medium"), sh("@当", {"x": 0, "y": 0.3}, "medium", "chest", 0, punch="@当")]},
]

# ------------------------------------------------------------------ 08 第 2 段《火影忍者》
clips["08_guaba_naruto"] = [
    {"text": "第二局，火影忍者。", "set": "school_hall",
     "place": {"laocai": [-5.2, 0.6, 0], "yingrong": [0, 0.9, 0], "yule": [10.6, 0.6, 90]},
     "do": [{"who": "yule", "do": "run", "to": [5.2, 0.6], "at": 0}] + plain("yule", "laocai", "yingrong") + [
         face("laocai", "grin", 0), face("yingrong", "worried", "@火影")],
     "life": [0, 0],
     "shots": [sh(0, "yule", "medium", "chest", 0, follow=True, move="push", amount=0.45),
               sh("@火影", "yingrong", "medium")]},
    {"text": "牢菜和娱乐掏出超标犬忍者，骨架鹰佐。", "set": "school_hall",
     "place": {"laocai": [-5.2, 0.6, 0], "yingrong": [0, 0.9, 0], "yule": [5.2, 0.6, 0]},
     "do": [face("laocai", "furious", "@掏出"), face("yule", "grin", "@掏出"),
            {"who": "laocai", "do": "hop", "at": "@骨架"}, {"who": "yule", "do": "hop", "at": "@骨架"},
            {"who": "laocai", "do": "skeleton", "at": "@骨架", "dur": 1.1},
            {"who": "yule", "do": "skeleton", "at": "@骨架", "dur": 1.1},
            {"who": "yingrong", "do": "shock", "at": "@骨架"}],
     "life": [0, 0],
     "shots": [sh(0, ["laocai", "yingrong", "yule"], "wide", "chest", 0, world_az=True, punch="@骨架"),
               sh("@掏出", ["laocai", "yule"], "medium", "chest", 0, world_az=True)]},
    {"text": "两人一左一右扑上去，像两条野狗一样，把影融咬得体无完肤。", "set": "school_hall",
     "place": {"laocai": [-8.6, 0.6, -90], "yingrong": [0, 0.9, 0], "yule": [8.6, 0.6, 90]},
     "do": [face("yingrong", "terror", "@两人"), {"who": "yingrong", "do": "shock", "at": "@扑上去"},
            {"who": "laocai", "do": "run", "to": [-3.4, 0.9], "at": "@扑上去"},
            {"who": "yule", "do": "run", "to": [3.4, 0.9], "at": "@扑上去"},
            {"who": "yingrong", "do": "fall", "at": "@咬"},
            {"who": "yingrong", "do": "face", "face": "pain", "at": "@咬"},
            {"who": "yingrong", "do": "skeleton", "at": "@咬", "dur": 1.0}],
     "life": [0, 0],
     "shots": [sh(0, "yingrong", "close", "chest", 0, punch="@扑上去"),
               sh("@扑上去", "laocai", "medium", "chest", 0, follow=True, move="push", amount=0.4),
               sh("@野狗", "yule", "medium", "chest", 0, follow=True, move="push", amount=0.4),
               sh("@咬", "yingrong", "medium", "ground", 20, punch="@咬")]},
    {"text": "「超标忍者闹麻了！」", "set": "school_hall",
     "place": {"laocai": [-3.4, 0.9, 0], "yingrong": [0, 0.9, 0], "yule": [3.4, 0.9, 0]},
     "do": [face("laocai", "grin", 0), face("yule", "grin", 0),
            {"who": "yingrong", "do": "lie", "x": 0, "y": 1.2, "z": 0.0, "yaw": 0, "face": "pain", "at": 0},
            {"who": "yingrong", "do": "point", "at": "@超标"}, face("yingrong", "angry", "@闹麻")],
     "life": [0, 0],
     "shots": [sh(0, "yingrong", "close", "high", 25, punch="@闹麻")]},
    {"text": "第二天早上，影融变成了一条区。", "set": "driveway",
     "place": {"yingrong": [0, 0.6, 0]},
     "do": [face("yingrong", "worried", "@第二天"), {"who": "yingrong", "do": "turkey", "id": "m3", "at": "@变成"}],
     "turkeys": [maggot("m3")],
     "life": [0, 0],
     "shots": [sh(0, "yingrong", "medium"), sh("@变成", {"x": 0, "y": 0.6}, "medium", "chest", 0, punch="@变成")]},
    {"text": "「哟，这不是区哥吗？」", "set": "driveway",
     "place": {"laocai": [-8.6, 0.6, -90]},
     "do": [{"who": "laocai", "do": "run", "to": [-3.6, 0.6], "at": 0}, face("laocai", "grin", "@哟"),
            {"who": "laocai", "do": "point", "xy": [0, 0.3], "at": "@区哥"}],
     "turkeys": [maggot("m3", wiggle=14, at=[0, 0.3, 0], show=0)],
     "life": [0, 0],
     "shots": [sh(0, "laocai", "medium", "chest", 0, punch="@哟")]},
    {"text": "「区哥快跑啊！」", "set": "driveway",
     "place": {"yule": [4.8, 0.6, 0]},
     "do": [face("yule", "happy", "@区哥"), {"who": "yule", "do": "hop", "at": "@区哥"},
            {"who": "yule", "do": "point", "xy": [0, 0.3], "at": "@快"}],
     "turkeys": [maggot("m3", wiggle=14, at=[0, 0.3, 0], show=0)],
     "life": [0, 0],
     "shots": [sh(0, "yule", "close", "chest", 0, punch="@区哥")]},
    {"text": "影融被牢菜和娱乐追着嘲笑了一整条街。", "set": "driveway",
     "place": {"yule": [4.6, -0.1, 90], "laocai": [8.2, 0.9, 90]},
     "do": [{"who": "yule", "do": "run", "to": [-1.6, -0.1], "at": "@追着"}, {"who": "laocai", "do": "run", "to": [2.0, 0.9], "at": "@追着"},
            face("yule", "grin", 0), face("laocai", "happy", 0)],
     "turkeys": [maggot("m3", wiggle=18, speed=10.0, at=[-1.2, 0.3, 0], walk=[["@追着", -8.5, 0.3]])],
     "life": [0, 0],
     "shots": [sh(0, "yule", "medium", "chest", 0, follow=True, move="push", amount=0.35),
               sh("@嘲笑", {"x": -8.3, "y": 0.3}, "medium")]},
]

# ------------------------------------------------------------------ 09 第 3 段《游戏王编年史》
clips["09_guaba_ygo"] = [
    {"text": "第三局，游戏王编年史。", "set": "cafeteria",
     "place": {"yule": [-5.2, 0.6, 0], "laocai": [0, 0.9, 0], "yingrong": [10.6, 0.6, 90]},
     "do": [{"who": "yingrong", "do": "run", "to": [5.2, 0.6], "at": 0}] + plain("yule", "laocai", "yingrong") + [
         face("yule", "grin", 0), face("laocai", "grin", 0), face("yingrong", "grin", "@游戏王")],
     "life": [0, 0],
     "shots": [sh(0, "yingrong", "medium", "chest", 0, follow=True, move="push", amount=0.45),
               sh("@游戏王", "yingrong", "close", "chest", 0, punch="@编年史")]},
    {"text": "娱乐抽到了一套根本不会玩的卡组，急得抓着人就问。", "set": "cafeteria",
     "place": place3(),
     "do": [face("yule", "worried", "@根本"), {"who": "yule", "do": "look", "turn": -35, "at": "@抓"},
            {"who": "yule", "do": "hop", "at": "@抓"}],
     "life": [0, 0],
     "shots": [sh(0, "yule", "medium", "chest", 0, move="push", amount=0.3), sh("@抓", ["yule", "laocai"])]},
    {"text": "「这张什么意思？这个连锁怎么算？墓地又是什么？」", "set": "cafeteria",
     "place": place3(),
     "do": [face("yule", "worried", "@这张"), {"who": "yule", "do": "look", "turn": -20, "at": "@这张"},
            {"who": "yule", "do": "look", "turn": 20, "at": "@这个"}, face("yingrong", "sus", "@这个"),
            {"who": "yingrong", "do": "look", "turn": 25, "at": "@连锁"}, face("yule", "worried", "@墓地")],
     "life": [0, 0],
     "shots": [sh(0, "yule", "close"), sh("@这个", ["yingrong", "yule"]), sh("@墓地", "yule", "close")]},
    {"text": "「你倒是出牌啊。」", "set": "cafeteria",
     "place": place3(),
     "do": [face("yingrong", "sus", "@你"), {"who": "yingrong", "do": "point", "xy": [-1.5, 0.8], "at": "@出牌"}],
     "life": [0, 0],
     "shots": [sh(0, "yingrong", "close", "chest", 0, punch="@出牌")]},
    {"text": "「时间要到了。」", "set": "cafeteria",
     "place": place3(),
     "do": [face("laocai", "smug", "@时间"), {"who": "laocai", "do": "nod", "at": "@要"}],
     "life": [0, 0],
     "shots": [sh(0, "laocai", "close")]},
    {"text": "结果，超时，直接判负。", "set": "cafeteria",
     "place": place3(),
     "do": [face("laocai", "smug", 0), face("yingrong", "sus", 0), {"who": "yule", "do": "shock", "at": "@超时"}],
     "life": [0, 0],
     "shots": [sh(0, ["yule", "laocai", "yingrong"], "wide", "high", 0, world_az=True, punch="@超时")]},
    {"text": "「卡了！卡了！」", "set": "cafeteria",
     "place": place3(),
     "do": [face("yule", "shock", "@卡"), {"who": "yule", "do": "hop", "at": "@卡"},
            face("yule", "angry", "@卡#2"), {"who": "yule", "do": "hop", "at": "@卡#2"}],
     "life": [0, 0],
     "shots": [sh(0, "yule", "close", "chest", 0, punch="@卡")]},
    {"text": "第二天，娱乐也变成了区。", "set": "bedroom",
     "place": {"yule": [0, 0.3, 0], "laocai": [-4.8, 1.9, 0], "yingrong": [4.8, 1.9, 0]},
     "do": [face("yule", "worried", "@第二天"), face("laocai", "grin", 0), face("yingrong", "grin", 0),
            {"who": "yule", "do": "turkey", "id": "m4", "at": "@变成"}],
     "turkeys": [maggot("m4")],
     "life": [0, 0],
     "shots": [sh(0, "yule", "medium"), sh("@变成", {"x": 0, "y": 0.3}, "medium", "chest", 0, punch="@变成")]},
    {"text": "三局三区，一个都没跑掉。", "set": "bedroom",
     "place": {"laocai": [-4.8, 1.9, 0], "yingrong": [4.8, 1.9, 0]},
     "do": [face("laocai", "grin", "@三局"), face("yingrong", "grin", "@三局"),
            {"who": "laocai", "do": "point", "xy": [0, 0.3], "at": "@三区"},
            {"who": "yingrong", "do": "point", "xy": [0, 0.3], "at": "@三区"},
            {"who": "yingrong", "do": "hop", "at": "@跑掉"}, {"who": "laocai", "do": "hop", "at": "@跑掉"}],
     "turkeys": [maggot("m4", wiggle=18, at=[0, 0.3, 0], show=0)],
     "life": [0, 0],
     "shots": [sh(0, ["laocai", "yingrong"]), sh("@三区", {"x": 0, "y": 0.3}, "medium")]},
]

# ------------------------------------------------------------------ 10 第 4 段《臭区组合》
clips["10_guaba_friends"] = [
    {"text": "虽然他们三个，天天互相攻击，互相看笑话。", "set": "school_front",
     "place": {"yule": [-5.2, 0.6, 0], "yingrong": [0, 0.9, 0], "laocai": [9.6, 0.6, 90]},
     "do": [{"who": "laocai", "do": "run", "to": [5.2, 0.6], "at": 0}, face("yule", "smug", "@互相攻击"),
            face("yingrong", "grin", "@互相攻击"), face("laocai", "furious", "@互相攻击"),
            {"who": "yule", "do": "point", "xy": [5.2, 0.6], "at": "@互相攻击"}, {"who": "yingrong", "do": "hop", "at": "@看笑话"}],
     "life": [0, 0],
     "shots": [sh(0, "laocai", "medium", "chest", 0, follow=True, move="push", amount=0.45),
               sh("@互相攻击", ["yule", "yingrong"]), sh("@看笑话", "laocai", "close")]},
    {"text": "但其实，他们是这个小镇里，最好的朋友。", "set": "school_front",
     "place": {"yule": [-5.4, 0.6, 0], "laocai": [0, 0.8, 0], "yingrong": [5.4, 0.6, 0]},
     "do": plain("yule", "laocai", "yingrong") + [
         face("yule", "happy", "@最好"), face("laocai", "happy", "@最好"), face("yingrong", "happy", "@最好"),
         {"who": "yule", "do": "hop", "at": "@最好"}, {"who": "yingrong", "do": "hop", "at": "@最好"}],
     "life": [0, 0],
     "shots": [sh(0, ["yule", "laocai", "yingrong"], "medium", "chest", 0, world_az=True, move="pull", amount=0.15),
               sh("@小镇", ["yule", "yingrong"], "medium", "chest", 0, world_az=True)]},
    {"text": "臭区组合，正式出道！", "set": "school_front",
     "place": {"yule": [-5.4, 0.6, 0], "laocai": [0, 0.8, 0], "yingrong": [5.4, 0.6, 0]},
     "do": [{"who": "yule", "do": "selfie", "at": "@臭区", "face": "smug"}, face("laocai", "grin", "@臭区"), face("yingrong", "grin", "@臭区"),
            {"who": "laocai", "do": "hop", "at": "@正式"}, {"who": "yingrong", "do": "hop", "at": "@正式"},
            {"who": "yule", "do": "hop", "at": "@正式"}],
     "life": [0, 0],
     "shots": [sh(0, ["yule", "laocai", "yingrong"], "close", "chest", 0, world_az=True, punch="@正式")]},
]


def tokenize(text):
    return Z.tokenize(text)


def resolve(beat, tokens, at):
    """'@词' or '@词#k' (k-th occurrence, 1-based) -> 'wN' (N 0-based token index)."""
    if not (isinstance(at, str) and at.startswith("@")):
        return at
    body = at[1:]
    occ = 1
    if "#" in body:
        body, k = body.rsplit("#", 1)
        occ = int(k)
    needle = Z.norm(body)
    hits = [i for i, t in enumerate(tokens) if needle in Z.norm(t)]
    if len(hits) < occ:
        raise ValueError("anchor %r not found in %r (tokens: %s)" % (at, beat["text"], " ".join(tokens)))
    return "w%d" % hits[occ - 1]


def resolve_beat(b):
    toks = tokenize(b["text"])
    b["_toks"] = toks
    for d in b.get("do", []):
        if "at" in d:
            d["at"] = resolve(b, toks, d["at"])
        for k in ("until", "kick", "punch"):
            if isinstance(d.get(k), str) and d[k].startswith("@"):
                d[k] = resolve(b, toks, d[k])
    for s in b.get("shots", []):
        for k in ("at", "punch", "kick"):
            if isinstance(s.get(k), str) and s[k].startswith("@"):
                s[k] = resolve(b, toks, s[k])
    for tk in b.get("turkeys", []):
        for w in tk.get("walk", []):
            if isinstance(w[0], str) and w[0].startswith("@"):
                w[0] = resolve(b, toks, w[0])
    return toks


if __name__ == "__main__":
    for name, beats in clips.items():
        d = os.path.join(CLIPS, name)
        os.makedirs(os.path.join(d, "audio"), exist_ok=True)
        for b in beats:
            toks = resolve_beat(b)
            b["voice"] = "edge" if "「" in b["text"] else "breeze"
        script = "".join(b["text"] for b in beats)
        open(os.path.join(d, "script.txt"), "w", encoding="utf8").write(script)
        cast = {k: v for k, v in CAST.items()
                if any(k in b.get("place", {}) or any(x.get("who") == k for x in b.get("do", [])) for b in beats)}
        clean = [{k: v for k, v in b.items() if not k.startswith("_")} for b in beats]
        json.dump({"cast": cast, "beats": clean}, open(os.path.join(d, "plan.json"), "w", encoding="utf8"),
                  ensure_ascii=False, indent=1)
        open(os.path.join(d, "story.py"), "w").write(STUB)
        print(name, len(beats), "beats", "edge:", sum(1 for b in beats if b["voice"] == "edge"),
              "breeze:", sum(1 for b in beats if b["voice"] == "breeze"))

# -*- coding: utf-8 -*-
"""Builds the five 《瓜巴镇·串子牛子》 clips (script.txt + plan.json + story.py).

Film 2 rules (2026-01-01): one caption = the whole sentence; one shot per sentence; narration = 大肥鱼 (breeze),
「」 lines = 云希 (edge); the last word of the film is 「瓜巴」 spoken by 大肥鱼 on a black card.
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
CAST = {"niuzi": "nora", "doctor_ak": "doctor_ak", "lumine": "lumine", "rover": "rover"}


def face(who, f, at=0):
    return {"who": who, "do": "face", "face": f, "at": at}


def plain(*who):
    return [face(w, "neutral", 0) for w in who]


def sh(at, on, size="medium", height="chest", az=0, **kw):
    d = {"at": at, "on": on, "size": size, "height": height, "az": az}
    d.update(kw)
    return d


clips = {}

# ------------------------------------------------------------------ 11 第 0 段《串子》
clips["11_cz_chuanzi"] = [
    {"text": "瓜巴镇有个新职业，叫串子。", "set": "school_front",
     "place": {"lumine": [-5.2, 0.6, 0], "rover": [0, 0.9, 0], "doctor_ak": [10.6, 0.6, 90]},
     "do": [{"who": "doctor_ak", "do": "run", "to": [5.2, 0.6], "at": 0}] + plain("lumine", "rover", "doctor_ak"),
     "life": [0, 0],
     "shots": [sh(0, "doctor_ak", "medium", "chest", 0, follow=True, move="push", amount=0.45)]},
    {"text": "干这行，工资高得离谱。", "set": "school_front",
     "place": {"lumine": [-5.2, 0.6, 0], "rover": [0, 0.9, 0], "doctor_ak": [5.2, 0.6, 0]},
     "do": [face("doctor_ak", "joy", 0), {"who": "doctor_ak", "do": "hop", "at": "@工资"},
            face("rover", "worried", 0), {"who": "rover", "do": "look", "turn": 25, "at": "@离谱"}],
     "life": [0, 0],
     "shots": [sh(0, "doctor_ak", "medium", "chest", 0)]},
    {"text": "但规矩也狠：超过一小时没串，当天就变成区。", "set": "school_front",
     "place": {"doctor_ak": [0, 0.6, 0]},
     "do": [face("doctor_ak", "worried", 0), {"who": "doctor_ak", "do": "look", "turn": -25, "nod": 8, "at": "@一小时"},
            face("doctor_ak", "shock", "@变成"),
            {"who": "doctor_ak", "do": "turkey", "id": "m1", "at": "@变成"}],
     "turkeys": [{"id": "m1", "style": "maggot", "scale": 1.5, "wiggle": 16}],
     "life": [0, 0],
     "shots": [sh(0, "doctor_ak", "medium", "chest", 0, move="push", amount=0.25, punch="@变成")]},
    {"text": "串子的工作，就是一句话，让一群人破防。", "set": "school_front",
     "place": {"niuzi": [-8.6, 0.6, -90]},
     "do": [face("niuzi", "niuzi", 0), {"who": "niuzi", "do": "walk", "to": [-3.2, 0.6], "at": 0}],
     "turkeys": [{"id": "m1", "style": "maggot", "scale": 1.5, "wiggle": 16, "at": [5.2, 0.6, 0], "show": 0}],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "medium", "chest", 0, follow=True, move="push", amount=0.35)]},
    {"text": "牛子，是镇上最厉害的串子之一。", "set": "school_front",
     "place": {"niuzi": [0, 0.9, 0], "lumine": [-5.2, 0.6, 0], "rover": [5.2, 0.6, 0]},
     "do": [face("niuzi", "niuzi", 0), {"who": "niuzi", "do": "look", "nod": 8, "at": "@最厉害"},
            face("lumine", "neutral", 0), face("rover", "neutral", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0, move="push", amount=0.25)]},
    {"text": "他每句话，都宛如真情流露。", "set": "school_front",
     "place": {"niuzi": [0, 0.9, 0], "lumine": [-5.2, 0.6, 0], "rover": [5.2, 0.6, 0]},
     "do": [face("niuzi", "grin", 0), {"who": "niuzi", "do": "look", "nod": -6, "at": "@每句话"},
            {"who": "niuzi", "do": "hop", "at": "@真情"},
            face("lumine", "sus", 0), face("rover", "sus", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0)]},
    {"text": "串得发了狠、忘了情，句句都是精髓。", "set": "school_front",
     "place": {"niuzi": [0, 0.9, 0], "lumine": [-5.2, 0.6, 0], "rover": [5.2, 0.6, 0]},
     "do": [face("niuzi", "grin", 0), {"who": "niuzi", "do": "hop", "at": "@精髓"},
            face("rover", "shock", "@精髓"), face("lumine", "shock", "@精髓")],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0, move="push", amount=0.3, punch="@精髓")]},
    {"text": "几乎没人，串得过他。", "set": "school_front",
     "place": {"niuzi": [0, 0.9, 0], "lumine": [-5.2, 0.6, 0], "rover": [5.2, 0.6, 0]},
     "do": [face("niuzi", "smug", 0), {"who": "niuzi", "do": "hop", "at": "@没人"},
            face("lumine", "worried", 0), face("rover", "worried", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0)]},
]

# ------------------------------------------------------------------ 12 第 1 段《感觉不如原神》
clips["12_cz_genshin"] = [
    {"text": "这天，博士抱着手机，笑得合不拢嘴。", "set": "cafeteria",
     "place": {"doctor_ak": [10.6, 0.6, 90]},
     "do": [{"who": "doctor_ak", "do": "run", "to": [0, 0.6], "at": 0}, face("doctor_ak", "joy", 0),
            {"who": "doctor_ak", "do": "look", "nod": -6, "at": "@抱着"},
            face("doctor_ak", "happy", "@合不拢嘴"), {"who": "doctor_ak", "do": "hop", "at": "@合不拢嘴"}],
     "life": [0, 0],
     "shots": [sh(0, "doctor_ak", "medium", "chest", 0, follow=True, move="push", amount=0.4)]},
    {"text": "「明日方舟真好玩！」", "hl": ["明日方舟真好玩"], "set": "cafeteria",
     "place": {"doctor_ak": [0, 0.6, 0]},
     "do": [face("doctor_ak", "happy", 0), {"who": "doctor_ak", "do": "hop", "at": "@真好玩"}],
     "life": [0, 0],
     "shots": [sh(0, "doctor_ak", "close", "chest", 0, punch="@真好玩")]},
    {"text": "牛子想都没想，脱口而出。", "set": "cafeteria",
     "place": {"doctor_ak": [0, 0.6, 0], "niuzi": [-8.6, 0.6, -90]},
     "do": [face("niuzi", "niuzi", 0), {"who": "niuzi", "do": "walk", "to": [-3.4, 0.6], "at": 0},
            face("doctor_ak", "happy", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "medium", "chest", 0, follow=True, move="push", amount=0.4)]},
    {"text": "「感觉不如原神。」", "hl": ["感觉不如原神"], "set": "cafeteria",
     "place": {"doctor_ak": [0, 0.6, 0], "niuzi": [-4.6, 0.6, 0]},
     "do": [face("niuzi", "niuzi", 0), {"who": "niuzi", "do": "look", "nod": 4, "at": "@原神"},
            face("doctor_ak", "happy", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0)]},
    {"text": "「……啊？」", "set": "cafeteria",
     "place": {"doctor_ak": [0, 0.6, 0]},
     "do": [face("doctor_ak", "shock", 0), {"who": "doctor_ak", "do": "shock", "at": "@啊"}],
     "life": [0, 0],
     "shots": [sh(0, "doctor_ak", "close", "chest", 0, punch="@啊")]},
    {"text": "第一单，开张了。", "set": "cafeteria",
     "place": {"doctor_ak": [0, 0.6, 0], "niuzi": [-4.6, 0.6, 0]},
     "do": [face("niuzi", "smug", 0), {"who": "niuzi", "do": "wave", "at": "@开张"},
            face("doctor_ak", "shock", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0)]},
    {"text": "「你再说一遍？！」", "set": "cafeteria",
     "place": {"doctor_ak": [0, 0.6, 0], "niuzi": [-5.2, 0.6, 0]},
     "do": [face("doctor_ak", "angry", 0), {"who": "doctor_ak", "do": "point", "xy": [-5.2, 0.9], "at": "@再说"},
            {"who": "doctor_ak", "do": "hop", "at": "@一遍"}],
     "life": [0, 0],
     "shots": [sh(0, "doctor_ak", "close", "chest", 0, punch="@再说")]},
    {"text": "「孝子社区闹麻了。」", "hl": ["闹麻了"], "set": "cafeteria",
     "place": {"doctor_ak": [0, 0.6, 0], "niuzi": [-5.2, 0.6, 0]},
     "do": [face("niuzi", "niuzi", 0), {"who": "niuzi", "do": "look", "nod": 6, "at": "@闹麻"},
            face("doctor_ak", "angry", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0)]},
    {"text": "博士当场破防，抱着手机哭了。", "set": "cafeteria",
     "place": {"doctor_ak": [0, 0.6, 0], "niuzi": [-5.2, 0.6, 0]},
     "do": [face("doctor_ak", "cry", 0), {"who": "doctor_ak", "do": "fall", "at": "@破防"},
            face("niuzi", "smug", 0)],
     "life": [0, 0],
     "shots": [sh(0, "doctor_ak", "wide", "ground", 30, move="pull", amount=0.2)]},
]

# ------------------------------------------------------------------ 13 第 2 段《感觉不如鸣潮》
clips["13_cz_wuwa"] = [
    {"text": "没过多久，旅行者抽到了新角色。", "set": "school_front",
     "place": {"lumine": [10.6, 0.6, 90]},
     "do": [{"who": "lumine", "do": "run", "to": [0, 0.6], "at": 0}, face("lumine", "joy", 0),
            {"who": "lumine", "do": "hop", "at": "@抽到"}, {"who": "lumine", "do": "hop", "at": "@新角色"}],
     "life": [0, 0],
     "shots": [sh(0, "lumine", "medium", "chest", 0, follow=True, move="push", amount=0.4)]},
    {"text": "「原神真好玩！」", "hl": ["原神真好玩"], "set": "school_front",
     "place": {"lumine": [0, 0.6, 0]},
     "do": [face("lumine", "happy", 0), {"who": "lumine", "do": "hop", "at": "@真好玩"}],
     "life": [0, 0],
     "shots": [sh(0, "lumine", "close", "chest", 0, punch="@真好玩")]},
    {"text": "牛子又路过。", "set": "school_front",
     "place": {"lumine": [0, 0.6, 0], "niuzi": [-8.6, 0.6, -90]},
     "do": [face("niuzi", "niuzi", 0), {"who": "niuzi", "do": "walk", "to": [-3.6, 0.6], "at": 0},
            face("lumine", "happy", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "medium", "chest", 0, follow=True, move="push", amount=0.4)]},
    {"text": "「感觉不如鸣潮。」", "hl": ["感觉不如鸣潮"], "set": "school_front",
     "place": {"lumine": [0, 0.6, 0], "niuzi": [-4.8, 0.6, 0]},
     "do": [face("niuzi", "niuzi", 0), {"who": "niuzi", "do": "look", "nod": 4, "at": "@鸣潮"},
            face("lumine", "happy", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0)]},
    {"text": "「原神怎么你了？！」", "set": "school_front",
     "place": {"lumine": [0, 0.6, 0], "niuzi": [-5.2, 0.6, 0]},
     "do": [face("lumine", "angry", 0), {"who": "lumine", "do": "hop", "at": "@怎么"},
            {"who": "lumine", "do": "point", "xy": [-5.2, 0.9], "at": "@你"}],
     "life": [0, 0],
     "shots": [sh(0, "lumine", "close", "chest", 0, punch="@你")]},
    {"text": "「瑝珑今州也有山，黎那汐塔也有水。」", "hl": ["瑝珑今州也有山", "黎那汐塔也有水"], "set": "school_front",
     "place": {"lumine": [0, 0.6, 0], "niuzi": [-4.8, 0.6, 0]},
     "do": [face("niuzi", "niuzi", 0), {"who": "niuzi", "do": "look", "nod": -4, "at": "@有山"},
            face("niuzi", "grin", "@有水"), {"who": "lumine", "do": "look", "turn": 25, "at": "@有水"}],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0, move="push", amount=0.2)]},
    {"text": "「你再说一遍！」", "set": "school_front",
     "place": {"lumine": [0, 0.6, 0], "niuzi": [-5.2, 0.6, 0]},
     "do": [face("lumine", "furious", 0), {"who": "lumine", "do": "hop", "at": "@一遍"},
            {"who": "lumine", "do": "point", "xy": [-5.2, 0.9], "at": "@再说"}],
     "life": [0, 0],
     "shots": [sh(0, "lumine", "close", "chest", 0, punch="@再说")]},
    {"text": "这就是串子的职业素养。", "set": "school_front",
     "place": {"lumine": [0, 0.6, 0], "niuzi": [-4.8, 0.6, 0]},
     "do": [face("niuzi", "grin", 0), {"who": "niuzi", "do": "walk", "to": [-8.6, 0.6], "at": "@职业"},
            face("lumine", "furious", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "medium", "chest", 0, follow=True, move="push", amount=0.3)]},
]

# ------------------------------------------------------------------ 14 第 3 段《感觉不如星穹铁道》
clips["14_cz_hsr"] = [
    {"text": "紧接着，漂泊者入坑了新游戏。", "set": "school_hall",
     "place": {"rover": [10.6, 0.6, 90]},
     "do": [{"who": "rover", "do": "run", "to": [0, 0.6], "at": 0}, face("rover", "joy", 0),
            {"who": "rover", "do": "look", "nod": 6, "at": "@新游戏"}, {"who": "rover", "do": "hop", "at": "@入坑"}],
     "life": [0, 0],
     "shots": [sh(0, "rover", "medium", "chest", 0, follow=True, move="push", amount=0.4)]},
    {"text": "「鸣潮真好玩！」", "hl": ["鸣潮真好玩"], "set": "school_hall",
     "place": {"rover": [0, 0.6, 0]},
     "do": [face("rover", "happy", 0), {"who": "rover", "do": "hop", "at": "@真好玩"}],
     "life": [0, 0],
     "shots": [sh(0, "rover", "close", "chest", 0, punch="@真好玩")]},
    {"text": "「感觉不如崩坏：星穹铁道。」", "hl": ["感觉不如崩坏：星穹铁道"], "set": "school_hall",
     "place": {"rover": [0, 0.6, 0], "niuzi": [-8.6, 0.6, -90]},
     "do": [face("niuzi", "niuzi", 0), {"who": "niuzi", "do": "walk", "to": [-3.2, 0.6], "at": 0},
            face("rover", "joy", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0, follow=True, move="push", amount=0.35)]},
    {"text": "「星铁？就那回合制？！」", "set": "school_hall",
     "place": {"rover": [0, 0.6, 0], "niuzi": [-4.8, 0.6, 0]},
     "do": [face("rover", "angry", 0), {"who": "rover", "do": "shock", "at": "@星铁"},
            {"who": "rover", "do": "point", "xy": [-4.8, 0.9], "at": "@回合制"}],
     "life": [0, 0],
     "shots": [sh(0, "rover", "close", "chest", 0, punch="@回合制")]},
    {"text": "「那咋了，鸣潮抄袭神游闹麻了。」", "hl": ["鸣潮抄袭神游闹麻了"], "set": "school_hall",
     "place": {"rover": [0, 0.6, 0], "niuzi": [-4.8, 0.6, 0]},
     "do": [face("niuzi", "niuzi", 0), {"who": "niuzi", "do": "look", "nod": 6, "at": "@那咋了"},
            face("niuzi", "grin", "@闹麻"), {"who": "niuzi", "do": "hop", "at": "@闹麻"}],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0)]},
    {"text": "「你再说一遍！」", "set": "school_hall",
     "place": {"rover": [0, 0.6, 0], "niuzi": [-4.8, 0.6, 0]},
     "do": [face("rover", "furious", 0), {"who": "rover", "do": "hop", "at": "@一遍"},
            {"who": "rover", "do": "point", "xy": [-4.8, 0.9], "at": "@再说"}],
     "life": [0, 0],
     "shots": [sh(0, "rover", "close", "chest", 0, punch="@再说")]},
    {"text": "三家粉丝，全被他串了个遍。", "set": "school_hall",
     "place": {"doctor_ak": [-9.0, 0.6, 0], "rover": [-4.2, 0.6, 0], "niuzi": [0.6, 0.9, 0], "lumine": [5.8, 0.6, 0]},
     "do": [face("doctor_ak", "angry", 0), face("rover", "angry", 0), face("lumine", "angry", 0),
            face("niuzi", "grin", 0),
            {"who": "doctor_ak", "do": "point", "xy": [0.6, 0.9], "at": "@全被"},
            {"who": "lumine", "do": "point", "xy": [0.6, 0.9], "at": "@全被"},
            {"who": "rover", "do": "point", "xy": [0.6, 0.9], "at": "@全被"},
            {"who": "rover", "do": "hop", "at": "@串"}, {"who": "niuzi", "do": "hop", "at": "@串"}],
     "life": [0, 0],
     "shots": [sh(0, ["doctor_ak", "rover", "niuzi", "lumine"], "wide", "chest", 0, world_az=True)]},
    {"text": "这才过去不到一个小时。", "set": "school_hall",
     "place": {"doctor_ak": [-9.0, 0.6, 0], "rover": [-4.2, 0.6, 0], "niuzi": [0.6, 0.9, 0], "lumine": [5.8, 0.6, 0]},
     "do": [face("niuzi", "smug", 0), {"who": "niuzi", "do": "hop", "at": "@一个小时"},
            face("doctor_ak", "angry", 0), face("rover", "angry", 0), face("lumine", "angry", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0, move="push", amount=0.25)]},
]

# ------------------------------------------------------------------ 15 第 4 段《一小时不串》+ 片尾
TRIO = {"doctor_ak": [-5.2, 0.6, 0], "lumine": [0, 0.6, 0], "rover": [5.2, 0.6, 0]}
clips["15_cz_hour"] = [
    {"text": "博士、旅行者、漂泊者，决定联手报仇。", "set": "driveway",
     "place": {"lumine": [0, 0.6, 0], "doctor_ak": [10.6, 0.6, 90], "rover": [-10.6, 0.6, -90]},
     "do": [{"who": "doctor_ak", "do": "run", "to": [5.2, 0.6], "at": 0},
            {"who": "rover", "do": "run", "to": [-5.2, 0.6], "at": 0},
            face("doctor_ak", "angry", 0), face("lumine", "angry", 0), face("rover", "angry", 0),
            {"who": "doctor_ak", "do": "hop", "at": "@联手"}, {"who": "lumine", "do": "hop", "at": "@报仇"}],
     "life": [0, 0],
     "shots": [sh(0, "doctor_ak", "medium", "chest", 0, follow=True, move="push", amount=0.45)]},
    {"text": "「今天，让你一个小时串不出来！」", "set": "driveway",
     "place": dict(TRIO, niuzi=[-10.2, 0.6, 0]),
     "do": [face("doctor_ak", "furious", 0), {"who": "doctor_ak", "do": "point", "xy": [-10.2, 0.9], "at": "@一个小时"},
            {"who": "doctor_ak", "do": "hop", "at": "@串不出来"}],
     "life": [0, 0],
     "shots": [sh(0, "doctor_ak", "close", "chest", 0, punch="@串不出来")]},
    {"text": "只要一个小时不开串，牛子就会变成区。", "set": "driveway",
     "place": {"niuzi": [0, 0.6, 0]},
     "do": [face("niuzi", "worried", 0), {"who": "niuzi", "do": "look", "turn": -25, "at": "@一个小时"},
            face("niuzi", "shock", "@变成")],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0, move="push", amount=0.2)]},
    {"text": "牛子拔腿就跑，一个字都不敢说。", "set": "driveway",
     "place": {"niuzi": [8.6, 0.9, 90], "doctor_ak": [12.2, 0.2, 90], "lumine": [15.6, -0.2, 90], "rover": [18.8, -0.4, 90]},
     "do": [face("niuzi", "worried", 0), face("doctor_ak", "angry", 0), face("lumine", "angry", 0),
            face("rover", "angry", 0),
            {"who": "niuzi", "do": "run", "to": [1.6, 0.9], "at": 0},
            {"who": "doctor_ak", "do": "run", "to": [5.2, 0.2], "at": 0},
            {"who": "lumine", "do": "run", "to": [8.6, -0.2], "at": 0},
            {"who": "rover", "do": "run", "to": [11.8, -0.4], "at": 0}],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "medium", "chest", 0, follow=True, move="push", amount=0.35)]},
    {"text": "时间一分一秒过去，只剩最后十秒。", "set": "driveway",
     "place": {"doctor_ak": [-8.0, 0.6, 0], "lumine": [-2.7, 0.6, 0], "niuzi": [2.7, 0.9, 0], "rover": [8.0, 0.6, 0]},
     "do": [face("niuzi", "worried", 0), {"who": "niuzi", "do": "look", "turn": -25, "at": "@一分"},
            {"who": "niuzi", "do": "look", "turn": 25, "at": "@一秒"},
            face("doctor_ak", "angry", 0), face("lumine", "angry", 0), face("rover", "angry", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "wide", "high", 0, move="push", amount=0.35)]},
    {"text": "「说啊！你倒是再说一句啊！」", "set": "driveway",
     "place": {"doctor_ak": [-8.0, 0.6, 0], "lumine": [-2.7, 0.6, 0], "niuzi": [2.7, 0.9, 0], "rover": [8.0, 0.6, 0]},
     "do": [face("lumine", "furious", 0), {"who": "lumine", "do": "hop", "at": "@说"},
            {"who": "lumine", "do": "point", "xy": [2.7, 0.9], "at": "@再说"}, face("niuzi", "worried", 0)],
     "life": [0, 0],
     "shots": [sh(0, "lumine", "close", "chest", 0, punch="@再说")]},
    {"text": "牛子憋得满脸通红，终于开口了。", "set": "driveway",
     "place": {"doctor_ak": [-8.0, 0.6, 0], "lumine": [-2.7, 0.6, 0], "niuzi": [2.7, 0.9, 0], "rover": [8.0, 0.6, 0]},
     "do": [face("niuzi", "blushing", 0), {"who": "niuzi", "do": "look", "nod": 10, "at": "@开口"},
            face("doctor_ak", "angry", 0), face("lumine", "angry", 0), face("rover", "angry", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0, move="push", amount=0.25)]},
    {"text": "「你们说得对，但是……」", "set": "driveway",
     "place": {"doctor_ak": [-8.0, 0.6, 0], "lumine": [-2.7, 0.6, 0], "niuzi": [2.7, 0.9, 0], "rover": [8.0, 0.6, 0]},
     "do": [face("niuzi", "blushing", 0), {"who": "niuzi", "do": "look", "nod": 8, "at": "@说得对"},
            face("doctor_ak", "angry", 0), face("lumine", "angry", 0), face("rover", "angry", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0)]},
    {"text": "「但是什么？！」", "set": "driveway",
     "place": {"doctor_ak": [-8.0, 0.6, 0], "lumine": [-2.7, 0.6, 0], "niuzi": [2.7, 0.9, 0], "rover": [8.0, 0.6, 0]},
     "do": [face("doctor_ak", "shock", 0), face("lumine", "shock", 0), face("rover", "shock", 0),
            {"who": "doctor_ak", "do": "hop", "at": "@什么"}, {"who": "lumine", "do": "hop", "at": "@什么"},
            {"who": "rover", "do": "hop", "at": "@什么"}, face("niuzi", "blushing", 0)],
     "life": [0, 0],
     "shots": [sh(0, ["doctor_ak", "lumine", "rover"], "group", "chest", 0, world_az=True, punch="@什么")]},
    {"text": "「你们流水比得过王者荣耀吗，闹麻了。」", "hl": ["闹麻了"], "set": "driveway",
     "place": {"doctor_ak": [-8.0, 0.6, 0], "lumine": [-2.7, 0.6, 0], "niuzi": [2.7, 0.9, 0], "rover": [8.0, 0.6, 0]},
     "do": [face("niuzi", "grin", 0), {"who": "niuzi", "do": "look", "nod": -4, "at": "@流水"},
            {"who": "niuzi", "do": "hop", "at": "@闹麻"},
            face("doctor_ak", "angry", 0), face("lumine", "angry", 0), face("rover", "angry", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "close", "chest", 0, move="push", amount=0.3)]},
    {"text": "咔嚓！时间到，但牛子串出来了。", "breeze_speed": 1.15, "breeze_instr": "用偏快、干脆的语速讲短视频旁白，开头“咔嚓”两个字要读得又快又脆，不要拖长音。", "set": "driveway",
     "place": {"doctor_ak": [-8.0, 0.6, 0], "lumine": [-2.7, 0.6, 0], "niuzi": [2.7, 0.9, 0], "rover": [8.0, 0.6, 0]},
     "do": [face("doctor_ak", "furious", 0), face("lumine", "furious", 0), face("rover", "furious", 0),
            face("niuzi", "grin", 0),
            {"who": "doctor_ak", "do": "hop", "at": "@时间到"}, {"who": "lumine", "do": "hop", "at": "@时间到"},
            {"who": "rover", "do": "hop", "at": "@时间到"}, {"who": "niuzi", "do": "hop", "at": "@串出来"}],
     "life": [0, 0],
     "shots": [sh(0, ["doctor_ak", "lumine", "rover", "niuzi"], "wide", "chest", 0, world_az=True, punch="@时间到")]},
    {"text": "串子的工资，就是这么好挣的。", "set": "school_front",
     "place": {"niuzi": [0, 0.6, 0]},
     "do": [face("niuzi", "happy", 0), {"who": "niuzi", "do": "wave", "at": "@工资"},
            {"who": "niuzi", "do": "hop", "at": "@好挣"}],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "medium", "chest", 0, move="pull", amount=0.2)]},
    {"text": "瓜巴。", "no_caption": True, "breeze_instr": "用活泼、可爱、轻快的语气，快速、干脆地喊出两个字，音调上扬，不要拖长音。", "breeze_speed": 1.42, "set": "school_front",
     "place": {"niuzi": [0, 0.6, 0]},
     "do": [face("niuzi", "niuzi", 0)],
     "life": [0, 0],
     "shots": [sh(0, "niuzi", "medium", "chest", 0)]},
]


def add_phones():
    """博士 / 旅行者 / 漂泊者 手里一直拿着手机（propinfo HAND: phone）"""
    for clip, who in (("12_cz_genshin", "doctor_ak"), ("13_cz_wuwa", "lumine"), ("14_cz_hsr", "rover")):
        for b in clips[clip]:
            if who in b.get("place", {}):
                b["do"].insert(0, {"who": who, "do": "hold", "item": "phone", "at": 0})
    for i in (0, 1, 2):
        clips["11_cz_chuanzi"][i]["do"].insert(0, {"who": "doctor_ak", "do": "hold", "item": "phone", "at": 0})


add_phones()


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
    norms = [Z.norm(t) for t in tokens]
    hits = [i for i, t in enumerate(norms) if needle in t]
    if not hits:                                   # anchor spans several tokens: match across them
        for i in range(len(norms)):
            acc = ""
            for j in range(i, len(norms)):
                acc += norms[j]
                if needle in acc:
                    hits.append(i)
                    break
            if needle in acc:
                break
    if len(hits) < occ:
        raise ValueError("anchor %r not found in %r (tokens: %s)" % (at, beat["text"], " ".join(tokens)))
    return "w%d" % hits[occ - 1]


def resolve_beat(b):
    toks = tokenize(b["text"])
    for d in b.get("do", []):
        if "at" in d:
            d["at"] = resolve(b, toks, d["at"])
    for s in b.get("shots", []):
        for k in ("at", "punch", "kick"):
            if isinstance(s.get(k), str) and s[k].startswith("@"):
                s[k] = resolve(b, toks, s[k])
    return toks


if __name__ == "__main__":
    for name, beats in clips.items():
        d = os.path.join(CLIPS, name)
        os.makedirs(os.path.join(d, "audio"), exist_ok=True)
        for b in beats:
            resolve_beat(b)
            b["voice"] = "edge" if b["text"].startswith("「") else "breeze"
        script = "".join(b["text"] for b in beats)
        open(os.path.join(d, "script.txt"), "w", encoding="utf8").write(script)
        cast = {k: v for k, v in CAST.items()
                if any(k in b.get("place", {}) or any(x.get("who") == k for x in b.get("do", [])) for b in beats)}
        clean = [{k: v for k, v in b.items() if not k.startswith("_")} for b in beats]
        json.dump({"cast": cast, "beats": clean, "sentence_captions": True, "max_shot": 6.0},
                  open(os.path.join(d, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
        open(os.path.join(d, "story.py"), "w").write(STUB)
        print(name, len(beats), "beats", "edge:", sum(1 for b in beats if b["voice"] == "edge"),
              "breeze:", sum(1 for b in beats if b["voice"] == "breeze"))

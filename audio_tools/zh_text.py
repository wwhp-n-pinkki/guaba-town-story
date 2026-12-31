"""Chinese text helpers (分词 + 规范化) shared by the voice-over pipeline, staging and captions.

The engine was written for English, where a caption "word" is simply text.split(). Chinese has no spaces,
so a caption / timing token is a 词组 from jieba (the same tokenizer everywhere: vo_prep.py writes the tokens
to timings.json, plan_story.py reads beats with the same tokenizer so "at": "wN" points at the same 词组).
"""
import functools
import re

CJK = r"\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
_CJK_RE = re.compile("[%s]" % CJK)
_WORD_RE = re.compile(r"[%s]|[A-Za-z]+|[0-9]+(?:[.][0-9]+)?" % CJK)
JIEBA_CACHE = None


def has_cjk(text):
    return bool(_CJK_RE.search(text or ""))


def is_spoken_char(ch):
    """A character that is actually pronounced (Han, letter or digit) - not punctuation or space."""
    return bool(ch) and (ch.isalnum() or bool(_CJK_RE.match(ch)))


def _jieba():
    global JIEBA_CACHE
    if JIEBA_CACHE is None:
        import jieba
        jieba.setLogLevel(60)          # no "Building prefix dict" chatter in the engine's output
        JIEBA_CACHE = jieba
    return JIEBA_CACHE


def spans(text):
    """[(token, start, end)] with character offsets into `text`. English: whitespace words (as before).
    Chinese: jieba 分词, punctuation and spaces dropped."""
    text = text or ""
    out = []
    if not has_cjk(text):
        pos = 0
        for w in text.split():
            s = text.index(w, pos)
            out.append((w, s, s + len(w)))
            pos = s + len(w)
        return out
    i = 0
    for t in _jieba().lcut(text):
        s = i
        i += len(t)
        tt = t.strip()
        if tt and is_spoken_char(tt[0]):
            lead = len(t) - len(t.lstrip())
            out.append((tt, s + lead, s + lead + len(tt)))
    return out


def tokenize(text):
    """The caption / timing tokens of a script line or a plan beat."""
    return [t for t, _, _ in spans((text or "").strip())]


def norm(tok):
    """Comparison key: Latin lowered to a-z0-9', Chinese characters kept."""
    return re.sub(r"[^a-z0-9'%s]" % CJK, "", (tok or "").lower())


def weight(tok):
    """Rough spoken length of a token (only used when no aligned times exist): Han char = 1 syllable."""
    w = 0.0
    for part in _WORD_RE.findall(tok or ""):
        if _CJK_RE.match(part):
            w += 1.0
        elif part.isdigit():
            w += 0.6 * len(part) + 0.6
        else:
            w += max(1, len(re.findall(r"[aeiouy]+", part.lower()))) + 0.12 * len(part)
    return max(0.3, w) + 0.25


def strip_punct(tok):
    """Remove the punctuation a caption must not show, Latin and Chinese alike."""
    return (tok or "").strip(" \t\"'.,!?;:¿¡，。！？、；：…—–“”‘’（）()《》〈〉【】「」『』·")

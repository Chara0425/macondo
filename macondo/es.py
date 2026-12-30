"""The town writes Spanish. Everything with letters on it is still named in Chinese in the zones: here it gets its Spanish, and the thing keeps the Chinese, which the mod shows to whoever looks at it.
es.json: Chinese lines, joined by a line break -> Spanish lines."""
import json
import os

with open(os.path.join(os.path.dirname(__file__), 'es.json'), encoding='utf-8') as f: WORDS = json.load(f)
MISSING = set()                                          # Chinese that has no Spanish yet
ROOM = {                                                 # texts whose board has more room than the Chinese took: how much wider the Spanish may be
    '上帝\n存在': 2.0, '请勿与死者交谈': 2.2, '话剧 · 电影 · 座位请勿携出': 1.9, '除了雪都有': 1.9, '香 蕉 公 司': 1.6, '上校大街': 1.6, '床': 2.6, '钟': 2.6, '墙': 2.6, '门': 3.0, '香槟': 1.6, '电 报': 2.6}
PICTURES = {}                                            # name of a model, texture or painting with letters in it -> what they say, in Chinese
_han = lambda s: any('\u3400' <= c <= '\u9fff' for c in s)


def lines(zh):
    """Spanish lines for Chinese ones (a list or a text with line breaks); what is not Chinese stays as it is."""
    k = zh if isinstance(zh, str) else '\n'.join(zh).rstrip('\n')
    if _han(k) and k not in WORDS: MISSING.add(k)
    return WORDS.get(k) or k.split('\n')


def picture(name, zh):
    """A picture whose letters are Spanish already: what they mean."""
    PICTURES[name] = zh; return name


def meaning(*zh):
    """What is shown to the one who looks: the Chinese in one or two lines."""
    return '\n'.join(' '.join(p for p in (z if isinstance(z, str) else '\n'.join(z)).split('\n') if p.strip()) for z in zh if _han(z if isinstance(z, str) else ''.join(z)))

"""The town in English and Spanish. en.json, es_words.json: every text of the town, from Chinese, looked up by the mod where the text is shown (Tongue.java); en_items.json, es_items.json: names and notes of the things by their language key; splashes_en.txt, splashes_es.txt: the yellow lines of the title screen."""
import json
import os
import shutil

from . import quotes

HERE = os.path.dirname(os.path.abspath(__file__))
CHINESE, SPANISH = ('zh_cn', 'zh_tw', 'zh_hk', 'lzh'), ('es_es', 'es_mx', 'es_ar', 'es_cl', 'es_ec', 'es_uy', 'es_ve', 'esan')          # all others fall back on en_us by themselves


def _load(n):
    with open(os.path.join(HERE, n), encoding='utf-8') as f: return json.load(f)


def _dump(d, *path):
    with open(os.path.join(*path), 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, separators=(',', ':'))


def write(res):
    """Into the mod's generated resources, after catalog.write."""
    t, l = (os.path.join(res, 'assets', 'macondo', n) for n in ('texts', 'lang')); os.makedirs(t, exist_ok=True); en, es = _load('en.json'), _load('es_words.json'); assert set(en) == set(es), set(en) ^ set(es); q = quotes.words(); en |= q[0]; es |= q[1]
    _dump(en, t, 'english.json'); _dump(es, t, 'spanish.json'); [shutil.copy(os.path.join(HERE, f'splashes_{c}.txt'), t) for c in ('en', 'es')]
    with open(os.path.join(l, 'zh_cn.json'), encoding='utf-8') as f: zh = json.load(f)
    en, es = _load('en_items.json'), _load('es_items.json'); assert set(en) == set(es) == set(zh), (set(en) ^ set(zh)) | (set(es) ^ set(zh))
    _dump(en, l, 'en_us.json'); [_dump(zh, l, c + '.json') for c in CHINESE]; [_dump(es, l, c + '.json') for c in SPANISH]

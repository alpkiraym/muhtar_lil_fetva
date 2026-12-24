#!/usr/bin/env python3
"""Muhtâr li'l-Fetvâ: kaynak/sablon.html + kitap listesi → index.html (ve aynısı onizleme.html).
Kitap metinleri veri/<kitap>.json dosyalarındadır (kaynak bunlardır, elle orada düzeltilir); sıra kaynak/sira.txt.
Bir kitapta değişiklik yapınca bu betik çalıştırılır: sayılar ve sürüm damgası (h) yenilenir."""
import json, hashlib
from pathlib import Path
KOK = Path(__file__).resolve().parent.parent
liste = []
for k in (KOK / 'kaynak/sira.txt').read_text(encoding='utf-8').split():
    ham = (KOK / f'veri/{k}.json').read_bytes()
    b = json.loads(ham)
    ib = 0
    for s in b['sections']:
        for g in s['groups']:
            ib += sum(len(x['i']) for x in g.get('blocks') or []) + (0 if g.get('blocks') else len(g.get('items') or []))
        for q in s['quiz']:
            assert 0 <= q['a'] < len(q['o']), (k, s['id'], q['q'])
    liste.append({'id': b['id'], 'tr': b['tr'], 'ar': b['ar'], 'cat': b['cat'], 'ib': ib, 'h': hashlib.sha1(ham).hexdigest()[:8],
                  'sections': [{'id': s['id'], 'tr': s['tr'], 'ar': s['ar'], 'quiz': {'length': len(s['quiz'])}} for s in b['sections']]})
s = (KOK / 'kaynak/sablon.html').read_text(encoding='utf-8')
assert s.count('/*KITAPLAR*/') == 1
s = s.replace('/*KITAPLAR*/', json.dumps(liste, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
for ad in ('index.html', 'onizleme.html'):
    (KOK / ad).write_text(s, encoding='utf-8')
print(f"{len(liste)} kitap, {sum(b['ib'] for b in liste)} ibare, {sum(x['quiz']['length'] for b in liste for x in b['sections'])} soru → index.html {len(s.encode()) // 1024} KB")

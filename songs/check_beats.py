import sys
from fractions import Fraction as F
lines = open(sys.argv[1], encoding='utf-8').read().splitlines()
macros = {}
for l in lines:
    if l.startswith('# A ='):
        for part in l[2:].split(' | '):
            k, v = part.split(' = '); macros[k.strip()] = v.strip()
DEG = {'1': 0, '2': 2, '3': 4, '4': 5, '5': 7, '6': 9, '7': 11}
def pitch(t):
    p = t.split(':')[0].lstrip('~')
    return None if p == '0' else DEG[p[0]] + 12*p.count("'") - 12*p.count(',')
bad = tie_bad = 0
prev = [None, None]
for l in lines:
    if not l.strip() or l.startswith('#'): continue
    m, rh, lh = [x.strip() for x in l.split('|')]
    lh = macros.get(lh, lh)
    tot = [sum(F(t.split(':')[1]) for t in h.split()) for h in (rh, lh)]
    ok = tot[0] == tot[1] and (tot[0] == 4 or m == '1')
    if not ok: bad += 1
    print(f"m{m:>3}  右手 {str(tot[0]):>4} 拍  左手 {str(tot[1]):>4} 拍  {'OK' if ok else '<<< 不对'}")
    # 延音 ~ 必须跟前一个音同音高（灰色数字读错时会在这里露出来）
    for i, h in enumerate((rh, lh)):
        for t in h.split():
            if t.startswith('~') and pitch(t) != prev[i]:
                tie_bad += 1; print(f"m{m:>3}  {'右手' if i == 0 else '左手'} 延音 {t} 跟前一个音不同 <<<")
            prev[i] = pitch(t)
print('拍数不对的小节数:', bad)
print('延音对不上前一个音的个数:', tie_bad)

# 跟弹模式把数据原文嵌在 index.html 的 <script type="text/plain" id="song-<歌名文件夹>"> 里，两份必须一样
import os, re
song = os.path.basename(os.path.dirname(os.path.abspath(sys.argv[1])))
page = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')
m = re.search(r'<script type="text/plain" id="song-' + re.escape(song) + r'"[^>]*>\n(.*?)</script>',
              open(page, encoding='utf-8').read(), re.S)
if not m:
    print('index.html 里还没嵌这首歌（id="song-' + song + '"）')
else:
    same = m.group(1) == open(sys.argv[1], encoding='utf-8').read()
    print('index.html 里嵌的数据跟 txt', '一致' if same else '不一致 <<< 改了 txt 要同步到 index.html')

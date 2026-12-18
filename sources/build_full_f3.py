"""按 F3 档批量生成 GB2312 全库：演示夏行楷骨架 + 雾锁山门笔形。
逐字生成 F3 风格化字形 -> vtracer 描摹 -> 缓存 path -> 合成 TTF。
支持断点续传：进度缓存到 pickle，每 100 字 flush。
"""
import sys, os, time, pickle, argparse
sys.path.insert(0, r'E:/龔禧發财Work buddy/2026-12-18-11-21-30/work')
import fusion7, vtracer, cv2
import numpy as np
from PIL import Image
import xml.etree.ElementTree as ET

BASE = r'C:/Users/龚建辉/.workbuddy/skills/chinese-font-generator/font-library/Slidexiaxing-Regular.ttf'
WORK = r'E:/龔禧發财Work buddy/2026-12-18-11-21-30/work'
CACHE = WORK + '/full_f3_cache.pkl'
OUTDIR = r'E:/龔禧發财Work buddy/2026-12-18-11-21-30/deliverables/full_f3'
os.makedirs(OUTDIR, exist_ok=True)

CAN = 1000          # canvas
GH = 880            # normalized glyph height
BOTTOM = 920        # bottom margin in image coords (-> font y=80)
CFG = vtracer.Config(binary_threshold=128, mode='spline', filter_speckle=6,
                     corner_threshold=60, length_threshold=4.0, splice_threshold=45,
                     path_precision=2)

def norm_canvas(o):
    """o: 255=ink. crop bbox, scale to height GH, bottom-align, center-x."""
    ys, xs = np.where(o > 0)
    if len(xs) == 0:
        return None
    x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
    crop = o[y0:y1, x0:x1]
    h, w = crop.shape
    sc = min(GH / h, (CAN - 40) / w)   # 宽高都放得下
    nh = max(1, int(round(h * sc)))
    nw = max(1, int(round(w * sc)))
    rs = cv2.resize(crop, (nw, nh), interpolation=cv2.INTER_AREA)
    can = np.zeros((CAN, CAN), np.uint8)
    left = (CAN - nw) // 2
    top = BOTTOM - nh
    can[top:top+nh, left:left+nw] = rs
    return can

def svg_paths(can):
    rgba = np.zeros((CAN, CAN, 4), np.uint8)
    v = np.where(can > 0, 0, 255).astype(np.uint8)
    rgba[..., :3] = v[..., None]  # ink black, bg white
    rgba[..., 3] = 255
    svg = vtracer.convert_pixels(rgba.tobytes(), CAN, CAN, config=CFG)
    root = ET.fromstring(svg)
    ns = '{http://www.w3.org/2000/svg}'
    ds = []
    for p in root.iter(ns+'path'):
        d = p.get('d')
        if not d:
            continue
        # 删掉 vtracer 描出的整幅背景矩形（M0,0 覆盖 1000 画布且路径很短）
        if d.startswith('M0,0') and len(d) < 200 and ('1000,0' in d or '0,1000' in d):
            continue
        ds.append(d)
    return ds

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0, help='only first N chars (test)')
    ap.add_argument('--chars', type=str, default='', help='explicit char set')
    ap.add_argument('--fresh', action='store_true')
    args = ap.parse_args()

    from fontTools.ttLib import TTFont
    base = TTFont(BASE)
    cmap = base['cmap'].getBestCmap()
    if args.chars:
        chars = [c for c in args.chars if ord(c) in cmap]
    else:
        chars = [c for c in range(0x4E00, 0x9FA0) if c in cmap]
    chars = [chr(c) if isinstance(c, int) else c for c in chars]
    if args.limit:
        chars = chars[:args.limit]

    cache = {}
    if os.path.exists(CACHE) and not args.fresh:
        with open(CACHE, 'rb') as f:
            cache = pickle.load(f)
        print('loaded cache', len(cache))

    ratio, rough = fusion7.ref_stats()
    t0 = time.time()
    done = 0
    for i, zh in enumerate(chars):
        cp = ord(zh)
        if cp in cache:
            continue
        g = fusion7.render(BASE, zh)
        o = fusion7.fuse(g, cp, ref_ratio=ratio, ref_rough=rough,
                         ksz=11, dry=1.25, ragged=1.3)
        can = norm_canvas(o)
        ds = svg_paths(can) if can is not None else []
        cache[cp] = ds
        done += 1
        if (i+1) % 100 == 0:
            with open(CACHE, 'wb') as f:
                pickle.dump(cache, f, protocol=4)
            el = time.time()-t0
            print(f'{i+1}/{len(chars)} done, cache={len(cache)}, {el:.0f}s, eta={el/(i+1)*(len(chars)-i-1)/60:.1f}min', flush=True)
    with open(CACHE, 'wb') as f:
        pickle.dump(cache, f, protocol=4)
    print(f'FINISH gen: {len(cache)} glyphs, {time.time()-t0:.0f}s')

    # build TTF
    build_ttf(cache, OUTDIR + '/枯笔飞白苍劲江湖风_F3.ttf')
    print('saved TTF', OUTDIR)

def build_ttf(cache, path):
    from fontTools.ttLib import TTFont, newTable
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.svgLib.path import parse_path
    from fontTools.fontBuilder import FontBuilder
    from cu2qu.pens import Cu2QuPen

    order = ['.notdef']
    glyphs = {'.notdef': TTGlyphPen(None).glyph()}
    metrics = {'.notdef': (1000, 0)}
    cmap = {}
    # transform image -> font coords: y_font = 1000 - y_img
    TR = (1.0, 0, 0, -1.0, 0, 1000)
    for cp in sorted(cache.keys()):
        name = f'uni{cp:04X}'
        pen = TTGlyphPen(None)
        cq = Cu2QuPen(pen, max_err=1.0)
        tp = TransformPen(cq, TR)
        for d in cache[cp]:
            try:
                parse_path(d, tp)
            except Exception as e:
                print('path parse fail', hex(cp), e)
        glyphs[name] = pen.glyph()
        metrics[name] = (1000, 0)
        cmap[cp] = name
        order.append(name)

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=960, descent=-200)
    fb.setupNameTable({
        'familyName': '枯笔飞白苍劲江湖风',
        'styleName': 'Regular',
        'fullName': '枯笔飞白苍劲江湖风 Regular',
        'psName': 'KubiFeibaiJianghu-F3',
        'version': 'Version 1.0',
        'copyright': 'Derived from Slidexiaxing (OFL-1.1). Modified; not affiliated with original authors.',
    })
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-200, usWinAscent=960,
                usWinDescent=200, fsSelection=0x40, usWeightClass=400)
    fb.setupPost()
    fb.save(path)

if __name__ == '__main__':
    main()

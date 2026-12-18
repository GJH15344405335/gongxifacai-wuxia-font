"""修复缓存中的镂空问题：vtracer 输出的白色路径需反转方向作为 counter。
重新对每个字做 render+fuse+trace（约 45 分钟），带断点续传。
"""
import sys, os, time, pickle, xml.etree.ElementTree as ET
sys.path.insert(0, r'E:/龔禧發财Work buddy/2026-12-18-11-21-30/work')
import numpy as np, vtracer, fusion7, build_full_f3 as bf
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.svgPathPen import SVGPathPen

OUT = r'E:/龔禧發财Work buddy/2026-12-18-11-21-30/work/full_f3_cache_fixed.pkl'
RAW = r'E:/龔禧發财Work buddy/2026-12-18-11-21-30/work/full_f3_cache_raw.pkl'

def reversed_path(d):
    rec = RecordingPen()
    parse_path(d, ReverseContourPen(rec))
    sp = SVGPathPen(None)
    rec.replay(sp)
    return sp.getCommands()

def svg_paths_with_holes(can):
    rgba = np.zeros((1000, 1000, 4), np.uint8)
    v = np.where(can > 0, 0, 255).astype(np.uint8)
    rgba[..., :3] = v[..., None]
    rgba[..., 3] = 255
    svg = vtracer.convert_pixels(rgba.tobytes(), 1000, 1000, config=bf.CFG)
    root = ET.fromstring(svg)
    ns = '{http://www.w3.org/2000/svg}'
    ds = []
    for p in root.iter(ns + 'path'):
        d = p.get('d')
        fill = (p.get('fill') or '').lower()
        if not d:
            continue
        if d.startswith('M0,0') and len(d) < 200 and ('1000,0' in d or '0,1000' in d):
            continue
        if fill in ('#ffffff', 'white'):
            if d.startswith('M0,0') and len(d) < 200:
                continue
            ds.append(reversed_path(d))
        else:
            ds.append(d)
    return ds

def main():
    raw = pickle.load(open(RAW, 'rb'))
    out = {}
    if os.path.exists(OUT):
        out = pickle.load(open(OUT, 'rb'))
        print('resume', len(out), flush=True)
    ratio, rough = fusion7.ref_stats()
    t0 = time.time()
    for i, cp in enumerate(sorted(raw.keys())):
        if cp in out:
            continue
        ch = chr(cp)
        g = fusion7.render(bf.BASE, ch)
        o = fusion7.fuse(g, cp, ref_ratio=ratio, ref_rough=rough,
                         ksz=11, dry=1.25, ragged=1.3)
        can = bf.norm_canvas(o)
        out[cp] = svg_paths_with_holes(can) if can is not None else []
        if (i + 1) % 100 == 0:
            with open(OUT, 'wb') as f:
                pickle.dump(out, f, protocol=4)
            el = time.time() - t0
            print(f'{i+1}/{len(raw)} done, {el:.0f}s, eta={el/(i+1)*(len(raw)-i-1)/60:.1f}min', flush=True)
    with open(OUT, 'wb') as f:
        pickle.dump(out, f, protocol=4)
    print('FINISH', len(out), time.time()-t0, flush=True)
    bf.build_ttf(out, r'E:/龔禧發财Work buddy/2026-12-18-11-21-30/deliverables/full_f3/枯笔飞白苍劲江湖风_F3.ttf')
    print('TTF rebuilt', flush=True)

if __name__ == '__main__':
    main()

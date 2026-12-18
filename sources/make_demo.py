"""生成对外演示样张：品牌识别 / 风格展示 / 可读性验证三类。"""
import os
from PIL import Image, ImageDraw, ImageFont

TTF = r'E:/龔禧發财Work buddy/2026-12-18-11-21-30/deliverables/full_f3/枯笔飞白苍劲江湖风_F3.ttf'
OUT = r'E:/龔禧發财Work buddy/2026-12-18-11-21-30/deliverables/full_f3'
if not os.path.exists(TTF):
    print('TTF not ready yet')
    raise SystemExit(1)

LAB = 'C:/Windows/Fonts/msyh.ttc'
label = ImageFont.truetype(LAB, 22)
label_s = ImageFont.truetype(LAB, 16)

def render_line(text, size, maxw):
    f = ImageFont.truetype(TTF, size)
    bb = f.getbbox(text)
    return f, bb

# ---- 主展示图：竖排三段 ----
W, H = 1400, 1000
im = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(im)

# 标题
d.text((40, 25), '枯笔飞白苍劲江湖风 · 书法字体', font=label, fill=(60,60,60))
d.line([(40, 58), (W-40, 58)], fill=(210,210,210), width=1)

# 1 品牌识别
f1 = ImageFont.truetype(TTF, 110)
d.text((40, 75), '① 品牌识别', font=label_s, fill=(120,120,120))
d.text((40, 105), '枯笔飞白苍劲江湖风', font=f1, fill=(0,0,0))
d.text((40, 235), 'GB2312 全字集 · 程序合成枯笔飞白风格', font=label_s, fill=(140,140,140))
d.line([(40, 350), (W-40, 350)], fill=(225,225,225), width=1)

# 2 风格展示（江湖诗句）
d.text((40, 368), '② 风格展示 · 江湖诗句', font=label_s, fill=(120,120,120))
f2 = ImageFont.truetype(TTF, 82)
for i, line in enumerate(['江湖夜雨十年灯', '一剑霜寒十四州', '十年磨一剑']):
    d.text((40, 400 + i*105), line, font=f2, fill=(0,0,0))
d.line([(40, 720), (W-40, 720)], fill=(225,225,225), width=1)

# 3 可读性验证
d.text((40, 738), '③ 可读性验证 · 常用字', font=label_s, fill=(120,120,120))
f3 = ImageFont.truetype(TTF, 68)
d.text((40, 768), '永和九年 岁在癸丑', font=f3, fill=(0,0,0))
d.text((40, 850), '山河风云 江湖夜雨', font=f3, fill=(0,0,0))

d.text((40, H-40), '基座：演示夏行楷（SIL OFL 1.1）· 衍生字体已改名', font=label_s, fill=(150,150,150))
im.save(OUT + '/对外演示样张.png')
print('saved 对外演示样张.png')

# ---- 单字海报：字体名9字大字 ----
pw, ph = 1500, 260
po = Image.new('RGB', (pw, ph), 'white')
pd = ImageDraw.Draw(po)
fbig = ImageFont.truetype(TTF, 170)
pd.text((30, 20), '枯笔飞白苍劲江湖风', font=fbig, fill=(0,0,0))
pd.text((35, ph-40), '字体名 · 九字', font=label_s, fill=(140,140,140))
po.save(OUT + '/字体名大字.png')
print('saved 字体名大字.png')

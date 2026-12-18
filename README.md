# 龚禧发财武侠体 (GongXiFaCaiWuxia)

一款以「粗笔 + 成片飞白」为特征的中文书法风格字体，适合品牌标识、海报标题、武侠/江湖题材视觉设计。

> 安装后系统显示名：龚禧发财武侠体（通过 name 表 Unicode 字段呈现）
> 文件名：GongXiFaCaiWuxia-Regular.ttf（跨平台兼容，无中文文件名）
> 本字体为演示夏行楷（Slidexiaxing）的衍生版本，依据 SIL Open Font License 1.1 发布。

## 预览

![字体演示](docs/对外演示样张.png)

## 字符覆盖

- 全库版：6762 个字形（GB2312 一级+二级基本覆盖，关键用字无缺失）
- 常用字版：3757 字（GB2312 一级字库 + 展示用字），适合网页加载

详见 [docs/coverage_report.txt](docs/coverage_report.txt)。

## 文件说明

| 文件 | 用途 |
| --- | --- |
| `fonts/GongXiFaCaiWuxia-Regular.ttf` | 全库桌面版，约 95 MB，设计软件安装用 |
| `fonts/GongXiFaCaiWuxia-Regular-Subset.ttf` | 常用字桌面版，约 54 MB |
| `fonts/GongXiFaCaiWuxia-Regular-Subset.woff2` | 网页版 WOFF2，约 12 MB，覆盖常用字 |

## 授权

本字体遵循 **SIL Open Font License 1.1**，详见 [OFL.txt](OFL.txt) 与 [OFL_ZHS.txt](OFL_ZHS.txt)。

允许：个人/商业免费使用、修改、再分发、嵌入网页/App、随软件捆绑。
禁止：单独出售字体文件；衍生版本必须使用同一协议发布且不得使用原字体保留名称。

基座字体：演示夏行楷（Slidexiaxing-Regular.ttf），© The SlideFont Project Authors，OFL-1.1。
衍生改动说明见 [MODIFICATIONS.txt](MODIFICATIONS.txt) 与 [FONTLOG.txt](FONTLOG.txt)。

## 使用建议

- 标题/短句效果最佳，正文长段落可读性有限。
- 网页端优先用 WOFF2 子集版，全库 TTF 仅用于桌面设计。
- 安装后在 PS/AI 中搜索「龚禧发财武侠体」或 `GongXiFaCaiWuxia` 即可找到。

## 作者

衍生字体作者：龚禧发财
基座字体作者：SlideFont / Keynote研究所（详见 AUTHORS.txt）

## 构建

字体由程序化合成，非逐字 AI 生成。构建脚本见 `sources/`，流程：
1. 渲染基座字形 → 2. 按参考笔形统计加粗/飞白/边缘毛糙（F3 参数：ksz=11, dry=1.25, ragged=1.3）
   → 3. vtracer 描摹（白色镂空路径反转为准） → 4. fontTools 合成 TTF → 5. 按命名规范改写 name 表。


## 下载（GitHub Release）

- 全库 TTF（6762 字，95MB）：https://github.com/GJH15344405335/gongxifacai-wuxia-font/releases/download/v1.0.0/GongXiFaCaiWuxia-Regular.ttf
- 常用字子集 TTF（3757 字，52MB）：https://github.com/GJH15344405335/gongxifacai-wuxia-font/releases/download/v1.0.0/GongXiFaCaiWuxia-Regular-Subset.ttf
- 网页 WOFF2（12MB）：https://github.com/GJH15344405335/gongxifacai-wuxia-font/releases/download/v1.0.0/GongXiFaCaiWuxia-Regular-Subset.woff2


# -*- coding: utf-8 -*-
"""
手机界面图自动对齐工具
======================

把任意尺寸的手机截图，自动归一成同一套画布与机身位置，保证多图并排时
顶端、底端严格对齐，不需要人眼调像素。

用法：
    python tools/phone-align.py assets/restaurant/ai-*.png
    python tools/phone-align.py assets/restaurant          # 目录内所有 png
    python tools/phone-align.py --dry assets/restaurant     # 只看测量结果

做法：
    1. 用亮度阈值找出机身外框（深色描边）的包围盒；
    2. 把机身按比例缩放到固定尺寸 413×820，放到 476×883 画布的正中偏上 (30,30)；
    3. 画布其余部分填成图片原有的底色，投影一并按比例缩放，不裁不补。

约定（改这里就能换规格）：
    CANVAS  画布尺寸
    FRAME   机身目标尺寸
    ORIGIN  机身左上角在画布中的位置
"""
import sys
import os
import glob
from PIL import Image

CANVAS = (476, 883)
FRAME = (413, 820)
ORIGIN = (30, 30)


def frame_bbox(im, threshold=50):
    """返回机身外框包围盒 (x0, y0, x1, y1)。"""
    return im.convert("L").point(lambda v: 255 if v < threshold else 0).getbbox()


def align(path, dry=False):
    im = Image.open(path).convert("RGB")
    box = frame_bbox(im)
    if not box:
        print(f"  !! 未识别到机身，跳过：{path}")
        return "skip"
    x0, y0, x1, y1 = box
    fw, fh = x1 - x0, y1 - y0
    sx, sy = FRAME[0] / fw, FRAME[1] / fh

    ok = (im.size == CANVAS and abs(sx - 1) < 0.002 and abs(sy - 1) < 0.002
          and x0 == ORIGIN[0] and y0 == ORIGIN[1])
    tag = "已对齐" if ok else ("待处理" if not dry else "需处理")
    print(f"  {os.path.basename(path):<16} 画布 {im.size[0]}x{im.size[1]}  "
          f"机身 {fw}x{fh}@({x0},{y0})  缩放 {sx:.4f}x{sy:.4f}  {tag}")

    if ok:
        return "ok"
    if dry:
        return "todo"

    work = im.resize((max(1, round(im.width * sx)), max(1, round(im.height * sy))), Image.LANCZOS)
    canvas = Image.new("RGB", CANVAS, im.getpixel((1, 1)))
    canvas.paste(work, (ORIGIN[0] - round(x0 * sx), ORIGIN[1] - round(y0 * sy)))
    canvas.save(path, optimize=True)

    b = frame_bbox(canvas)
    assert b == (ORIGIN[0], ORIGIN[1], ORIGIN[0] + FRAME[0], ORIGIN[1] + FRAME[1]), f"对齐失败：{b}"
    return "fixed"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    dry = "--dry" in sys.argv
    files = []
    for a in args:
        if os.path.isdir(a):
            files += sorted(glob.glob(os.path.join(a, "*.png")))
        else:
            files += sorted(glob.glob(a))
    if not files:
        print(__doc__)
        return
    print(f"共 {len(files)} 张，目标：{CANVAS[0]}x{CANVAS[1]} 画布，"
          f"{FRAME[0]}x{FRAME[1]} 机身 @{ORIGIN}")
    res = [align(f, dry) for f in files]
    print(f"完成：{res.count('ok')} 张已对齐，{res.count('fixed')} 张已修正，"
          f"{res.count('todo')} 张待处理，{res.count('skip')} 张跳过。")


if __name__ == "__main__":
    main()

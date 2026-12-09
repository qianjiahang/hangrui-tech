# -*- coding: utf-8 -*-
"""
按同一台机身模板重排手机界面图
==============================

以一张「机身完整」的图作模板，把其它图的屏幕内容搬进模板的机身里，
这样所有图的边框、圆角、灵动岛、投影都来自同一份像素，不会出现
「某张缺顶边」「某张边框厚一点」这类不一致。

用法：
    python tools/phone-template.py ai-daily.png ai-margin.png ai-overview.png
    python tools/phone-template.py ai-daily.png assets/restaurant/*.png

第一张是模板，其余是待重排的图（模板自身会被跳过）。
图必须在同一画布规格下（先用 tools/phone-align.py 归一）。
"""
import sys
import os
import glob
from PIL import Image, ImageDraw

SCREEN_PAD = 1          # 蒙版内缩，避免啃到机身
MASK_RADIUS = 45        # 屏幕圆角半径
WHITE = 228             # 判定「屏幕白」的阈值


def frame_box(im):
    return im.convert("L").point(lambda v: 255 if v < 50 else 0).getbbox()


def screen_box(im):
    """屏幕可见区域：机身内出现白色的行/列范围。"""
    fx0, fy0, fx1, fy1 = frame_box(im)
    w, h = im.size
    px = im.load()
    rows = [y for y in range(fy0, fy1)
            if any(min(px[x, y]) > WHITE for x in range(fx0, fx1, 2))]
    cols = [x for x in range(fx0, fx1)
            if any(min(px[x, y]) > WHITE for y in range(fy0 + 40, fy1 - 40, 4))]
    return cols[0], rows[0], cols[-1] + 1, rows[-1] + 1


def island_box(im, sb):
    """灵动岛：屏幕顶部中间的深色胶囊（只在中段找，避开两侧状态栏图标）。"""
    x0, y0, x1, y1 = sb
    px = im.load()
    lo = x0 + int((x1 - x0) * 0.28)
    hi = x0 + int((x1 - x0) * 0.72)
    xs, ys = [], []
    for y in range(y0, min(y0 + 40, y1)):
        for x in range(lo, hi):
            if sum(px[x, y]) < 150:
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def main():
    files = []
    for a in sys.argv[1:]:
        files += sorted(glob.glob(a))
    if len(files) < 2:
        print(__doc__)
        return

    tpl = Image.open(files[0]).convert("RGB")
    tb = frame_box(tpl)
    ts = screen_box(tpl)
    island = island_box(tpl, ts)
    print(f"模板 {os.path.basename(files[0])}  机身 {tb}  屏幕 {ts}  灵动岛 {island}")

    # 蒙版：屏幕圆角矩形，挖掉灵动岛（保留模板自带的岛）
    mask = Image.new("L", tpl.size, 0)
    m = ImageDraw.Draw(mask)
    m.rounded_rectangle((ts[0] + SCREEN_PAD, ts[1] + SCREEN_PAD,
                         ts[2] - 1 - SCREEN_PAD, ts[3] - 1 - SCREEN_PAD),
                        radius=MASK_RADIUS, fill=255)
    if island:
        m.rectangle((island[0] - 6, island[1] - 6, island[2] + 6, island[3] + 6), fill=0)

    for path in files[1:]:
        src = Image.open(path).convert("RGB")
        if src.size != tpl.size:
            print(f"  !! 画布不一致，先跑 phone-align：{path}")
            continue
        ss = screen_box(src)
        content = src.crop(ss).resize((ts[2] - ts[0], ts[3] - ts[1]), Image.LANCZOS)

        # 抹掉内容自带的灵动岛，交给模板提供
        if island:
            d = ImageDraw.Draw(content)
            ix0 = island[0] - 8 - ts[0]
            ix1 = island[2] + 8 - ts[0]
            iy0 = 0
            iy1 = island[3] + 8 - ts[1]
            d.rectangle((max(0, ix0), iy0, ix1, iy1), fill=tpl.getpixel((ts[0] + 20, ts[1] + 30)))

        out = tpl.copy()
        out.paste(content, (ts[0], ts[1]),
                  mask.crop((ts[0], ts[1], ts[2], ts[3])))
        out.save(path, optimize=True)

        fb = frame_box(out)
        print(f"  {os.path.basename(path):<16} 屏幕 {ss} -> 机身 {fb} "
              f"{'一致' if fb == tb else '!! 不一致'}")


if __name__ == "__main__":
    main()

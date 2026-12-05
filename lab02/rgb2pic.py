"""把一堆数字画回图片（作用同《CTF那些事儿》2.1.6 的 RGB2pic.py）。

用法（cmd 里，需要 Python 3 和 Pillow：pip install pillow）：
    python rgb2pic.py 数据文件 宽 [row|col]

    数据文件：每行一个像素的 "R, G, B"，或者只有 0 和 1 的一串字符（1 画黑）
    宽      ：图片宽度。不知道就先不写，脚本会列出所有能整除的候选
    row|col ：按行填（默认）还是按列填。出现斜条纹就换一种试
    图很小时（比如 27 × 27 的二维码），会另存一张放大的，扫那一张

例：
    python rgb2pic.py ce.txt            # 只列出候选宽高
    python rgb2pic.py ce.txt 887 col    # 宽 887，按列填，输出 ce.txt_887_col.png
"""
import re
import sys

from PIL import Image


def load(path):
    text = open(path, encoding="utf-8", errors="ignore").read()
    compact = re.sub(r"[\s,]", "", text)
    if compact and set(compact) <= {"0", "1"}:
        return [(0, 0, 0) if c == "1" else (255, 255, 255) for c in compact]
    pixels = []
    for line in text.splitlines():
        nums = [int(n) for n in re.findall(r"\d+", line)]
        if len(nums) >= 3:
            pixels.append(tuple(nums[:3]))
    return pixels


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    pixels = load(sys.argv[1])
    n = len(pixels)
    print(f"共 {n} 个像素")
    if len(sys.argv) < 3:
        pairs = [(w, n // w) for w in range(2, n // 2 + 1) if n % w == 0]
        print("候选 宽 × 高：", "  ".join(f"{w}×{h}" for w, h in pairs) or "没有（像素个数是质数，检查数据）")
        return
    w = int(sys.argv[2])
    order = sys.argv[3] if len(sys.argv) > 3 else "row"
    h = -(-n // w)
    img = Image.new("RGB", (w, h), "white")
    for i, c in enumerate(pixels):
        x, y = (i % w, i // w) if order == "row" else (i // h, i % h)
        if x < w:
            img.putpixel((x, y), c)
    out = f"{sys.argv[1]}_{w}_{order}.png"
    img.save(out)
    print(f"已保存 {out}（{w} × {h}，{'按行' if order == 'row' else '按列'}）")
    k = -(-300 // max(w, h))
    if k > 1:  # 图太小（比如 27 × 27 的二维码）时另存一张放大的，方便看和扫码
        big = f"{sys.argv[1]}_{w}_{order}_x{k}.png"
        img.resize((w * k, h * k), Image.NEAREST).save(big)
        print(f"图太小，另存了放大 {k} 倍的 {big}")


if __name__ == "__main__":
    main()

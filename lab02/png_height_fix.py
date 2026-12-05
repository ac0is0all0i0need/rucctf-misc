"""PNG 宽高反推脚本（Misc 第二课）

用法（Windows 命令行）：
    python png_height_fix.py 图片.png

做的事：
    1. 读出 IHDR 里的宽、高和存着的 CRC；
    2. 按当前宽高重新计算 CRC，和存着的比较；
    3. 不一致时，先只改高度、再只改宽度、最后宽高一起试，找到能让 CRC 对上的值；
    4. 找到后另存为 原文件名_fixed.png（不覆盖原图）。
只用 Python 自带的库，不需要安装别的东西。
"""
import struct
import sys
import zlib
from pathlib import Path


def ihdr_crc(head, width, height):
    # IHDR 的 CRC 覆盖 4 字节类型 'IHDR' 和 13 字节数据
    body = head[12:16] + struct.pack(">II", width, height) + head[24:29]
    return zlib.crc32(body) & 0xFFFFFFFF


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return
    src = Path(sys.argv[1])
    data = src.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        print("这不是 PNG：开头不是 89 50 4E 47 0D 0A 1A 0A。缺文件头的话先用 010 补上。")
        return
    if data[12:16] != b"IHDR":
        print("第一个数据块不是 IHDR，文件结构可能损坏。")
        return
    width, height = struct.unpack(">II", data[16:24])
    stored = struct.unpack(">I", data[29:33])[0]
    now = ihdr_crc(data, width, height)
    print(f"IHDR 宽 {width}，高 {height}")
    print(f"存着的 CRC = {stored:08X}，按当前宽高算出 = {now:08X}")
    if stored == now:
        print("CRC 一致。宽高没有被单独改过（但出题人也可能重算了 CRC，可以手动改大高度看看）。")
        return

    print("CRC 不一致，开始反推……")
    found = None
    for h in range(1, 20001):
        if ihdr_crc(data, width, h) == stored:
            found = (width, h)
            break
    if not found:
        for w in range(1, 20001):
            if ihdr_crc(data, w, height) == stored:
                found = (w, height)
                break
    if not found:
        for w in range(1, 3001):
            for h in range(1, 3001):
                if ihdr_crc(data, w, h) == stored:
                    found = (w, h)
                    break
            if found:
                break
    if not found:
        print("没有找到能让 CRC 对上的宽高，CRC 本身可能也被改了。")
        return

    w, h = found
    print(f"原始尺寸：宽 {w}，高 {h}（高度字节 {struct.pack('>I', h).hex(' ').upper()}）")
    out = src.with_name(src.stem + "_fixed.png")
    out.write_bytes(data[:16] + struct.pack(">II", w, h) + data[24:])
    print(f"已另存为 {out.name}")


if __name__ == "__main__":
    main()

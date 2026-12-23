# -*- coding: utf-8 -*-
"""
Gera icon.ico (multi-resolucao) sem depender de Pillow.

Desenho: disco com a metade esquerda clara (ambar) e a direita escura, com
anel de tom medio em volta -- le como "brilho / escurecer" mesmo a 16x16.

Uso:  python build_icon.py
"""

import os
import struct

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
SIZES = (256, 128, 64, 48, 32, 16)

LIGHT = (0xFF, 0xCB, 0x6B)   # RGB - metade clara
DARK = (0x20, 0x26, 0x34)    # RGB - metade escura
RING = (0x6B, 0x78, 0x94)    # RGB - anel (tom medio: aparece no claro e no escuro)
SS = 4                       # supersampling


def render(size):
    """Retorna os pixels BGRA da imagem, de baixo para cima (formato DIB)."""
    c = (size - 1) / 2.0
    r_out = size / 2.0 - max(0.5, size * 0.03)
    r_in = r_out - max(1.0, size * 0.09)
    total = float(SS * SS)
    rows = []
    for y in range(size):
        row = bytearray()
        for x in range(size):
            acc_r = acc_g = acc_b = 0.0
            cov = 0.0
            for sy in range(SS):
                for sx in range(SS):
                    px = x + (sx + 0.5) / SS - c
                    py = y + (sy + 0.5) / SS - c
                    d = (px * px + py * py) ** 0.5
                    if d > r_out:
                        continue
                    col = RING if d > r_in else (DARK if px >= 0 else LIGHT)
                    acc_r += col[0]
                    acc_g += col[1]
                    acc_b += col[2]
                    cov += 1.0
            if cov == 0:
                row += b"\x00\x00\x00\x00"
                continue
            a = cov / total
            alpha = int(round(255 * a))
            # BGRA, sem pre-multiplicar (ICO usa alpha direto)
            row += bytes((int(acc_b / cov), int(acc_g / cov),
                          int(acc_r / cov), alpha))
        rows.append(bytes(row))
    return b"".join(reversed(rows))  # DIB e bottom-up


def build():
    images = []
    for size in SIZES:
        xor = render(size)
        mask_row = ((size + 31) // 32) * 4  # 1bpp, linha alinhada em 4 bytes
        and_mask = b"\x00" * (mask_row * size)
        header = struct.pack("<IiiHHIIiiII",
                             40, size, size * 2, 1, 32, 0,
                             len(xor) + len(and_mask), 0, 0, 0, 0)
        images.append(header + xor + and_mask)

    offset = 6 + 16 * len(images)
    out = struct.pack("<HHH", 0, 1, len(images))
    for size, data in zip(SIZES, images):
        out += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32,
                           len(data), offset)
        offset += len(data)
    out += b"".join(images)

    with open(OUT, "wb") as f:
        f.write(out)
    print("icon.ico gerado: %d bytes, tamanhos %s" % (len(out), list(SIZES)))


if __name__ == "__main__":
    build()

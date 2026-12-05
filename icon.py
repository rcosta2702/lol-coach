"""Generate an original compass icon using the Python standard library."""
from pathlib import Path
import struct
import zlib


def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))


def compass(size):
    pixels = bytearray()
    for y in range(size):
        pixels.append(0)
        for x in range(size):
            a, b = (x + .5) / size - .5, (y + .5) / size - .5
            radius = a*a + b*b
            color = (16, 25, 34, 255)
            if radius > .247:
                color = (0, 0, 0, 0)
            elif .150 < radius < .167 or abs(a + b*.52) < .103*(1-abs(b)/.35):
                color = (135, 223, 192, 255) if b < 0 or radius > .15 else (187, 151, 95, 255)
            pixels.extend(color)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    sizes = [16, 32, 48, 64, 128, 256]
    header = struct.pack("<HHH", 0, 1, len(sizes))
    images = bytearray()
    for size in sizes:
        png = compass(size)
        header += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(png),
                              6 + 16*len(sizes) + len(images))
        images.extend(png)
    Path("rota.ico").write_bytes(header + images)

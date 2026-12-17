"""Generate original small raster assets for the Nova skin."""
import math
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]


def png(width, height, samples, alpha=False):
    channels = 4 if alpha else 3
    stride = width * channels
    data = b"".join(b"\x00" + samples[y:y + stride] for y in range(0, len(samples), stride))

    def chunk(name, body):
        payload = name + body
        return struct.pack(">I", len(body)) + payload + struct.pack(">I", zlib.crc32(payload))

    header = struct.pack(">IIBBBBB", width, height, 8, 6 if alpha else 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(data, 9)) + chunk(b"IEND", b"")


def horizon():
    width, height = 960, 540
    samples = bytearray()
    for y in range(height):
        for x in range(width):
            u, v = x / width, y / height
            light = math.exp(-((u - .82) ** 2 * 11 + (v - .24) ** 2 * 16))
            ridge = .77 + .05 * math.sin(u * 15) + .018 * math.sin(u * 41)
            mist = max(0, 1 - abs(v - ridge) * 21) * (u ** 2)
            band = .35 if v > ridge else 1
            base = (8 + 11 * light + 8 * mist, 14 + 31 * light + 23 * mist,
                    24 + 61 * light + 39 * mist)
            samples.extend(round(channel * band + (1 - band) * 7) for channel in base)
    return png(width, height, bytes(samples))


def mark():
    edge = 128
    pixels = bytearray()
    for y in range(edge):
        for x in range(edge):
            major = abs(x - 64) / 53 + abs(y - 64) / 54
            minor = abs(x - 83) / 31 + abs(y - 40) / 30
            line = min(abs(major - .80), abs(minor - .71))
            alpha = round(255 * min(1, max(0, (.052 - line) * 38)))
            pixels.extend((111, 208, 247, alpha))
    return png(edge, edge, bytes(pixels), alpha=True)


if __name__ == "__main__":
    media = ROOT / "skins/skin.novamedia/media/nova"
    media.mkdir(parents=True, exist_ok=True)
    (media / "horizon.png").write_bytes(horizon())
    (media / "mark.png").write_bytes(mark())
    (media / "pixel.png").write_bytes(png(1, 1, b"\xff\xff\xff"))

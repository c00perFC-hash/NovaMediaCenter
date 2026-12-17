"""Render the original Dirk Edition artwork and synthesize its ten-second soundtrack."""
import hashlib
import math
from pathlib import Path
import random
import shutil
import subprocess
import wave

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "skins/skin.novamedia/media/nova"
WORK = ROOT / "builds/3.1.0"
SIZE = (1280, 720)
FPS = 30
SAMPLE_RATE = 48000


def camera(image, zoom, horizontal=0.5, vertical=0.5):
    width, height = image.size
    crop_width, crop_height = width / zoom, height / zoom
    x, y = (width - crop_width) * horizontal, (height - crop_height) * vertical
    return image.resize(SIZE, Image.Resampling.BICUBIC, (x, y, x + crop_width, y + crop_height))


def smooth(value):
    value = max(0, min(1, value))
    return value * value * (3 - 2 * value)


def cloud_layer():
    noise = np.random.default_rng(116).uniform(0, 255, (16, 43)).astype(np.uint8)
    haze = Image.fromarray(noise).resize((1510, 310), Image.Resampling.BICUBIC)
    vertical = np.sin(np.linspace(0, math.pi, 310)) ** 2
    return Image.fromarray((np.asarray(haze) * vertical[:, None] * 0.30).astype(np.uint8))


def apply_cloud(frame, cloud, elapsed, y):
    x = 70 + int(elapsed * 19) % 145
    frame.paste((147, 151, 145), (0, y, SIZE[0], y + 310), cloud.crop((x, 0, x + SIZE[0], 310)))


def render_audio(path):
    rng = np.random.default_rng(199)
    t = np.arange(10 * SAMPLE_RATE) / SAMPLE_RATE
    rumble = np.interp(t, np.linspace(0, 10, 390), rng.uniform(-1, 1, 390))
    thunder = (0.11 * rumble + 0.075 * np.sin(2 * np.pi * (36 * t - 0.9 * t**2)))
    thunder *= np.sin(np.pi * np.minimum(t / 3.3, 1)) ** 1.45
    channels = [thunder.copy(), thunder.copy()]
    for onset, frequency in zip((3.22, 3.52, 3.75, 4.12, 4.42, 4.76, 5.12, 5.46),
                                (82.41, 82.41, 98, 82.41, 110, 98, 82.41, 73.42)):
        length = min(int(0.52 * SAMPLE_RATE), len(t) - int(onset * SAMPLE_RATE))
        phase = np.arange(length) / SAMPLE_RATE
        envelope = (1 - np.exp(-phase * 460)) * np.exp(-phase * 8)
        start = int(onset * SAMPLE_RATE)
        for channel, detune in zip(channels, (0.996, 1.004)):
            angle = 2 * np.pi * frequency * detune * phase
            waves = np.sin(angle) + 0.53 * np.sin(angle * 1.5) + 0.33 * np.sin(angle * 2)
            channel[start:start + length] += 0.25 * envelope * np.tanh(3.1 * waves)
    for onset, level, ring in ((3.14, 0.26, 760), (4.72, 0.19, 920), (6.0, 0.28, 132)):
        d = np.maximum(0, t - onset)
        decay = (1 - np.exp(-d * 950)) * np.exp(-d * 8.5)
        noise = rng.normal(0, 0.30, len(t))
        hit = level * decay * (0.52 * np.sin(2 * np.pi * d * ring) + 0.43 * np.sin(2 * np.pi * d * 49) + noise)
        for channel in channels:
            channel += hit
    sound = np.column_stack(channels) * np.minimum(1, t[:, None] * 7) * np.minimum(1, (10 - t[:, None]) * 2)
    sound = np.clip(sound, -0.75, 0.75)
    with wave.open(str(path), "wb") as audio:
        audio.setparams((2, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        audio.writeframes((sound * 32767).astype("<i2").tobytes())


def font(name, size):
    windows = Path("C:/Windows/Fonts") / name
    return ImageFont.truetype(str(windows) if windows.is_file() else "DejaVuSerif.ttf", size)


def draw_titles(frame, opacity):
    overlay = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(overlay)
    for y, value, typeface, size, color in (
        (424, "NOVA MEDIACENTER", "georgiab.ttf", 55, (231, 221, 193)),
        (505, "D I R K   E D I T I O N", "georgia.ttf", 39, (214, 178, 86)),
        (574, "Willkommen in deinem Reich.", "georgiai.ttf", 31, (222, 214, 191)),
    ):
        draw.text((640, y), value, font=font(typeface, size), fill=(*color, opacity), anchor="mm")
    return Image.alpha_composite(frame.convert("RGBA"), overlay).convert("RGB")


def prepare_scene(name):
    path = MEDIA / f"dirk-{name}.jpg"
    return ImageOps.fit(Image.open(path).convert("RGB"), (1600, 900))


def frames():
    landscape = prepare_scene("landscape")
    forge = prepare_scene("forge")
    crest = Image.open(MEDIA / "dirk-crest.png").convert("RGBA")
    hammer = Image.open(MEDIA / "dirk-hammer.png").convert("RGBA")
    hammer.thumbnail((430, 330), Image.Resampling.LANCZOS)
    cloud = cloud_layer()
    rng = random.Random(72)
    sparks = [(rng.uniform(-335, 340), rng.uniform(100, 435), rng.uniform(0.28, 0.93),
               rng.uniform(0.4, 2.7)) for _ in range(125)]
    black = Image.new("RGB", SIZE, (9, 9, 9))
    for index in range(FPS * 10):
        t = index / FPS
        if t < 3:
            frame = camera(landscape, 1.04 + t * 0.042, 0.43 + t * 0.08, 0.43)
            apply_cloud(frame, cloud, t, 370)
            frame = Image.blend(black, frame, smooth(t / 0.52) * (1 - 0.72 * smooth((t - 2.7) / 0.3)))
        elif t < 6:
            hit = max(math.exp(-abs(t - onset) * 34) for onset in (3.15, 4.72))
            frame = camera(forge, 1.08 + 0.034 * (t - 3), 0.50 + math.sin(t * 67) * hit * 0.14)
            swing = max(math.exp(-abs(t - onset) * 12) for onset in (3.15, 4.72))
            tool = hammer.rotate(32 - 51 * swing, Image.Resampling.BICUBIC, expand=True)
            frame.paste(tool, (622 + int(swing * -105), 3 + int(swing * 258)), tool)
            apply_cloud(frame, cloud, t, 64)
            draw = ImageDraw.Draw(frame)
            for onset in (3.15, 4.72):
                elapsed = t - onset
                for vx, vy, lifespan, radius in sparks:
                    if not 0 <= elapsed < lifespan:
                        continue
                    alpha = 1 - elapsed / lifespan
                    x = 650 + vx * elapsed
                    y = 425 - vy * elapsed + 280 * elapsed**2
                    color = (int(140 + 115 * alpha), int(62 + 135 * alpha), int(17 + 105 * alpha))
                    draw.line((x - vx * 0.033, y + (vy - elapsed * 560) * 0.033, x, y),
                              fill=color, width=max(1, round(radius * alpha)))
            frame = Image.blend(frame, Image.new("RGB", SIZE, (255, 156, 53)), hit * 0.14)
            frame = Image.blend(black, frame, (0.36 + 0.64 * smooth((t - 3) / 0.18)) * (1 - 0.84 * smooth((t - 5.7) / 0.3)))
        else:
            frame = Image.blend(black, camera(landscape, 1.22), 0.18)
            apply_cloud(frame, cloud, t, 352)
            amount = smooth((t - 6) / 0.96)
            small = smooth((t - 7.7) / 0.45)
            side = int(400 + amount * 95 - small * 174)
            emblem = ImageOps.contain(crest, (side, side), Image.Resampling.LANCZOS)
            x = (SIZE[0] - emblem.width) // 2
            y = int(360 - emblem.height / 2 - 115 * small)
            glint = Image.new("L", emblem.size)
            shine = int((t - 6.56) * 555)
            ImageDraw.Draw(glint).polygon((shine - 72, 0, shine - 28, 0, shine + 74, side, shine + 24, side), fill=72)
            glint = ImageChops.multiply(glint, emblem.getchannel("A"))
            frame.paste(emblem, (x, y), emblem.getchannel("A").point(lambda p: int(p * amount)))
            frame.paste((255, 218, 125), (x, y, x + emblem.width, y + emblem.height), glint)
            if t >= 8:
                frame = draw_titles(frame, round(255 * smooth((t - 8) / 0.35)))
            frame = Image.blend(frame, black, smooth((t - 9.56) / 0.43))
        yield frame


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    wav = WORK / "dirk-soundtrack.wav"
    render_audio(wav)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    intro = MEDIA / "dirk-intro.mp4"
    args = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{SIZE[0]}x{SIZE[1]}", "-r", str(FPS), "-i", "pipe:0", "-i", str(wav),
            "-vf", "scale=1920:1080:flags=lanczos", "-c:v", "libx264", "-preset", "fast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1", "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart", "-shortest", str(intro)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for frame in frames():
            encoder.stdin.write(frame.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg konnte das Intro nicht kodieren.")
    silent = MEDIA / "dirk-intro-silent.mp4"
    subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(intro),
                    "-map", "0:v:0", "-c", "copy", "-movflags", "+faststart",
                    str(silent)], check=True)
    for path in (intro, silent):
        path.with_suffix(".sha256").write_text(hashlib.sha256(path.read_bytes()).hexdigest() + "\n", encoding="ascii")
    shutil.copyfile(intro, WORK / "NovaMediaCenter-3.1.0-Dirk-Intro.mp4")


if __name__ == "__main__":
    main()

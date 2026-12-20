import asyncio
import os
import shutil
import textwrap
import time
import urllib.parse
import requests
import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import (
    AudioFileClip,
    ImageClip,
    CompositeVideoClip,
    concatenate_videoclips,
)

VOICE = "uz-UZ-SardorNeural"
WIDTH, HEIGHT = 1080, 1920
OUTPUT_FILE = "stanislav_petrov_short.mp4"

SCENES = [
    {
        "text": "1983-yil 26-sentabr. Yer yuzi 30 daqiqadan keyin butunlay yo‘q bo‘lib ketishi mumkin edi.",
        "prompt": "Cinematic photorealistic 1983 Soviet military base at night in heavy rain, barbed wire, glowing searchlights, cold war atmosphere, vertical 9:16, 8k",
    },
    {
        "text": "Insoniyatni faqat bitta odamning qoidani buzishi qutqarib qoldi.",
        "prompt": "Cinematic dimly lit 1983 Soviet underground nuclear command bunker, rows of analog radar monitors glowing amber and green, red warning light, vertical 9:16, 8k",
    },
    {
        "text": "Sovet Ittifoqining maxfiy bunkerida ofitser Stanislav Petrov navbatchilik qilayotgan edi.",
        "prompt": "Photorealistic 44-year-old Soviet military officer in dark green uniform sitting at a 1983 command console wearing headphones, serious face, moody bunker lighting, vertical 9:16, 8k",
    },
    {
        "text": "Birdan monitor qizil rangda miltilladi va sirena chalindi. Tizim AQShdan 5 ta yadroviy raketa uchirilganini ko‘rsatdi!",
        "prompt": "Extreme close up of a vintage 1983 Soviet radar computer screen flashing bright red alert warning lights, dramatic shadows, dark bunker, vertical 9:16, 8k",
    },
    {
        "text": "Nishon — Moskva! Harbiy qoidaga ko‘ra, Petrov zudlik bilan rahbariyatga xabar berishi kerak edi.",
        "prompt": "Soviet nuclear early warning satellite view of Earth with glowing red missile trajectory arcs flying toward Moscow, cinematic space documentary style, vertical 9:16, 8k",
    },
    {
        "text": "Shunda Sovet Ittifoqi ham javob zarbasini berar va Uchinchi jahon urushi boshlanardi.",
        "prompt": "Soviet military officers in 1983 underground bunker looking panicked and stressed at red glowing control panels, dramatic red rim lighting, vertical 9:16, 8k",
    },
    {
        "text": "Hamma undan tezroq qaror qabul qilishni talab qilardi. Atigi bir necha daqiqa vaqt bor edi.",
        "prompt": "Cinematic close-up portrait of a tense 1983 Soviet officer sweating, red screen light reflecting on his eyes, holding a vintage red telephone receiver, vertical 9:16, 8k",
    },
    {
        "text": "Petrov ko‘z oldida yadroviy qiyomatni tasavvur qildi...",
        "prompt": "Intercontinental ballistic nuclear missile launching out of an underground silo at night with massive blinding fire and smoke, dramatic cinematic shot, vertical 9:16, 8k",
    },
    {
        "text": "Bexabar uxlayotgan millionlab odamlar bir necha daqiqada kulga aylanishi mumkin edi.",
        "prompt": "Peaceful Moscow skyline and Kremlin at night in 1983, warm streetlights, calm sleeping city under dark clouds, cinematic documentary photography, vertical 9:16, 8k",
    },
    {
        "text": "Lekin Petrov mantiqiy o‘yladi: Agar AQSh rostdan hujum qilsa, 5 ta emas, yuzlab raketa uchirardi!",
        "prompt": "Soviet officer firmly picking up a vintage red rotary phone on a metal desk inside a dark bunker, stark beam of light, decisive heroic expression, vertical 9:16, 8k",
    },
    {
        "text": "U qattiq tavakkal qildi va yuqoriga hujum emas, tizimda soxta signal deb xabar berdi.",
        "prompt": "Close up of a vintage 1983 Soviet analog wall clock inside a concrete bunker, ticking seconds, dramatic shadows and tension, red warning glow, vertical 9:16, 8k",
    },
    {
        "text": "Oradan 20 daqiqa o‘tdi... Hech narsa portlamadi.",
        "prompt": "Low Earth orbit twilight view, vintage 1980s Soviet satellite in foreground, intense bright orange sunlight reflecting off high-altitude white clouds, vertical 9:16, 8k",
    },
    {
        "text": "Ma’lum bo‘lishicha, sun’iy yo‘ldosh bulutlardan aks etgan quyosh nurini raketa olovi deb adashtirgan ekan.",
        "prompt": "1983 Soviet underground bunker where red alarm lights turned off, officers relaxing in relief, officer Petrov leaning back in his chair exhausted, vertical 9:16, 8k",
    },
    {
        "text": "Bugun biz yashayotganimizning sababchisi — o‘sha tunda qoidani buzgan bitta insonning sovuqqonligi.",
        "prompt": "Inspirational warm sunlit morning view of peaceful Earth horizon from space, blue atmosphere and golden sunrise, cinematic documentary finale, vertical 9:16, 8k",
    },
]

os.makedirs("temp", exist_ok=True)


def get_font(size=56):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def create_subtitle_image(text, width=WIDTH, height=HEIGHT):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = get_font(54)

    wrapped = textwrap.wrap(text, width=28)
    line_height = 72
    total_height = len(wrapped) * line_height
    y_start = height - 480 - (total_height // 2)

    for i, line in enumerate(wrapped):
        bbox = draw.textbbox((0, 0), line, font=font)
        text_w = bbox[2] - bbox[0]
        x = (width - text_w) // 2
        y = y_start + i * line_height

        for dx in (-3, -2, 0, 2, 3):
            for dy in (-3, -2, 0, 2, 3):
                if dx != 0 or dy != 0:
                    draw.text((x + dx, y + dy), line, font=font, fill=(0, 0, 0, 255))
        draw.text((x, y), line, font=font, fill=(255, 255, 255, 255))

    return np.array(img)


async def generate_audio(text: str, output_path: str):
    communicate = edge_tts.Communicate(text, VOICE, rate="+5%", pitch="-2Hz")
    await communicate.save(output_path)


def create_fallback_image(output_path: str):
    img = Image.new("RGB", (WIDTH, HEIGHT), (15, 20, 30))
    img.save(output_path)


def download_image(prompt: str, output_path: str, seed: int, prev_img: str = None):
    encoded = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=1080&height=1920&nologo=true&seed={seed}"
    headers = {"User-Agent": "Mozilla/5.0"}

    for attempt in range(4):
        try:
            r = requests.get(url, headers=headers, timeout=60)
            if r.status_code == 200 and len(r.content) > 10000:
                with open(output_path, "wb") as f:
                    f.write(r.content)
                time.sleep(2)
                return
            print(f"Server javobi {r.status_code} (urinish {attempt+1}), kutilmoqda...")
        except Exception as e:
            print(f"Rasm yuklashda xatolik (urinish {attempt+1}): {e}")
        time.sleep(4)

    # Agar Pollinations javob bermasa, xato bermasdan zaxira rasm ishlatadi
    if prev_img and os.path.exists(prev_img):
        print("Zaxira: oldingi rasm ishlatildi.")
        shutil.copy(prev_img, output_path)
    else:
        print("Zaxira: qorong'i fon yaratildi.")
        create_fallback_image(output_path)


def make_scene_clip(idx: int, scene: dict, prev_img: str = None):
    audio_path = f"temp/audio_{idx}.mp3"
    img_path = f"temp/img_{idx}.jpg"

    print(f"[{idx+1}/{len(SCENES)}] Ovoz va rasm tayyorlanmoqda...")
    asyncio.run(generate_audio(scene["text"], audio_path))
    download_image(scene["prompt"], img_path, seed=100 + idx, prev_img=prev_img)

    audio = AudioFileClip(audio_path)
    duration = audio.duration

    img = (
        ImageClip(img_path)
        .resize(height=HEIGHT)
        .set_duration(duration)
        .resize(lambda t: 1 + 0.08 * (t / duration))
        .set_position("center")
    )

    subtitle_arr = create_subtitle_image(scene["text"])
    txt = ImageClip(subtitle_arr).set_duration(duration).set_position("center")

    video = CompositeVideoClip([img, txt], size=(WIDTH, HEIGHT)).set_audio(audio)
    return video, img_path


def main():
    clips = []
    last_img = None
    for i, scene in enumerate(SCENES):
        clip, last_img = make_scene_clip(i, scene, prev_img=last_img)
        clips.append(clip)

    print("Barcha sahnalar birlashtirilmoqda...")
    final_video = concatenate_videoclips(clips, method="compose")
    final_video.write_videofile(
        OUTPUT_FILE,
        fps=24,
        codec="libx264",
        audio_codec="aac",
        threads=4,
        preset="medium",
    )
    print(f"TAYYOR! Video saqlandi: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

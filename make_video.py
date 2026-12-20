import asyncio
import os
import urllib.parse
import requests
import edge_tts
from moviepy.editor import (
    AudioFileClip,
    ImageClip,
    TextClip,
    CompositeVideoClip,
    concatenate_videoclips,
)
from moviepy.config import change_settings

# Linux / GitHub Actions uchun ImageMagick sozlamasi
if os.path.exists("/usr/bin/convert"):
    change_settings({"IMAGEMAGICK_BINARY": "/usr/bin/convert"})

VOICE = "uz-UZ-SardorNeural"  # O'zbekcha jiddiy erkak ovozi
WIDTH, HEIGHT = 1080, 1920
OUTPUT_FILE = "stanislav_petrov_short.mp4"

# 14 ta kino sahnasi (O'zbekcha matn + Realistik rasm prompti)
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


async def generate_audio(text: str, output_path: str):
    communicate = edge_tts.Communicate(text, VOICE, rate="+5%", pitch="-2Hz")
    await communicate.save(output_path)


def download_image(prompt: str, output_path: str, seed: int):
    encoded = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=1080&height=1920&nologo=true&seed={seed}"
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=60)
            if r.status_code == 200 and len(r.content) > 10000:
                with open(output_path, "wb") as f:
                    f.write(r.content)
                return
        except Exception as e:
            print(f"Rasm yuklashda xatolik (urinish {attempt+1}): {e}")
    raise RuntimeError(f"Rasm yuklab bo'lmadi: {prompt}")


def make_scene_clip(idx: int, scene: dict):
    audio_path = f"temp/audio_{idx}.mp3"
    img_path = f"temp/img_{idx}.jpg"

    print(f"[{idx+1}/{len(SCENES)}] Ovoz va rasm tayyorlanmoqda...")
    asyncio.run(generate_audio(scene["text"], audio_path))
    download_image(scene["prompt"], img_path, seed=100 + idx)

    audio = AudioFileClip(audio_path)
    duration = audio.duration

    # Rasmga silliq Zoom-in (Ken Burns) effekti
    img = (
        ImageClip(img_path)
        .resize(height=HEIGHT)
        .set_duration(duration)
        .resize(lambda t: 1 + 0.08 * (t / duration))
        .set_position("center")
    )

    # Ekrandagi o'zbekcha subtitr
    txt = (
        TextClip(
            scene["text"],
            fontsize=56,
            color="white",
            font="DejaVu-Sans-Bold",
            stroke_color="black",
            stroke_width=3,
            method="caption",
            size=(WIDTH - 140, None),
            align="center",
        )
        .set_duration(duration)
        .set_position(("center", HEIGHT - 480))
    )

    video = CompositeVideoClip([img, txt], size=(WIDTH, HEIGHT)).set_audio(audio)
    return video


def main():
    clips = []
    for i, scene in enumerate(SCENES):
        clips.append(make_scene_clip(i, scene))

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

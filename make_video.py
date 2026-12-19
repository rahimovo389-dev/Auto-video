import os
import subprocess

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
if not os.path.exists(FONT):
    FONT = ""

font_arg = f":fontfile={FONT}" if FONT else ""

vf = (
    "geq=r='128+60*sin(2*PI*T/6+X/400)':"
    "g='60+40*cos(2*PI*T/8+Y/500)':"
    "b='160+70*sin(2*PI*T/5+(X+Y)/600)',"
    f"drawtext=text='AVTO VIDEO':fontcolor=white{font_arg}:fontsize=84:"
    "x=(w-text_w)/2:y=h*0.32:enable='between(t,0,4)',"
    f"drawtext=text='GitHub Actions':fontcolor=0x00f5d4{font_arg}:fontsize=68:"
    "x=(w-text_w)/2:y=h*0.48:enable='between(t,4,8)',"
    f"drawtext=text='Tayyor MP4!':fontcolor=0xfee440{font_arg}:fontsize=76:"
    "x=(w-text_w)/2:y=h*0.62:enable='between(t,8,12)',"
    "fade=t=in:st=0:d=0.6,fade=t=out:st=11.4:d=0.6"
)

cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "color=c=0x0f172a:s=1080x1920:r=30:d=12",
    "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=44100:duration=12",
    "-vf", vf,
    "-af", "volume=0.08,afade=t=in:st=0:d=1,afade=t=out:st=10.5:d=1.5",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "128k",
    "-shortest",
    "output.mp4"
]

subprocess.run(cmd, check=True)
print("Normal video tayyor!")

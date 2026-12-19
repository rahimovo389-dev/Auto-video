import subprocess

cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "color=c=0x1e1e2e:s=720x1280:d=5",
    "-vf", "drawtext=text='Salom GitHub!':fontcolor=white:fontsize=56:x=(w-text_w)/2:y=(h-text_h)/2",
    "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "output.mp4"
]
subprocess.run(cmd, check=True)
print("Video tayyor!")

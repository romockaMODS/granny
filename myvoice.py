import re, os, json, zlib, subprocess, time

# МЕНЯЙТЕ ЗДЕСЬ: голос, высота, скорость
voices = {
    "Бабушка": ("ru-RU-SvetlanaNeural", "-6Hz",  "-10%"),
    "Дед":     ("ru-RU-DmitryNeural",   "-10Hz", "-8%"),
    "Арсений": ("ru-RU-DmitryNeural",   "+14Hz", "+4%"),
}

subprocess.run("pip install --break-system-packages -q edge-tts", shell=True, check=True)
subprocess.run("which ffmpeg || (sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg)", shell=True, check=True)
base = "src/main/resources/assets/granny"
os.makedirs(base + "/sounds", exist_ok=True)
text = open("src/main/java/com/example/granny/Story.java", encoding="utf-8").read()
sounds = {}
for who, line in re.findall(r'"(Бабушка|Дед|Арсений): ([^"]+)"', text):
    key = "v%d" % zlib.crc32(f"{who}: {line}".encode())
    voice, pitch, rate = voices[who]
    for attempt in range(3):
        try:
            subprocess.run(["edge-tts", "--voice", voice, f"--pitch={pitch}", f"--rate={rate}",
                            "--text", line, "--write-media", "t.mp3"], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "t.mp3", "-ac", "1",
                            "-c:a", "libvorbis", f"{base}/sounds/{key}.ogg"], check=True)
            sounds[key] = {"sounds": ["granny:" + key]}
            break
        except Exception as ex:
            print("::warning::Retry", line, ex)
            time.sleep(3)
json.dump(sounds, open(base + "/sounds.json", "w"))
print("VOICE OK:", len(sounds))

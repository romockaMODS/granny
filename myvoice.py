import re, os, json, zlib, subprocess, time

# МЕНЯЙТЕ ЗДЕСЬ: голос, высота, скорость
voices = {
    "Бабушка": ("ru-RU-SvetlanaNeural", "-6Hz",  "-10%"),
    "Дед":     ("ru-RU-DmitryNeural",   "-10Hz", "-8%"),
    "Арсений": ("ru-RU-DmitryNeural",   "+14Hz", "+4%"),
}

subprocess.run("pip install --break-system-packages -q -U edge-tts", shell=True, check=True)
subprocess.run("which ffmpeg || (sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg)", shell=True, check=True)
base = "src/main/resources/assets/granny"
os.makedirs(base + "/sounds", exist_ok=True)
text = open("src/main/java/com/example/granny/Story.java", encoding="utf-8").read()
sounds = {}
lines = re.findall(r'"(Бабушка|Дед|Арсений): ([^"]+)"', text)
# до 8 кругов: каждый круг повторяет только то, что не получилось
for round_no in range(8):
    for who, line in lines:
        key = "v%d" % zlib.crc32(f"{who}: {line}".encode())
        if key in sounds:
            continue
        voice, pitch, rate = voices[who]
        said = line
        # если фраза не выходит, меняем то, как её читать (в игре текст тот же)
        if round_no >= 2:
            pitch, rate = "+0Hz", "+0%"
        if round_no >= 3:
            said = line.replace("...", ",").replace("!", ".")
        if round_no >= 5:
            said = "Ну, " + said
        if round_no >= 6:
            voice = "ru-RU-SvetlanaNeural" if "Dmitry" in voice else "ru-RU-DmitryNeural"
        try:
            subprocess.run(["edge-tts", "--voice", voice, f"--pitch={pitch}", f"--rate={rate}",
                            "--text", said, "--write-media", "t.mp3"], check=True,
                           timeout=60, stderr=subprocess.DEVNULL)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "t.mp3", "-ac", "1",
                            "-c:a", "libvorbis", f"{base}/sounds/{key}.ogg"], check=True)
            sounds[key] = {"sounds": ["granny:" + key]}
        except Exception:
            print("Не получилось, повторю:", line)
        time.sleep(2)
    print("Круг", round_no + 1, ":", len(sounds), "из", len(lines))
    if len(sounds) == len(lines):
        break
    time.sleep(20)
if len(sounds) < len(lines):
    print("::warning::Озвучено только", len(sounds), "из", len(lines))
json.dump(sounds, open(base + "/sounds.json", "w"))
print("VOICE OK:", len(sounds))

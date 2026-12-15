import requests
from PIL import Image
from pathlib import Path


ESP32_IP = "192.168.178.61" #"192.168.178.183"

def imageToPixels(path: str, champion: bool, skipBlack: bool = True):
    # Bild öffnen, in RGB umwandeln und exakt auf 64x64 skalieren
    try:
        with Image.open(path) as img:
            rgbImg = img.convert("RGB").resize((64, 64), Image.Resampling.LANCZOS)
    except FileNotFoundError:
        if champion:
            pathSplit = path.split("_", 1)
            actualSkinNumber = int(pathSplit[1].split(".", 1)[0])
            root = Path(path.split("/", 2)[0] + "/" + path.split("/", 2)[1] + "/")
            entries = root.rglob("*")
            skinsList = [entry for entry in entries if entry.name.startswith(pathSplit[0].split("Icons/", 1)[1])]
            highestSkinMatch = 0
            for skin in skinsList:
                skinNumber = int(skin.name.split("_", 1)[1].split(".", 1)[0])
                if actualSkinNumber > skinNumber > highestSkinMatch:
                    highestSkinMatch = skinNumber
            path2 = pathSplit[0] + "_" + str(highestSkinMatch) + ".jpg"
            return imageToPixels(path2, True, skipBlack)

    pixels = []
    for y in range(64):
        for x in range(64):
            r, g, b = rgbImg.getpixel((x, y))
            if skipBlack and r == 0 and g == 0 and b == 0:
                continue
            pixels.append({"x": x, "y": y, "r": r, "g": g, "b": b})

    sendPixels(pixels)
    return None


def sendPixels(pixels):
    requests.post(f"http://{ESP32_IP}/pixels", json={"pixels": pixels},  timeout=5)

def clear():
     requests.post(f"http://{ESP32_IP}/clear",  timeout=5)
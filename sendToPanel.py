import requests
from PIL import Image
from pathlib import Path

def imageToPixels(path: str, champion: bool, skipBlack: bool = True):
    # Bild öffnen, in RGB umwandeln und exakt auf 64x64 skalieren
    try:
        with Image.open(path) as img:
            rgbImg = img.convert("RGB").resize((64, 64), Image.Resampling.LANCZOS)
    except FileNotFoundError:
        if champion:
            pathSplit = path.split("_", 1)
            actualSkinNumber = int(pathSplit[1].split(".", 1)[0])
            root = Path(path.split("/", 1)[0] + "/")
            entries = root.rglob("*")
            skinsList = [entry for entry in entries if entry.name.startswith(pathSplit[0].split("/", 1)[1])]
            highestSkinMatch = -1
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
    ESP32_IP = "192.168.178.183"#"192.168.178.61"  # Replace with the IP printed in Serial Monitor

    # Send pixels and clear the screen first using ?clear=1
    response = requests.post(f"http://{ESP32_IP}/pixels", json={"pixels": pixels},  timeout=5)
    #print("POST /pixels:", response.status_code, response.text)
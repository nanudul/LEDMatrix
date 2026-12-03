import cv2
import mss.tools
import numpy as np
import requests
import urllib3
import math

single_digit = {"top": 7, "left": 1435, "width": 9, "height": 14}
double_digit = {"top": 7, "left": 1435, "width": 19, "height": 14}
champ_icon = {"top": 965, "left": 575, "width": 64, "height": 64}
screen_scopes = [single_digit, double_digit, champ_icon]
# Warnung wegen selbstsigniertem Zertifikat des lokalen LoL-Clients unterdrücken
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://127.0.0.1:2999/liveclientdata"


def takeScreenshot():
    sct_img = 0
    with mss.mss() as sct:
        sct_img = sct.grab(screen_scopes[2])
    img_gray = cv2.cvtColor(np.array(sct_img), cv2.COLOR_BGR2GRAY)
    mss.tools.to_png(sct_img.rgb, sct_img.size, output="screenshot.png")
    return img_gray.astype(int)


def get_current_champion():
  try:
    active_player = requests.get(
        f"{BASE_URL}/activeplayer", verify=False, timeout=1
    ).json()
    players = requests.get(
        f"{BASE_URL}/playerlist", verify=False, timeout=1
    ).json()

    # In neueren Patches wird häufig riotId / riotIdGameName genutzt, teils noch summonerName
    active_name = active_player.get("riotIdGameName") or active_player.get(
        "summonerName"
    )

    for player in players:
      player_name = player.get("riotIdGameName") or player.get("summonerName")
      if player_name == active_name:
        return player.get("championName")

    # Fallback: oft steht der aktive Spieler in playerlist mit match-relevanten Feldern
    return None
  except requests.exceptions.RequestException:
    # Kein aktives Spiel läuft oder API noch nicht bereit
    return None


def build_rich_pixels(iterator):
    pixels = []

    # 1. Farbverlauf-Hintergrund (jeder 2. Pixel für sauberen Kontrast & schnellen HTTP-Request)
    for y in range(0, 64, 2):
        for x in range(0, 64, 2):
            r = int((x / 63) * 255)
            g = int((y / 63) * 255)
            b = int((1.0 - (x + y) / 126) * 220)
            pixels.append({"x": x, "y": y, "r": r, "g": g, "b": max(0, b)})

    # 2. Weißer Rahmen rund um die Matrix
    for i in range(64):
        pixels.append({"x": i, "y": 0, "r": 255, "g": 255, "b": 255})
        pixels.append({"x": i, "y": 63, "r": 255, "g": 255, "b": 255})
        pixels.append({"x": 0, "y": i, "r": 255, "g": 255, "b": 255})
        pixels.append({"x": 63, "y": i, "r": 255, "g": 255, "b": 255})

    # 3. Diagonalen und Fadenkreuz in kräftigen Farben
    #for i in range(4, 60):
    #    pixels.append({"x": i, "y": i, "r": 255, "g": 255, "b": 0})       # Gelb
    #    pixels.append({"x": i, "y": 63 - i, "r": 0, "g": 255, "b": 255})  # Cyan
    #    pixels.append({"x": 32, "y": i, "r": 255, "g": 0, "b": 120})      # Pink vertikal
    #    pixels.append({"x": i, "y": 32, "r": 255, "g": 0, "b": 120})      # Pink horizontal

    # 4. Farbiger Kreis in der Mitte
    cx, cy, radius = 32, 32, 16
    for y in range(12, 53):
        for x in range(12, 53):
            dist = math.hypot(x - cx, y - cy)
            if abs(dist - radius) < 1.2:
                pixels.append({"x": x, "y": y, "r": 255, "g": 255, "b": 255})

    # 5. Kleines Smiley-Gesicht im Kreis
    eyes = [(26, 28), (38, 28)]
    for ex, ey in eyes:
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                pixels.append({"x": ex + dx, "y": ey + dy, "r": 255, "g": 220, "b": 0})

    for x in range(25, 40):
        # Leichte Lächeln-Kurve nach unten
        offset = int(((x - 32) ** 2) / 18)
        y = 37 - offset * iterator
        pixels.append({"x": x, "y": y, "r": 255, "g": 220, "b": 0})
        pixels.append({"x": x, "y": y + 1, "r": 255, "g": 220, "b": 0})

    return pixels


if __name__ == "__main__":
  champ = get_current_champion()
  if champ:
    print(f"Aktueller Champion: {champ}")
  else:
    print("Kein laufendes Match erkannt.")
from asyncio.windows_events import NULL

import requests
import urllib3

# Warnung wegen selbstsigniertem Zertifikat des lokalen LoL-Clients unterdrücken
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://127.0.0.1:2999/liveclientdata"

def getCurrentPlayerName():
  try:
    activePlayer = requests.get(f"{BASE_URL}/activeplayer", verify=False, timeout=1).json()
    # In neueren Patches wird häufig riotId / riotIdGameName genutzt, teils noch summonerName
    return activePlayer.get("riotIdGameName") or activePlayer.get("summonerName")
  except requests.exceptions.RequestException:
    return None

def getCurrentChampionAndTeammatesAndTeam():
  championName = None
  teamName = None
  teammates = []
  try:
    players = requests.get(f"{BASE_URL}/playerlist", verify=False, timeout=1).json()

    for player in players:
      playerName = player.get("riotIdGameName") or player.get("summonerName")
      if playerName == getCurrentPlayerName():
        championName = player.get("championName")
        teamName = player.get("team")

    for player in players:
      if player.get("team") == teamName:
        teammates.append(player.get("riotIdGameName") or player.get("summonerName"))

    return championName, teammates, teamName
  except requests.exceptions.RequestException:
    # Kein aktives Spiel läuft oder API noch nicht bereit
    return None


def getSkinName(championName):
  try:
    playerList = requests.get(f"{BASE_URL}/playerlist", verify=False, timeout=1).json()
    for champion in playerList:
      if champion.get("championName") == championName:
        skin = champion.get("rawSkinName")
        return skin.split("displayname_", 1)[1]
  except requests.exceptions.RequestException:
    return None
  return None

def getEvents(lastEventId, currentPlayerName, teammates, dragonsAlly, dragonsEnemy):
  try:
    events = requests.get(f"{BASE_URL}/eventdata", verify=False, timeout=1).json()
    if len(events.get("Events")) >= lastEventId + 2:
      event = events.get("Events")[lastEventId + 1]
      #print(event)
      if event.get("EventName") == "GameEnd":
        print(event)
        if event.get("Result") == "Win":
          return lastEventId + 1, "Win", dragonsAlly, dragonsEnemy
        elif event.get("Result") == "Lose":
          return lastEventId + 1, "Loss", dragonsAlly, dragonsEnemy
      if event.get("EventName") == "MinionsSpawning":
        print(event)
        return lastEventId + 1, "MinionsSpawning", dragonsAlly, dragonsEnemy
      if event.get("KillerName") == currentPlayerName:
        if event.get("EventName") == "ChampionKill":
          if len(events.get("Events")) <= lastEventId + 2:
            print(event)
            return lastEventId + 1, "ChampionKill", dragonsAlly, dragonsEnemy
          elif events.get("Events")[lastEventId + 2].get("EventName") != "Multikill":
            if events.get("Events")[lastEventId + 2].get("EventName") == "FirstBlood" and events.get("Events")[lastEventId + 2].get("Recipient") == currentPlayerName:
              print(events.get("Events")[lastEventId + 2])
              return lastEventId + 1, "FirstBlood", dragonsAlly, dragonsEnemy
            print(event)
            return lastEventId + 1, "ChampionKill", dragonsAlly, dragonsEnemy
          else:
            print(events.get("Events")[lastEventId + 2])
            return lastEventId + 2, "Multikill" + str(events.get("Events")[lastEventId + 2].get("KillStreak")), dragonsAlly, dragonsEnemy
      if event.get("KillerName") == "V9NTRIX" and event.get("EventName") == "ChampionKill":
        print(event)
        return lastEventId + 1, "Tim", dragonsAlly, dragonsEnemy
      if event.get("KillerName") == "Greedo" and event.get("EventName") == "ChampionKill":
        print(event)
        return lastEventId + 1, "Fabian", dragonsAlly, dragonsEnemy
      if event.get("KillerName") == "weakside wilhelm" and event.get("EventName") == "ChampionKill":
        print(event)
        return lastEventId + 1, "Ben", dragonsAlly, dragonsEnemy
      if event.get("KillerName") == "Álexei Smirnoff" and event.get("EventName") == "ChampionKill":
        print(event)
        return lastEventId + 1, "Lennard", dragonsAlly, dragonsEnemy
      if event.get("EventName") == "BaronKill":
        for player in teammates:
          if player == event.get("KillerName"):
            print(event)
            return lastEventId + 1, "Baron", dragonsAlly, dragonsEnemy
      if event.get("EventName") == "DragonKill":
        for player in teammates:
          if player == event.get("KillerName"):
            dragonsAlly += 1
            print(event)
            if dragonsAlly == 4 and dragonsEnemy < 4:
              return lastEventId + 1, (event.get("DragonType") + "_soul"), dragonsAlly, dragonsEnemy
            return lastEventId + 1, event.get("DragonType"), dragonsAlly, dragonsEnemy
        dragonsEnemy += 1
      return lastEventId + 1, "Nothing", dragonsAlly, dragonsEnemy
    return lastEventId, "Nothing", dragonsAlly, dragonsEnemy
  except requests.exceptions.RequestException:
    return None
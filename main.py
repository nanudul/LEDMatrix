import random
import sys
import time

import UDPSender
import liveClientDataApi
import sendToPanel


champion = None
skin = None

def displayChampion():
    global champion
    global skin
    if champion is None:
        champion, _, _ = liveClientDataApi.getCurrentChampionAndTeammatesAndTeam()
        skin = liveClientDataApi.getSkinName(champion)
        if skin is not None:
            if "_" not in skin:
                skin = skin + "_0"
    sendToPanel.imageToPixels("res/championIcons/" + skin + ".jpg", True)

def checkForEvents(event, teamName):
    ret = 1

    # check for kills
    if event == "ChampionKill":
        UDPSender.stream_frames_udp("res/eventGifs/Kill.gif", loop=False)
        return ret
    if event.__contains__("Multikill"):
        multiScore = event.split("Multikill", 1)[1]
        print("multiscore: " + multiScore)
        UDPSender.stream_frames_udp("res/eventGifs/Multikill_" + str(multiScore) + ".gif", loop=False)
        return ret
    if event == "Tim":
        sendToPanel.imageToPixels("res/eventImages/Tim.png", False)
        return ret
    if event == "Fabian":
        UDPSender.stream_frames_udp("res/eventGifs/Fabian.gif", loop=False)
        return ret
    if event == "Ben":
        sendToPanel.imageToPixels("res/eventImages/Ben.jpg", False)
        return ret
    if event == "Lennard":
        UDPSender.stream_frames_udp("res/eventGifs/Lennard.gif", loop=False)
        return ret

    # check for dragons
    if event == "Air":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Air_dragon.gif", loop=False)
        return ret
    if event == "Chemtech":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Chemtech_dragon.gif", loop=False)
        return ret
    if event == "Fire":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Fire_dragon.gif", loop=False)
        return ret
    if event == "Hextech":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Hextech_dragon.gif", loop=False)
        return ret
    if event == "Earth":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Mountain_dragon.gif", loop=False)
        return ret
    if event == "Water":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Water_dragon.gif", loop=False)
        return ret
    if event == "Air_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Air_dragon_soul.gif", loop=False)
        return ret
    if event == "Chemtech_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Chemtech_dragon_soul.gif", loop=False)
        return ret
    if event == "Fire_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Fire_dragon_soul.gif", loop=False)
        return ret
    if event == "Hextech_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Hextech_dragon_soul.gif", loop=False)
        return ret
    if event == "Mountain_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Mountain_dragon_soul.gif", loop=False)
        return ret
    if event == "Water_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Water_dragon_soul.gif", loop=False)
        return ret
    if event == "Elder":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Elder_dragon.gif", loop=False)
        return ret

    # check for baron
    if event == "Baron":
        x = random.randint(0, 2)
        if x == 0:
            UDPSender.stream_frames_udp("res/eventGifs/Baron_kill.gif", loop=False)
        elif x == 1:
            UDPSender.stream_frames_udp("res/eventGifs/tungtungtung.gif", loop=False)
        elif x == 2:
            UDPSender.stream_frames_udp("res/eventGifs/Fabian.gif", loop=False)

        return ret

    # check for minions spawn
    if event == "MinionsSpawning":
        if teamName == "ORDER":
            UDPSender.stream_frames_udp("res/eventGifs/Minion_blue.gif", loop=False)
        else:
            UDPSender.stream_frames_udp("res/eventGifs/Minion_red.gif", loop=False)
        return ret

    # check for first blood
    if event == "FirstBlood":
        UDPSender.stream_frames_udp("res/eventGifs/FirstBlood.gif", loop=False)
        return ret

    # check for game end
    if event == "Win":
        if teamName == "ORDER":
            UDPSender.stream_frames_udp("res/eventGifs/Nexus_die_red.gif", loop=False)
        else:
            UDPSender.stream_frames_udp("res/eventGifs/Nexus_die_blue.gif", loop=False)
        sendToPanel.clear()
        sys.exit()
    if event == "Loss":
        displayChampion()
        time.sleep(2)
        sendToPanel.clear()
        sys.exit()

    return 3

if __name__ == '__main__':
    #UDPSender.stream_frames_udp("res/eventGifs/Nexus_die_red.gif", loop=False)
    currentPlayerName = liveClientDataApi.getCurrentPlayerName()
    _, teammates, teamName = liveClientDataApi.getCurrentChampionAndTeammatesAndTeam()
    displayChampion()
    lastEventId = -1
    iterator = -1
    dragonsAlly = 0
    dragonsEnemy = 0
    while True:
        if iterator == 2:
            displayChampion()
        lastEventId, event, dragonsAlly, dragonsEnemy = liveClientDataApi.getEvents(lastEventId, currentPlayerName, teammates, dragonsAlly, dragonsEnemy)
        iterator = checkForEvents(event, teamName)
        iterator += 1
        time.sleep(1)
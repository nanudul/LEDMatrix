import time

import UDPSender
import liveClientDataApi
import sendToPanel


def displayChampion(currentPlayerName):
    currentChampion, _ = liveClientDataApi.getCurrentChampionAndTeammates(currentPlayerName)
    currentSkin = liveClientDataApi.getSkinName(currentChampion)
    if currentSkin is not None:
        if "_" not in currentSkin:
            currentSkin = currentSkin + "_0"
        sendToPanel.imageToPixels("championIcons/" + currentSkin + ".jpg", True)

def checkForEvents(event, teamName):
    # check for kills
    if event == "ChampionKill":
        UDPSender.stream_frames_udp("res/eventGifs/Kill.gif", loop=False)
        return 1
    if event.__contains__("Multikill"):
        multiScore = event.split("Multikill", 1)[1]
        print("multiscore: " + multiScore)
        sendToPanel.imageToPixels("eventImages/Multikill_" + str(multiScore) + ".png", False)
        return 1
    if event == "Tim":
        sendToPanel.imageToPixels("res/eventImages/Tim.png", False)
        return 0
    if event == "Fabian":
        UDPSender.stream_frames_udp("res/eventGifs/Fabian.gif", loop=False)
        return 1
    if event == "Ben":
        sendToPanel.imageToPixels("res/eventImages/Ben.jpg", False)
        return 0
    if event == "Lennard":
        UDPSender.stream_frames_udp("res/eventGifs/Lennard.gif", loop=False)
        return 1

    # check for dragons
    if event == "Air":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Air_dragon.gif", loop=False)
        return 1
    if event == "Chemtech":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Chemtech_dragon.gif", loop=False)
        return 1
    if event == "Fire":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Fire_dragon.gif", loop=False)
        return 1
    if event == "Hextech":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Hextech_dragon.gif", loop=False)
        return 1
    if event == "Earth":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Mountain_dragon.gif", loop=False)
        return 1
    if event == "Water":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Water_dragon.gif", loop=False)
        return 1
    if event == "Air_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Air_dragon_soul.gif", loop=False)
        return 1
    if event == "Chemtech_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Chemtech_dragon_soul.gif", loop=False)
        return 1
    if event == "Fire_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Fire_dragon_soul.gif", loop=False)
        return 1
    if event == "Hextech_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Hextech_dragon_soul.gif", loop=False)
        return 1
    if event == "Mountain_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Mountain_dragon_soul.gif", loop=False)
        return 1
    if event == "Water_soul":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Water_dragon_soul.gif", loop=False)
        return 1
    if event == "Elder":
        UDPSender.stream_frames_udp("res/eventGifs/Dragons/Elder_dragon.gif", loop=False)
        return 1

    # check for baron
    if event == "Baron":
        UDPSender.stream_frames_udp("res/eventGifs/Baron.gif", loop=False)
        return 1

    # check for minions spawn
    if event == "MinionsSpawning":
        if teamName == "ORDER":
            UDPSender.stream_frames_udp("res/eventGifs/Minion_blue.gif", loop=False)
        else:
            UDPSender.stream_frames_udp("res/eventGifs/Minion_red.gif", loop=False)
        return 1
    #if event == "GameEnd":
    #    UDPSender.stream_frames_udp("eventGifs/GameEnd.gif", loop=False)
    #    return 1

    return 3

if __name__ == '__main__':
    sendToPanel.imageToPixels("res/eventImages/Ben.jpg", False)
    time.sleep(1)
    UDPSender.stream_frames_udp("res/eventGifs/Double_kill.gif", loop=False)
    """currentPlayerName, teammates, teamName = liveClientDataApi.getCurrentPlayerNameAndTeammates()
    displayChampion(currentPlayerName)
    lastEventId = -1
    iterator = -1
    while True:
        if iterator == 2:
            displayChampion(currentPlayerName)
        lastEventId, event = liveClientDataApi.getEvents(lastEventId, currentPlayerName, teammates)
        iterator = checkForEvents(event, teamName)
        iterator += 1
        time.sleep(1)"""
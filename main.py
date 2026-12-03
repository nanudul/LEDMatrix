import time

import UDPSender
import liveClientDataApi
import sendToPanel


def displayChampion(currentPlayerName):
    currentChampion = liveClientDataApi.getCurrentChampion(currentPlayerName)
    currentSkin = liveClientDataApi.getSkinName(currentChampion)
    if currentSkin is not None:
        if "_" not in currentSkin:
            currentSkin = currentSkin + "_0"
        sendToPanel.imageToPixels("championIcons/" + currentSkin + ".jpg", True)


if __name__ == '__main__':
    #UDPSender.stream_frames_udp("eventGifs/Fabian.gif", loop=True)
    currentPlayerName = liveClientDataApi.getCurrentPlayerName()
    displayChampion(currentPlayerName)
    lastEventId = -1
    iterator = -1
    while True:
        if iterator == 2:
            displayChampion(currentPlayerName)
        lastEventId, event = liveClientDataApi.getEvents(lastEventId, currentPlayerName)
        if event == "ChampionKill":
            UDPSender.stream_frames_udp("eventGifs/Kill.gif", loop=False)
            iterator = 1
        if event.__contains__("Multikill"):
            multiScore = event.split("Multikill", 1)[1]
            print("multiscore: " + multiScore)
            sendToPanel.imageToPixels("eventImages/Multikill_" + str(multiScore) + ".png", False)
            iterator = 1
        if event == "Tim":
            sendToPanel.imageToPixels("eventImages/Tim.png", False)
            iterator = 0
        if event == "Fabian":
            UDPSender.stream_frames_udp("eventGifs/Fabian.gif", loop=False)
            iterator = 1
        if event == "Ben":
            sendToPanel.imageToPixels("eventImages/Ben.jpg", False)
            iterator = 0
        if event == "Lennard":
            UDPSender.stream_frames_udp("eventGifs/Lennard.gif", loop=False)
            iterator = 1
        if event == "Baron":
            UDPSender.stream_frames_udp("eventGifs/Baron.gif", loop=False)
            iterator = 1
        iterator += 1
        time.sleep(1)
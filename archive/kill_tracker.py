import numpy as np
import time
import mss.tools
import cv2
from datetime import datetime

import sendToPanel

sleep_time = 1 # How often to look for kills
screenshot = []
killScore_new = -1
killScore_old = -1
kill_scores_until_9 = np.load("kill_scores_until_9.npy") # Contains the numbers from 0-9 as means of the training data
single_digit = {"top": 7, "left": 1435, "width": 10, "height": 14} # Screen scope
double_digit = {"top": 7, "left": 1435, "width": 20, "height": 14}
champ_icon = {"top": 965, "left": 575, "width": 64, "height": 64}
screen_scopes = [single_digit, double_digit, champ_icon]
timestamp_old_kill = int(datetime.timestamp(datetime.now()))
timestamp_new_kill = int(datetime.timestamp(datetime.now()))
kill_streak = 0

def takeScreenshot(screen_scope):
    sct_img = 0
    with mss.mss() as sct:
        sct_img = sct.grab(screen_scopes[screen_scope])
    img_gray = cv2.cvtColor(np.array(sct_img), cv2.COLOR_BGR2GRAY) # Makes screenshot gray
    return img_gray.astype(int)


def newKillScore():
    screenshot = takeScreenshot(0)
    diff = []
    # Looks at the differences between new kill score and the array of kill scores
    for kill_score in kill_scores_until_9:
        diff.append(np.abs(screenshot - kill_score).mean())
    return diff.index(min(diff))

def recognizeChamp():
    champion_icon = takeScreenshot(2)
    diff = []
    # Looks at the differences between each of the champion icons
    for kill_score in kill_scores_until_9:
        diff.append(np.abs(screenshot - kill_score).mean())
    return diff.index(min(diff))

if __name__ == '__main__':
    while True:
        killScore_new = newKillScore()
        if killScore_new != killScore_old:
            timestamp_new_kill = int(datetime.timestamp(datetime.now()))
            killScore_old = killScore_new
            print("kills: " + str(killScore_new))
            #timestamp_old_kill = timestamp_new_kill
            sendToPanel.sendPixels(sendToPanel.image_to_pixels("numbers/" + str(killScore_new) + ".png"))
        else:


            sendToPanel.sendPixels(sendToPanel)
        time.sleep(sleep_time)
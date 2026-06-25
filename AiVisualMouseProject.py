import cv2
import numpy as np
import HandTrackingModule as htm
import time
import autopy
import pyautogui  # Added for scrolling feature

# Camera & Settings
wCam, hCam = 640, 480
frameR = 100  # Frame Reduction
smoothening = 7

pTime = 0
plocX, plocY = 0, 90
clocX, clocY = 0, 0

cap = cv2.VideoCapture(0)  # Change to 0 if camera not detected
cap.set(3, wCam)
cap.set(4, hCam)

detector = htm.HandDetector(maxHands=1)
wScr, hScr = autopy.screen.size()

while True:
    # 1. Find Hand Landmarks
    success, img = cap.read()
    img = detector.findHands(img)
    lmList, bbox = detector.findPosition(img)

    if lmList:  # ✅ Ensure hand is detected
        x1, y1 = lmList[8][1:]  # Index Finger
        x2, y2 = lmList[12][1:]  # Middle Finger
        
        # 2. Check which fingers are up
        fingers = detector.fingersUp()

        if len(fingers) >= 5:  # ✅ Ensure at least 5 fingers detected
            # 3. Moving Mode (Only Index Finger Up)
            if fingers[1] == 1 and fingers[2] == 0:
                x3 = np.interp(x1, (frameR, wCam - frameR), (0, wScr))
                y3 = np.interp(y1, (frameR, hCam - frameR), (0, hScr))

                clocX = plocX + (x3 - plocX) / smoothening
                clocY = plocY + (y3 - plocY) / smoothening

                autopy.mouse.move(wScr - clocX, clocY)
                cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)

                plocX, plocY = clocX, clocY

            # 4. Left Click Mode (Both Index & Middle Finger Up)
            if fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 0 and fingers[4] == 0:
                length, img, lineInfo = detector.findDistance(8, 12, img)
                if length < 40:
                    cv2.circle(img, (lineInfo[4], lineInfo[5]), 15, (0, 255, 0), cv2.FILLED)
                    autopy.mouse.click()

            # 5. Right Click Mode (Only Small Finger Up)
            if fingers == [0, 0, 0, 0, 1]:
                autopy.mouse.click(autopy.mouse.Button.RIGHT)
                print("Right Click")

            # 6. Scrolling Feature
            if all(fingers):
                pyautogui.scroll(10)  # Scroll Up when all fingers are up
                print("Scrolling Up")
            elif not any(fingers):
                pyautogui.scroll(-10)  # Scroll Down when hand is closed
                print("Scrolling Down")
    
    # 7. Display FPS
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime
    cv2.putText(img, str(int(fps)), (20, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)

    cv2.imshow("Image", img)
    if cv2.waitKey(1) & 0xFF == ord('x'):  # Press 'x' to exit
        break

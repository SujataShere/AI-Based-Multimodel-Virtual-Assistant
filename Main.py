import speech_recognition as sr
import pyttsx3
import webbrowser
import datetime
import os
import pyautogui
import cv2
import mediapipe as mp
import threading

# -------------------- INITIAL SETUP --------------------
recognizer = sr.Recognizer()
engine = pyttsx3.init()
engine.setProperty('rate', 170)

sleep_mode = False
gesture_running = False

# -------------------- SPEAK FUNCTION --------------------
def speak(text):
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

# -------------------- LISTEN FUNCTION --------------------
def listen():
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

    try:
        command = recognizer.recognize_google(audio).lower()
        print("You:", command)
        return command
    except:
        return ""

# -------------------- GESTURE RECOGNITION --------------------
def gesture_control():
    global gesture_running
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands()
    mp_draw = mp.solutions.drawing_utils

    cap = cv2.VideoCapture(0)
    gesture_running = True

    while gesture_running:
        success, img = cap.read()
        if not success:
            break

        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(imgRGB)

        if results.multi_hand_landmarks:
            for handLms in results.multi_hand_landmarks:
                mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

        cv2.imshow("Gesture Recognition", img)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

# -------------------- MAIN CONTROL FUNCTION --------------------
def assistant():
    global sleep_mode, gesture_running

    speak("Voice controller started.")

    while True:
        command = listen()

        if sleep_mode:
            if "wake up" in command:
                sleep_mode = False
                speak("I am awake now.")
            continue

        # Sleep Mode
        if "sleep" in command:
            sleep_mode = True
            speak("Going to sleep mode.")
        
        # Exit
        elif "exit" in command or "close application" in command:
            speak("Closing application. Goodbye!")
            break

        # Date & Time
        elif "time" in command:
            time = datetime.datetime.now().strftime("%H:%M:%S")
            speak(f"The time is {time}")

        elif "date" in command:
            date = datetime.datetime.now().strftime("%d %B %Y")
            speak(f"Today's date is {date}")

        # Google Search
        elif "search" in command:
            query = command.replace("search", "")
            speak(f"Searching for {query}")
            webbrowser.open(f"https://www.google.com/search?q={query}")

        # Location on Google Maps
        elif "location" in command:
            place = command.replace("location", "")
            speak(f"Finding location {place}")
            webbrowser.open(f"https://www.google.com/maps/place/{place}")

        # File Navigation
        elif "open downloads" in command:
            speak("Opening downloads folder")
            os.startfile("C:\\Users\\Public\\Downloads")

        elif "open documents" in command:
            speak("Opening documents folder")
            os.startfile("C:\\Users\\Public\\Documents")

        # Copy & Paste
        elif "copy" in command:
            pyautogui.hotkey('ctrl', 'c')
            speak("Copied")

        elif "paste" in command:
            pyautogui.hotkey('ctrl', 'v')
            speak("Pasted")

        # Launch Gesture Recognition
        elif "start gesture" in command:
            if not gesture_running:
                speak("Starting gesture recognition")
                threading.Thread(target=gesture_control).start()
            else:
                speak("Gesture already running")

        # Stop Gesture Recognition
        elif "stop gesture" in command:
            gesture_running = False
            speak("Stopping gesture recognition")

# -------------------- RUN PROGRAM --------------------
assistant()
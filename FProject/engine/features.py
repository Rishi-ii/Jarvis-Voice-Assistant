import os
import re
import struct
import subprocess
import time
import webbrowser
from playsound import playsound
import pyaudio


import eel
import pyautogui
import pywhatkit as kit
import pvporcupine


import sqlite3
from hugchat import hugchat


# Resolve the database path dynamically relative to the location of this script
db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "jarvis.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

#Playing assistant's sound

@eel.expose
def playAssistantSound():
    # Resolve the audio asset path dynamically relative to the location of this script
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    music_dir = os.path.join(parent_dir, "www", "assets", "audio", "start_sound.mp3")
    # Convert backslashes to forward slashes to prevent playsound MCI errors on Windows
    music_dir = music_dir.replace('\\', '/')
    playsound(music_dir)

def openCommand(query):
    from engine.command import speak
    from engine.config import ASSISTANT_NAME
    query = query.replace(ASSISTANT_NAME, "")
    query = query.replace("open", "")
    query.lower()

    app_name = query.strip()

    if app_name != "":

        try:
            cursor.execute(
                'SELECT path FROM sys_command WHERE name IN (?)', (app_name,))
            results = cursor.fetchall()

            if len(results) != 0:
                speak("Opening "+query)
                os.startfile(results[0][0])

            elif len(results) == 0: 
                cursor.execute(
                'SELECT url FROM web_command WHERE name IN (?)', (app_name,))
                results = cursor.fetchall()
                
                if len(results) != 0:
                    speak("Opening "+query)
                    webbrowser.open(results[0][0])

                else:
                    speak("Opening "+query)
                    try:
                        os.system('start '+query)
                    except:
                        speak("not found")
        except:
            speak("some thing went wrong")


def PlayYoutube(query):
    from engine.command import speak
    from engine.helper import extract_yt_term
    search_term = extract_yt_term(query)
    speak("Playing"+ search_term+"on YouTube")
    kit.playonyt(search_term)

def hotword():
    import speech_recognition as sr
    import pyautogui as autogui
    import time
    
    print("\n[Hotword Listener] Initializing keyless background wake-word listener...")
    r = sr.Recognizer()
    
    # Loop continuously listening for wake words
    while True:
        try:
            with sr.Microphone() as source:
                # Adjust for ambient noise briefly
                r.adjust_for_ambient_noise(source, duration=0.5)
                print("[Hotword Listener] Listening for wake word ('jarvis' or 'alexa')...")
                audio = r.listen(source, timeout=5, phrase_time_limit=2)
            
            # Recognize speech via Google's free API
            text = r.recognize_google(audio, language='en-in').lower()
            print(f"[Hotword Listener] Heard: '{text}'")
            
            if "jarvis" in text or "alexa" in text:
                print("--> Wake word detected!")
                
                # Press win+j shortcut to activate the UI
                autogui.keyDown("win")
                autogui.press("j")
                time.sleep(2)
                autogui.keyUp("win")
                
                # Wait 8 seconds to allow the main voice command receiver to finish capture without microphone conflict
                time.sleep(8)
                
        except sr.WaitTimeoutError:
            # Timeout, just loop back
            continue
        except Exception:
            # Suppress errors (like no speech heard) and keep listening
            continue

#find contacts
def findContact(query):
    from engine.command import speak
    from engine.config import ASSISTANT_NAME
    from engine.helper import remove_words
    
    words_to_remove = [ASSISTANT_NAME, 'make', 'a', 'to', 'phone', 'call', 'send', 'message', 'wahtsapp', 'video']
    query = remove_words(query, words_to_remove)

    try:
        query = query.strip().lower()
        cursor.execute("SELECT mobile_no FROM contacts WHERE LOWER(name) LIKE ? OR LOWER(name) LIKE ?", ('%' + query + '%', query + '%'))
        results = cursor.fetchall()
        print(results[0][0])
        mobile_number_str = str(results[0][0])
        
        if not mobile_number_str.startswith('+91'):
            mobile_number_str = '+91' + mobile_number_str

        return mobile_number_str, query
    except:
        speak('not exist in contacts')
        return 0, 0


def whatsApp(mobile_no, message, flag, name):
    from pipes import quote
    from engine.command import speak

    if flag == 'message':
        target_tab = 12
        jarvis_message = "message send successfully to "+name

    elif flag == 'call':
        target_tab = 7
        message = ''
        jarvis_message = "calling to "+name

    else:
        target_tab = 6
        message = ''
        jarvis_message = "staring video call with "+name

    # Encode the message for URL
    encoded_message = quote(message)

    # Construct the URL
    whatsapp_url = f"whatsapp://send?phone={mobile_no}&text={encoded_message}"

    # Construct the full command
    full_command = f'start "" "{whatsapp_url}"'

    # Open WhatsApp with the constructed URL using cmd.exe
    subprocess.run(full_command, shell=True)
    time.sleep(5)
    subprocess.run(full_command, shell=True)
    
    pyautogui.hotkey('ctrl', 'f')

    for i in range(1, target_tab):
        pyautogui.hotkey('tab')

    pyautogui.hotkey('enter')
    speak(jarvis_message)


# chat bot 
def chatBot(query):
    from engine.command import speak
    user_input = query.lower()
    try:
        from g4f.client import Client
        client = Client()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": user_input}],
        )
        answer = response.choices[0].message.content
        print(answer)
        speak(answer)
        return answer
    except Exception as e:
        print(f"ChatBot error: {e}")
        fallback_response = "I am sorry, my chat connection is temporarily unavailable. Please try again."
        speak(fallback_response)
        return fallback_response

#Android automation
def makeCall(name, mobileNo):
    from engine.command import speak
    mobileNo =mobileNo.replace(" ", "")
    speak("Calling "+name)
    command = 'adb shell am start -a android.intent.action.CALL -d tel:'+mobileNo
    os.system(command)

# to send message
def sendMessage(message, mobileNo, name):
    from engine.command import speak
    from engine.helper import replace_spaces_with_percent_s, goback, keyEvent, tapEvents, adbInput
    message = replace_spaces_with_percent_s(message)
    mobileNo = replace_spaces_with_percent_s(mobileNo)
    speak("sending message")
    goback(4)
    time.sleep(1)
    keyEvent(3)
    # open sms app
    tapEvents(230, 1492 )
    #start chat
    tapEvents(570, 1508)
    # search mobile no
    adbInput(mobileNo)
    #tap on name
    tapEvents(302, 340)
    # tap on input
    tapEvents(212, 1541)
    #message
    adbInput(message)
    #send
    tapEvents(666, 1007)
    speak("message send successfully to "+name)
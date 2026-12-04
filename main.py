import sys
import gtts
import pyaudiowpatch
sys.modules["pyaudio"] = pyaudiowpatch

from google import genai
import speech_recognition as sr
import webbrowser
import pyttsx3
import musiclibrary
import requests
from gtts import gTTS
import os
import pyglet
import time






recognizer = sr.Recognizer()
newsapi = "api_key_here"  # Replace with your actual NewsAPI key

def aiprocess(command):
    client = genai.Client(
        api_key="YOUR_API_KEY_HERE"
    )
    chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config={
            "system_instruction": "You are Jarvis, a helpful assistant."
        }
    )

    response = chat.send_message(command)

    return response.text

def speak_old(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()

def speak(text):
    print("Generating speech...", flush=True)

    tts = gTTS(text=text, lang="en")
    tts.save("temp.mp3")

    print("Playing speech...", flush=True)

    music = pyglet.media.load("temp.mp3", streaming=False)
    player = pyglet.media.Player()
    player.queue(music)
    player.play()

    while player.time < music.duration:
        time.sleep(0.1)

    player.delete()
    os.remove("temp.mp3")

    print("Speech finished!", flush=True)
    


def processcommand(c):
    if "open google" in c.lower():
        webbrowser.open("https://google.com")
    elif "open instagram" in c.lower():
        webbrowser.open("https://instagram.com")
    elif "open youtube" in c.lower():
        webbrowser.open("https://youtube.com")
    elif "open facebook" in c.lower():
        webbrowser.open("https://facebook.com")

    elif c.lower().startswith("play"):
        song = c.lower().split(" ")[1]
        link = musiclibrary.music[song]
        webbrowser.open(link)
    elif "news" in c.lower():
        r =requests.get(f"https://newsapi.org/v2/top-headlines?sources=techcrunch&apiKey={newsapi}")
        if r.status_code == 200:
            # parse the JSON response
            data = r.json()
            # exatract the articles from the response
            articles = data.get("articles", [])
        # print the titles of the articles
        for  article in articles:
            speak(article.get("title"))

    else:
      
        # let google ai handle the request
     answer = aiprocess(c)
    print(answer)
    speak(answer)

    pass


if __name__ == "__main__":
    print("Jarvice is starting...")
    speak("Initializing Jarvice....")
    print("Jarvice is ready to listen...")
    while True:
        # listen for the wake word "hello"
        r = sr.Recognizer()

        print("recognizing...")
        try:
            with sr.Microphone() as source:
                print("Listening...")
                audio = recognizer.listen(source , timeout = 2, phrase_time_limit = 1)
            word = recognizer.recognize_google(audio)
            if "hello" in word.lower():
                speak("Yes, I am listening...")
                #listen for the next command
                with sr.Microphone() as source:
                    print("Jarvice Active")
                    audio = r.listen(source )
                    command = r.recognize_google(audio)

                    processcommand(command)
        # except sr.WaitTimeoutError:
        #     continue
        # except sr.UnknownValueError:
        #     print("Didn't catch that, listening again...")
        except Exception as e:
            print(f"Error: {e}")
            # break


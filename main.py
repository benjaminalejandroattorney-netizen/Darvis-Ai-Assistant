import os

import eel

from Engine import brain, speech_to_text, text_to_speech

eel.init('www')


@eel.expose
def send_text_command(text):
    response = brain.process_command(text)
    text_to_speech.speak(response)
    return response


@eel.expose
def start_voice_capture():
    heard = speech_to_text.listen_once()
    if heard is None:
        return {"heard": None, "response": "Sorry, I didn't catch that."}
    response = brain.process_command(heard)
    text_to_speech.speak(response)
    return {"heard": heard, "response": response}


os.system('start chrome.exe --app="http://localhost:8000/index.html"')

eel.start('index.html', mode='chrome', host='localhost', block=True)

import pyttsx3
import threading
import queue

engine = pyttsx3.init()

voices = engine.getProperty("voices")

if len(voices) > 1:
    engine.setProperty("voice", voices[1].id)

engine.setProperty("rate", 150)
engine.setProperty("volume", 1.0)

speech_queue = queue.Queue()


def speech_worker():
    while True:
        text = speech_queue.get()
        print("Speeking",text)
        if text is None:
            break

        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print("Speech Error:", e)

        speech_queue.task_done()


thread = threading.Thread(target=speech_worker, daemon=True)
thread.start()


def speak(text):
    print("Queued:", text)
    speech_queue.put(text)


# def clear_queue():
#     while not speech_queue.empty():
#         try:
#             speech_queue.get_nowait()
#             speech_queue.task_done()
#         except queue.Empty:
#             break
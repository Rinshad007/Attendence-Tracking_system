import time

last_spoken = {}
SPEAK_DELAY = 5   # seconds

def can_speak(name):
    current_time = time.time()

    if name not in last_spoken:
        last_spoken[name] = current_time
        return True

    if current_time - last_spoken[name] >= SPEAK_DELAY:
        last_spoken[name] = current_time
        return True

    return False
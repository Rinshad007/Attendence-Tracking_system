import cv2
import os
import numpy as np
import face_recognition as fr
import requests
from threading import Thread
from time_speak import can_speak
from speech import speak
import time

path='Images'

my_list=os.listdir(path)

my_list

imgs=[]

classnames=[]
API_URL = "http://127.0.0.1:8000"

try:
    response = requests.get(
        f"{API_URL}/employees/",
        timeout=5
    )
    response.raise_for_status()

    employees = response.json()

except requests.RequestException as e:
    print("Unable to connect to Attendance API:", e)
    exit()



employee_ids = {}

for employee in employees:
    employee_ids[employee["name"].lower()] = employee["id"]

print(employee_ids)


print("Employee records loaded:", employee_ids)



for img in my_list:
    path1 = os.path.join(path, img)

    image_read = cv2.imread(path1)

    if image_read is None:
        print(f"Cannot read {path1}")
        continue

    imgs.append(image_read)
    classnames.append(os.path.splitext(img)[0])

print("Images found:", my_list)
print("Class names:", classnames)
print("Images loaded:", len(imgs))

def face_encoding(images,names):
    encode_list = []
    valid_names=[]

    for img,name in zip(images,names):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        face_locations = fr.face_locations(img_rgb)
        encodings = fr.face_encodings(img_rgb, face_locations)

        if encodings:
            encode_list.append(encodings[0])
            valid_names.append(name)
        else:
            print("Warning: No face found in an image.")

    return encode_list,valid_names



known_faces,classnames=face_encoding(imgs,classnames)

known_faces

print("Known faces:", len(known_faces))
print("Class names after encoding:", classnames)



print(classnames)
print(len(known_faces))



# -----------------------------
# Camera
# -----------------------------
cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)


last_unknown = False
unknown_start = None
UNKNOWN_DELAY = 2 
last_seen = {}

while True:

    success, img = cap.read()

    if not success:
        print("Unable to read camera.")
        break
    small_img=cv2.resize(img,(0,0),fx=0.25, fy=0.25)
    img_rgb = cv2.cvtColor(small_img, cv2.COLOR_BGR2RGB)

    face_locations = fr.face_locations(img_rgb)
    print("Faces detected:", len(face_locations))
    face_encodings = fr.face_encodings(img_rgb, face_locations)

    unknown_found = False

    for enc_face, face_loc in zip(face_encodings, face_locations):

        y1,x2,y2,x1=face_loc

        y1*=4
        x2*=4 
        y2*=4
        x1*=4

        matches = fr.compare_faces(
            known_faces,
            enc_face,
            tolerance=0.55
        )

        face_distance = fr.face_distance(
            known_faces,
            enc_face
        )
        if len(face_distance)==0:
            continue
        match_index = np.argmin(face_distance)

        print("Matches:", matches)
        print("Match index:", match_index)

        if matches[match_index] and face_distance[match_index]<0.55:

            name = classnames[match_index]
            

            
            color = (0,255,0)
            message = name
            

            if name not in last_seen or time.time() - last_seen[name] > 5:

                last_seen[name] = time.time()

                employee_id = employee_ids.get(name.lower())

                if employee_id is None:
                    print(f"Employee ID not found for {name}")
                    continue

                try:
                    response = requests.post(
                        f"{API_URL}/attendance/check-in",
                        json={"employee_id": employee_id},
                        timeout=5
                    )

                    if response.status_code == 200:

                        message = f"Attendance Marked : {name}"
                        color = (0, 255, 0)

                        if can_speak(name):
                            speak(f"Good morning {name}. Your attendance has been marked successfully.")

                    elif response.status_code == 409:

                        message = f"Already Marked : {name}"
                        color = (0, 255, 255)

                        if can_speak(name):
                            speak(f"Welcome back {name}. Your attendance has already been marked.")

                    else:

                        message = "Attendance Error"
                        color = (0, 0, 255)

                except requests.exceptions.RequestException as e:

                    print(e)
                    message = "API Connection Error"
                    color = (0, 0, 255)
                                

                last_unknown = False
                unknown_start=None

        else:

            unknown_found = True

            message = "Unknown Face"
            color = (0, 0, 255)

        cv2.rectangle(
            img,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        cv2.putText(
            img,
            message,
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            color,
            2
        )

    if unknown_found:

        if unknown_start is None:
            unknown_start = time.time()

        elif time.time() - unknown_start >= UNKNOWN_DELAY:

            if can_speak("unknown"):
                    speak("Unknown person detected.")
            

            unknown_start = time.time()

    else:
        unknown_start = None

    cv2.imshow("Attendance System", img)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):
        break
    

cap.release()
cv2.destroyAllWindows()
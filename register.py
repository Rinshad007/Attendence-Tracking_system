import cv2
import os
import face_recognition as fr

# ----------------------------
# Create Images folder if needed
# ----------------------------
IMAGE_PATH = "Images"
os.makedirs(IMAGE_PATH, exist_ok=True)

# ----------------------------
# Get person's name
# ----------------------------
name = input("Enter person's name: ").strip()

if not name:
    print("Name cannot be empty.")
    exit()

filename = os.path.join(IMAGE_PATH, f"{name}.jpg")

# ----------------------------
# Open Camera
# ----------------------------
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Unable to open camera.")
    exit()

print("\nPress 'S' to capture the face.")
print("Press 'Q' to cancel.\n")

while True:

    success, frame = cap.read()

    if not success:
        print("Unable to read camera.")
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    faces = fr.face_locations(rgb)

    # Draw rectangle around detected face
    for top, right, bottom, left in faces:
        cv2.rectangle(frame,
                      (left, top),
                      (right, bottom),
                      (0, 255, 0),
                      2)

    cv2.putText(frame,
                "Press S to Save",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2)

    cv2.imshow("Register Face", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):
        print("Cancelled.")
        break

    elif key == ord('s'):

        if len(faces) == 0:
            print("No face detected.")
            continue

        if len(faces) > 1:
            print("Multiple faces detected. Please stand alone.")
            continue

        cv2.imwrite(filename, frame)

        print(f"\n{name} registered successfully.")
        print(f"Saved as: {filename}")

        break

cap.release()
cv2.destroyAllWindows()
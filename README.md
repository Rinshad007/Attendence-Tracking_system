# Face recognition attendance project

A small learning project that runs on your own computer. Register an employee's face, recognize them using a webcam, and save one attendance entry per day. The React pages show employees and attendance history. The app opens directly to the dashboard; there is no login setup.

## How face recognition works

1. **Registration:** capture a photo containing exactly one face.
2. **Encoding:** `face_recognition` converts that face into 128 numbers using its pretrained model. You are using an existing model, not training a new one.
3. **Detection:** find faces in each webcam frame.
4. **Comparison:** compare each live encoding with the registered encodings. A smaller distance means a closer match. This project uses a threshold of `0.55`.
5. **Attendance:** the browser sends a camera snapshot to FastAPI, which matches a registered face and saves attendance for that employee's ID. The database allows one check-in per employee per day. The optional webcam script uses the same matching functions.

Read `load_known_faces()`, `find_employee()`, and `main()` in `attendence.py` in that order. Employee IDs keep records separate even when two employees share a name. Matching accuracy still depends on lighting, camera quality, and the reference photo.

## Start the project (Windows PowerShell)

Run all Python commands from the project folder. Keep the backend and frontend in separate terminals. You can mark attendance directly from the dashboard.

### 1. Install dependencies

The existing `.venv` already contains the face recognition packages. To install the declared dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm --prefix frontend install
```

All JavaScript dependencies, including React, Axios, and Tailwind, are installed inside `frontend`. Only run the frontend install shown above; the root package provides shortcut commands (`npm run dev`, `npm run build`, and `npm run lint`). On a new computer, create the Python environment with `python -m venv .venv` first. The `face-recognition` package depends on `dlib`, which may require C++ build tools on Windows.

Keep your PostgreSQL server running. The existing `.env` supplies `DATABASE_URL`. For a new setup, use this format with your own database and credentials:

```dotenv
DATABASE_URL=postgresql+psycopg2://USERNAME:PASSWORD@localhost:5432/DATABASE_NAME
```

The database must already exist; the app creates its tables at startup. Do not commit `.env`.

### 2. Start the backend

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 3. Start the frontend in another terminal

```powershell
npm --prefix frontend run dev -- --host localhost --port 5173 --strictPort
```

Open http://localhost:5173. Go to **Employees**, enter a name, and click **Register face**. Focus the camera window and press **S** to save or **Q** to cancel. It uses this computer's webcam. Registration closes automatically after two minutes if no photo is saved.

Alternatively, with the backend running, use `.\.venv\Scripts\python.exe register.py` for command-line registration. This saves both the photo and the employee record through the same API.

### 4. Mark attendance from the dashboard

1. Close the registration camera window.
2. On **Overview** or **Attendance**, click **Mark attendance**.
3. Choose **Check in** or **Check out**.
4. Click **Enable camera** and allow camera access in the browser.
5. Show one registered face, then click **Capture & mark**.

The app compares your face with the saved employee photos. A successful match saves attendance and refreshes the dashboard. Unknown faces and duplicate check-ins show a message without adding another record. The camera snapshot is used for matching; it is not saved as a new employee photo.

### Optional: use the standalone webcam script

Close the registration camera first, then run:

```powershell
.\.venv\Scripts\python.exe attendence.py
```

Show a registered face. The script saves a check-in and displays the result. An unknown face does not mark attendance. Press **Q** to stop. Restart this script after registering another employee so it loads their new photo.

### 5. View attendance

Open **Attendance** to search by employee or filter by date. Open **History** for all saved records. The dashboard shows today's totals and the last seven days of check-ins. Use **Refresh** for records created by the standalone webcam script; browser captures refresh the current page automatically.

For optional face-based check-out, stop the check-in camera and run:

```powershell
.\.venv\Scripts\python.exe attendence.py --check-out
```

Check-out requires a check-in on the same calendar day. Dates and times use this computer's local time. This simple version does not handle overnight shifts.

## Basic checks

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
npm --prefix frontend run lint
npm --prefix frontend run build
```

The Python tests use an in-memory database and mocked camera frames. They do not access your real database, open your camera, or change employee photos.

## If something goes wrong

- **Camera won't open:** close any other program or script using it. Run registration and attendance one at a time.
- **No usable faces:** register an employee through the app. A photo copied into `Images` alone does not create an employee record.
- **No face match:** use a clear, well-lit reference photo and face the camera.
- **Could not load records:** check the backend terminal and PostgreSQL connection.
- **Employee cannot be deleted:** employees with attendance history are kept so the saved records stay intact.

This is a local learning project. It does not include login, deployment, or a check to distinguish a real person from a displayed photo.

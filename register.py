"""Optional command-line registration using the same API as the web page."""
import requests


def main():
    name = input("Employee name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return
    print("In the camera window, press S to save one face or Q to cancel.")
    try:
        response = requests.post(
            "http://127.0.0.1:8000/employees/register-face",
            json={"name": name}, timeout=150,
        )
        data = response.json()
        print(data.get("message") or data.get("detail") or "Registration failed.")
    except (requests.RequestException, ValueError):
        print("Cannot reach the API. Start the backend and try again.")


if __name__ == "__main__":
    main()

# FIDO2 Biometric Authentication Demo

## Overview
This is a Python Flask application demonstrating passwordless authentication using the **FIDO2/WebAuthn** standard. 

It allows users to register and log in using **biometrics** (Fingerprint, FaceID, or Windows Hello) instead of passwords. The project automatically sets up a secure tunnel using **Ngrok** to expose the local server to the internet, making it easy to test biometric features on mobile devices via a generated **QR Code**.

## Features
* **Biometric Registration:** Securely register a new user using the device's authenticator (TouchID, FaceID, Android Biometrics).
* **Passwordless Login:** Authenticate users using cryptographic signatures instead of passwords.
* **Auto-Ngrok Tunneling:** Automatically exposes the local Flask server to a public HTTPS URL (required for WebAuthn on mobile).
* **QR Code Pairing:** Generates a QR code in the terminal for instant mobile access.
* **Simple Dashboard:** A clean UI to visualize successful login status.

## Tech Stack
* **Backend:** Python, Flask
* **Security:** `webauthn` library (FIDO2 server-side validation)
* **Connectivity:** `pyngrok` (secure tunneling)
* **Utilities:** `qrcode` (terminal output)
* **Frontend:** HTML, CSS, `@simplewebauthn/browser`

## Prerequisites
* Python 3.8 or higher
* An Ngrok account (optional, but recommended for stability)

## Installation

1. **Clone the repository:**
   ```bash
   git clone [repository-url]
   cd [project-folder-name]
   ```

2. **Create a virtual environment:**
   * Windows:
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```
   * macOS/Linux:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the application:**
    ```bash
    python app.py
    ```
2. **Scan the QR Code:**
   * The application will start and automatically generate a **QR Code** in your terminal.
   * Scan this code with your smartphone (ensure your phone is connected to the internet).3. **Test Biometrics:**
   * On your phone, click **"Register new account"** to create a passkey.
   * Then click **"Login"** to test the login.

## Important notes
   * **Data Persistence:** This demo uses an **in-memory database** (`users_db`). All registered users and credentials will be lost when you restart the application.
   * **Ngrok:** The app creates a public tunnel. Be aware that anyone with the link can access the login page while the script is running.

## License

This project is licensed under the MIT License.

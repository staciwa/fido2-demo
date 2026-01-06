import sys
import os
import io

# Biblioteki Flask i WebAuthn
from flask import Flask, session, request, jsonify, render_template
from webauthn import (
    generate_registration_options,
    verify_registration_response,
    generate_authentication_options,
    verify_authentication_response,
)
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria,
    UserVerificationRequirement,
)
from webauthn.helpers import options_to_json

# Biblioteki do automatyzacji (Ngrok + QR)
from pyngrok import ngrok, conf
import qrcode

app = Flask(__name__)
app.secret_key = os.urandom(32)

# Zmienne globalne (zostaną nadpisane przez ngrok)
RP_ID = "localhost"
RP_NAME = "FIDO Student Project"
ORIGIN = "http://localhost:5000"

users_db = {}

@app.route('/')
def index():
    return render_template('index.html')

# --- REJESTRACJA ---
@app.route('/register/begin', methods=['POST'])
def register_begin():
    username = request.json.get('username')
    if username not in users_db:
        users_db[username] = {
            "id": os.urandom(32),
            "credentials": []
        }
    user = users_db[username]
    
    options = generate_registration_options(
        rp_id=RP_ID,
        rp_name=RP_NAME,
        user_id=user["id"],
        user_name=username,
        authenticator_selection=AuthenticatorSelectionCriteria(
            user_verification=UserVerificationRequirement.PREFERRED
        )
    )
    session['current_challenge'] = options.challenge
    return options_to_json(options)

@app.route('/register/complete', methods=['POST'])
def register_complete():
    username = request.json.get('username')
    response_data = request.json.get('data')
    try:
        import json
        credential_dict = json.loads(response_data)
        
        verification = verify_registration_response(
            credential=credential_dict,
            expected_challenge=session['current_challenge'],
            expected_origin=ORIGIN,
            expected_rp_id=RP_ID,
        )
        
        users_db[username]['credentials'].append(verification)
        return jsonify({"status": "ok", "message": "Zarejestrowano pomyślnie!"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

# --- LOGOWANIE ---
@app.route('/login/begin', methods=['POST'])
def login_begin():
    username = request.json.get('username')
    if username not in users_db or not users_db[username]['credentials']:
        return jsonify({"status": "error", "message": "Użytkownik nieznany"}), 400

    options = generate_authentication_options(
        rp_id=RP_ID,
        user_verification=UserVerificationRequirement.PREFERRED,
    )
    session['current_challenge'] = options.challenge
    return options_to_json(options)

@app.route('/login/complete', methods=['POST'])
def login_complete():
    username = request.json.get('username')
    response_data = request.json.get('data')
    user = users_db.get(username)
    try:
        import json
        credential_dict = json.loads(response_data)

        verification = verify_authentication_response(
            credential=credential_dict,
            expected_challenge=session['current_challenge'],
            expected_origin=ORIGIN,
            expected_rp_id=RP_ID,
            credential_public_key=user['credentials'][0].credential_public_key,
            credential_current_sign_count=user['credentials'][0].sign_count
        )
        
        user['credentials'][0].sign_count = verification.new_sign_count
        return jsonify({"status": "ok", "message": f"Witaj, {username}! Zalogowano biometrią."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

# --- START APLIKACJI ---
if __name__ == '__main__':
    # Opcjonalnie: ustaw token ngrok tutaj, jeśli nie zrobiłeś tego w terminalu
    # conf.get_default().auth_token = "TWOJ_TOKEN"

    # 1. Uruchom tunel Ngrok
    try:
        # Wyłączamy monitorowanie ngrok w konsoli, żeby nie psuło nam QR kodu
        conf.get_default().monitor_thread = False 
        public_url = ngrok.connect(5000).public_url
    except Exception as e:
        print(f"Błąd uruchamiania ngrok: {e}")
        sys.exit(1)

    # 2. Skonfiguruj FIDO pod nowy adres
    RP_ID = public_url.replace("https://", "")
    ORIGIN = public_url

    # 3. Wygeneruj i wyświetl QR w konsoli
    qr = qrcode.QRCode()
    qr.add_data(public_url)
    qr.make(fit=True)

    print("\n" * 2)
    print("="*60)
    print(f"PROJEKT FIDO - GOTOWY DO PREZENTACJI")
    print(f"Adres: {public_url}")
    print("-" * 60)
    print("ZESKANUJ PONIŻSZY KOD TELEFONEM ABY OTWORZYĆ APLIKACJĘ:")
    print("-" * 60)
    
    # Wyświetlamy kod w konsoli (invert=True dla lepszej czytelności na ciemnych tłach)
    qr.print_ascii(invert=True)
    print("="*60)
    print("\n" * 1)

    # 4. Start serwera Flask
    # use_reloader=False jest kluczowe, żeby nie restartować tunelu przy każdej zmianie pliku
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)

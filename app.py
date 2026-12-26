import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN", "")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID", "")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "my_secret_123")


def send_whatsapp_message(to_number, message_text):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "text",
        "text": {"body": message_text},
    }
    response = requests.post(url, headers=headers, json=payload)
    print("Sent:", response.status_code, response.text)


@app.route("/webhook", methods=["GET"])
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Verification failed", 403


@app.route("/webhook", methods=["POST"])
def receive_message():
    data = request.get_json() or {}
    try:
        entry = data["entry"][0]["changes"][0]["value"]
        if "messages" in entry:
            message = entry["messages"][0]
            sender_number = message["from"]

            if message.get("type") == "text":
                text_body = message["text"]["body"].lower().strip()

                if any(k in text_body for k in ["hi", "hello", "ආයුබෝවන්"]):
                    reply = "ආයුබෝවන්! මිල ගණන් සඳහා 'price' සහ ඕඩර් සඳහා 'order' එවන්න."
                elif any(k in text_body for k in ["price", "මිල"]):
                    reply = "මිල විස්තර:\n• Item 1 - රු. 1,500\n• Item 2 - රු. 2,500"
                elif "order" in text_body:
                    reply = "ඕඩර් එකට: නම, ලිපිනය, දුරකථන අංකය එවන්න."
                else:
                    reply = "පණිවිඩය ලැබුණා! ඉක්මනින්ම ප්‍රතිචාර දක්වන්නම්."

                send_whatsapp_message(sender_number, reply)
    except Exception as e:
        print("Error:", e)

    return jsonify({"status": "ok"}), 200

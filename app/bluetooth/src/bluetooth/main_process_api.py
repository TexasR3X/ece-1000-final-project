from datetime import datetime
import json

def send_stdout_message(message_type: str, message_data: str | None = None):
    json_message = {
        "messageType": message_type,
        "messageData": message_data
    }

    json_message_str = json.dumps(json_message)

    print(json_message_str, flush=True)

    log_message("[STDOUT]: " + json_message_str)

def log_message(message: str):
    # Log the message to a log file
    with open("bluetooth.log", "a") as file:
        time = datetime.now().strftime("%H:%M:%S")

        file.write(f"\n[{time}]\n{message}\n")

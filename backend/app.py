from flask import Flask, request, jsonify

app = Flask(__name__)

SUPPORTED_REQUEST_TYPES = ["create_booking", "cancel_booking"]

def check_valid(ticket_data):
    request_type = ticket_data.get("request_type", "")
    if request_type not in SUPPORTED_REQUEST_TYPES:
        return {
            "status": "unsupported",
            "message": f"Request type '{request_type}' is not supported. Supported types: {', '.join(SUPPORTED_REQUEST_TYPES)}",
            "missing_fields": [],
        }

    required_fields = {
        "create_booking": ["unit_code", "beneficiary_national_id_number"],
        "cancel_booking": [
            "booking_id",
        ],
    }
    req_input = ticket_data.get("input", "")
    missing = [f for f in required_fields[request_type] if not req_input.get(f)]
    if missing:
        return {
            "status": "missing_input",
            "message": f"Missing required fields: {', '.join(missing)}",
            "missing_fields": missing
        }

    return {
        "status": "success",
        "message": "Request processed successfully",
        "missing_fields": [],
    }


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/process", methods=["POST"])
def process():
    ticket_data = request.get_json(silent=True) or {}
    ticket_key = ticket_data.pop("ticket_key", "UNKNOWN")

    result = check_valid(ticket_data)
    result["ticket_key"] = ticket_key
    return jsonify(result), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

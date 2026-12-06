from flask import Flask, jsonify, render_template, request
import ipaddress
import requests

app = Flask(__name__)

IPIFY_TIMEOUT = 5
IPWHO_TIMEOUT = 8


def json_error(message, status=400):
    return jsonify({"success": False, "error": message}), status


def fetch_ip(url):
    response = requests.get(url, timeout=IPIFY_TIMEOUT)
    response.raise_for_status()
    data = response.json()
    address = data.get("ip")
    if not address:
        raise ValueError("IP address not returned by API")
    ipaddress.ip_address(address)
    return address


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/check-ip", methods=["GET"])
def check_ip():
    result = {"success": True, "ipv4": None, "ipv6": None}
    errors = []

    try:
        result["ipv4"] = fetch_ip("https://api.ipify.org?format=json")
    except Exception:
        errors.append("IPv4")

    try:
        result["ipv6"] = fetch_ip("https://api6.ipify.org?format=json")
    except requests.RequestException:
        errors.append("IPv6")
    except Exception:
        errors.append("IPv6")

    if errors:
        result["success"] = False
        result["error"] = "Unable to retrieve " + " and ".join(errors)

    return jsonify(result), 200


@app.route("/api/lookup-ip", methods=["POST"])
def lookup_ip():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return json_error("Request body must be JSON.")

    ip_value = str(body.get("ip", "")).strip()
    if not ip_value:
        return json_error("IP address is required.")

    try:
        parsed = ipaddress.ip_address(ip_value)
    except ValueError:
        return json_error("Invalid IP address.")

    if not parsed.is_global:
        return json_error("Private or non-global IP addresses are not allowed.")

    try:
        response = requests.get(
            f"https://ipwho.is/{ip_value}",
            timeout=IPWHO_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
    except requests.Timeout:
        return json_error("Lookup API timed out.", 504)
    except requests.RequestException:
        return json_error("Unable to reach the lookup API.", 502)

    if not data.get("success", False):
        message = data.get("message", "Lookup failed.")
        return json_error(message, 502)

    connection = data.get("connection") or {}
    result = {
        "success": True,
        "ip": data.get("ip"),
        "type": data.get("type"),
        "country": data.get("country"),
        "region": data.get("region"),
        "city": data.get("city"),
        "isp": connection.get("isp"),
        "organization": connection.get("org") or data.get("organization"),
        "asn": connection.get("asn"),
    }
    return jsonify(result)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "NetDev IP Public Checker"})


if __name__ == "__main__":
    app.run(debug=True)

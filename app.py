from flask import Flask, jsonify, render_template, request
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import ipaddress
import json

app = Flask(__name__)

IP_ENDPOINTS = {
    "ipv4": ("https://api.ipify.org?format=json", 4),
    "ipv6": ("https://api6.ipify.org?format=json", 6),
}
IP_LOOKUP_ENDPOINT = "https://ipwho.is/{}"


def fetch_public_ip(url, expected_version, timeout=8):
    """Ambil alamat IP publik dari ipify dan validasi versinya."""
    request = Request(
        url,
        headers={"User-Agent": "NetDev-IP-Public-Checker/1.0"}
    )
    with urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))

    address = payload.get("ip")
    if not address:
        raise ValueError("Respons API tidak berisi alamat IP.")

    parsed = ipaddress.ip_address(address)
    if parsed.version != expected_version:
        raise ValueError(
            f"API mengembalikan IPv{parsed.version}, bukan IPv{expected_version}."
        )
    return str(parsed)


def check_one_ip(url, expected_version):
    try:
        address = fetch_public_ip(url, expected_version)
        return {
            "status": "available",
            "address": address,
            "message": "Alamat IP berhasil ditemukan."
        }
    except Exception as exc:
        return {
            "status": "unavailable",
            "address": None,
            "message": (
                "Tidak tersedia pada jaringan ini atau layanan API sedang "
                f"tidak dapat diakses. Detail: {exc}"
            )
        }


def lookup_public_ip_details(ip_text, timeout=10):
    """Cari informasi geolokasi dan jaringan untuk satu IP publik."""
    try:
        parsed_ip = ipaddress.ip_address(ip_text.strip())
    except ValueError as exc:
        raise ValueError("Format alamat IP tidak valid. Masukkan IPv4 atau IPv6.") from exc

    if not parsed_ip.is_global:
        raise ValueError("Masukkan alamat IP publik, bukan IP privat atau alamat khusus.")

    normalized_ip = str(parsed_ip)
    url = IP_LOOKUP_ENDPOINT.format(normalized_ip)
    api_request = Request(
        url,
        headers={"User-Agent": "NetDev-IP-Public-Checker/1.0"}
    )

    try:
        with urlopen(api_request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise RuntimeError(f"Layanan lookup mengembalikan HTTP {exc.code}.") from exc
    except URLError as exc:
        raise RuntimeError("Tidak dapat terhubung ke layanan lookup. Periksa koneksi internet.") from exc
    except TimeoutError as exc:
        raise RuntimeError("Permintaan lookup melewati batas waktu. Coba lagi.") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("Layanan lookup mengirim respons yang tidak dapat dibaca.") from exc

    if not payload.get("success"):
        message = payload.get("message") or "Alamat IP tidak dapat ditemukan oleh layanan lookup."
        raise RuntimeError(message)

    connection = payload.get("connection") or {}
    version = payload.get("type") or f"IPv{parsed_ip.version}"
    asn_value = connection.get("asn")
    asn = "Tidak tersedia" if asn_value in (None, "") else str(asn_value)
    if asn != "Tidak tersedia" and not asn.upper().startswith("AS"):
        asn = f"AS{asn}"

    return {
        "ip": payload.get("ip") or normalized_ip,
        "version": version,
        "country": payload.get("country") or "Tidak tersedia",
        "region": payload.get("region") or "Tidak tersedia",
        "city": payload.get("city") or "Tidak tersedia",
        "isp": connection.get("isp") or "Tidak tersedia",
        "organization": connection.get("org") or "Tidak tersedia",
        "asn": asn,
        "provider": "ipwho.is",
        "location_note": "Lokasi berdasarkan IP bersifat perkiraan dan tidak menunjukkan alamat rumah atau posisi perangkat secara tepat."
    }


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/check-ip")
def check_ip():
    results = {
        "ipv4": check_one_ip(*IP_ENDPOINTS["ipv4"]),
        "ipv6": check_one_ip(*IP_ENDPOINTS["ipv6"]),
    }
    return jsonify({
        "application": "NetDev IP Public Checker",
        "provider": "ipify",
        "results": results
    })


@app.post("/api/lookup-ip")
def lookup_ip():
    body = request.get_json(silent=True) or {}
    ip_text = body.get("ip", "")
    if not isinstance(ip_text, str) or not ip_text.strip():
        return jsonify({"success": False, "message": "Masukkan alamat IP yang ingin diperiksa."}), 400

    try:
        details = lookup_public_ip_details(ip_text)
        return jsonify({"success": True, "result": details})
    except ValueError as exc:
        return jsonify({"success": False, "message": str(exc)}), 400
    except RuntimeError as exc:
        return jsonify({"success": False, "message": str(exc)}), 502


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

# NetDev IP Public Checker V2 — sesuai Laporan Activity 3

Repository GitHub kelompok: https://github.com/revaldo24trk-coder/ip-public-checker


Versi web ini diselaraskan dengan Laporan Project Activity 3 — Social Coding (DEVASC 4.9.4).

Fitur yang tercakup:
1. My Public IP: pemeriksaan IPv4 dan IPv6 publik menggunakan REST API ipify.
2. IP Address Lookup: pencarian alamat IP publik IPv4/IPv6 menggunakan REST API ipwho.is.
3. Informasi lookup: versi IP, negara, region, perkiraan kota, ISP, organisasi, dan ASN.
4. Validasi alamat IP, penolakan IP privat/non-global, serta penanganan kegagalan API.
5. Antarmuka web responsif berbasis Flask, HTML, CSS, dan JavaScript.

# NetDev IP Public Checker — Web Application

Aplikasi web untuk memeriksa alamat IP publik perangkat dan melakukan pencarian informasi IP IPv4/IPv6 menggunakan Python Flask dan REST API.

## Fitur
- Memeriksa IPv4 melalui `https://api.ipify.org?format=json`.
- Memeriksa IPv6 melalui `https://api6.ipify.org?format=json`.
- IP Address Lookup: memasukkan alamat IP publik IPv4 atau IPv6.
- Menampilkan negara, kota perkiraan, wilayah, ISP, organisasi, ASN, dan versi IP.
- Validasi format IP dan penolakan alamat privat/non-global.
- Menangani kondisi API atau koneksi yang tidak tersedia.
- Menyalin alamat IP pada bagian My Public IP.
- Endpoint pemeriksaan kesehatan `/health`.

## REST API yang digunakan
1. **ipify** untuk mengetahui IP publik pengguna.
2. **ipwho.is** untuk informasi geolokasi dan jaringan IP. Endpoint lookup menggunakan HTTPS dan tidak memerlukan API key untuk layanan gratis. Batas pemakaian dan ketentuan penyedia dapat berubah; periksa dokumentasi resminya sebelum penggunaan produksi.

Catatan: lokasi kota dari IP merupakan perkiraan berdasarkan data jaringan. Informasi tersebut tidak menunjukkan alamat rumah atau posisi perangkat secara tepat. IPv6 hanya akan tersedia jika jaringan dan layanan mendukungnya.

## Persyaratan
- Python 3.9 atau lebih baru.
- Koneksi internet untuk mengakses REST API.

## Menjalankan di Windows
1. Ekstrak ZIP.
2. Buka folder hasil ekstraksi.
3. Klik address bar File Explorer, ketik `cmd`, lalu tekan Enter.
4. (Disarankan) buat virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

5. Instal dependensi:

```bash
python -m pip install -r requirements.txt
```

6. Jalankan aplikasi:

```bash
python app.py
```

7. Buka browser ke `http://127.0.0.1:5000`.
8. Tekan **Cek IP Saya** untuk melihat IP perangkat atau masukkan `8.8.8.8` pada bagian **IP Address Lookup**.

## Menjalankan pengujian

```bash
python -m unittest -v
```

## Endpoint internal aplikasi
- `GET /` — halaman web.
- `GET /api/check-ip` — mengambil IPv4 dan IPv6 pengguna.
- `POST /api/lookup-ip` — mencari informasi IP. Contoh body JSON: `{"ip":"8.8.8.8"}`.
- `GET /health` — pemeriksaan status aplikasi.

## Deploy ke Render
1. Buat repositori baru di GitHub dan unggah seluruh isi folder proyek.
2. Masuk ke Render, pilih **New > Web Service**, lalu hubungkan repositori.
3. Build Command: `pip install -r requirements.txt`.
4. Start Command: `gunicorn app:app`.
5. Jalankan deploy dan buka URL yang diberikan Render.

Pengaturan dan ketersediaan paket hosting mengikuti kebijakan Render yang berlaku. URL publik baru tersedia setelah proses deploy berhasil.

## Alur IP Address Lookup
Browser -> `POST /api/lookup-ip` pada Flask -> validasi alamat menggunakan modul `ipaddress` -> Flask mengirim GET HTTPS ke `https://ipwho.is/{ip}` -> Flask merapikan respons JSON -> browser menampilkan negara, kota, ISP, organisasi, ASN, dan versi IP.

## Struktur folder

```text
NetDev_IP_Public_Checker_Web/
├── app.py
├── test_app.py
├── requirements.txt
├── Procfile
├── runtime.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    └── style.css
```

## Keamanan dan batasan
- Validasi IP dilakukan di sisi server sebelum API dipanggil.
- Alamat privat, loopback, dan alamat non-global ditolak pada fitur lookup.
- Tidak menyimpan alamat IP yang diperiksa ke database.
- Jangan memasukkan password atau token pribadi ke repositori publik.
- Data lokasi IP bersifat perkiraan dan dapat berbeda dari lokasi fisik pengguna.

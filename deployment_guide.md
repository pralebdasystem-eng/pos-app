# Panduan Deployment: Render + MongoDB Atlas

Aplikasi POS kamu sekarang sudah siap untuk di-online-kan!
Karena menggunakan database, prosesnya ada 2 tahap utama:
1.  **Database:** Setup MongoDB Atlas (Tempat simpan data).
2.  **Aplikasi:** Setup Render.com (Tempat jalanin aplikasi Python).

---

## Tahap 1: Setup Database (MongoDB Atlas)

1.  Buka [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas/register) dan **Daftar (Sign Up)** gratis.
2.  Pilih **Shared (Free)** cluster. Pilih region terdekat (misal: Singapore) lalu klik **Create Cluster**.
3.  **Buat User Database:**
    *   Ingat Username dan Password yang kamu buat di sini! (Misal: User: `admin`, Pass: `admin123`).
    *   Klik **Create Database User**.
4.  **Network Access:**
    *   Pilih **Network Access** di menu kiri.
    *   Klik **Add IP Address**.
    *   Pilih **Allow Access From Anywhere** (`0.0.0.0/0`).
    *   Klik **Confirm**.
5.  **Ambil "Connection String":**
    *   Klik **Database** di menu kiri, lalu klik tombol **Connect** pada clustermu.
    *   Pilih **Drivers**.
    *   Copy link yang muncul. Bentuknya seperti ini:
        `mongodb+srv://admin:<password>@cluster0.mongodb.net/?retryWrites=true&w=majority`
    *   **Simpan link ini!** Ganti `<password>` dengan password yang kamu buat tadi.

---

## Tahap 2: Upload Kode ke GitHub (Opsional tapi Mudah)

Render paling mudah mengambil kode dari GitHub.
1.  Buat repository baru di GitHub.
2.  Upload semua file project kamu ke sana.

*(Jika tidak terbiasa dengan Git/GitHub, kamu bisa lanjut ke langkah Render dan menyambungkannya dengan akun GitHub kamu).*

---

## Tahap 3: Setup Web Server (Render.com)

1.  Buka [render.com](https://render.com) dan Daftar (Sign Up) pakai akun GitHub/Google.
2.  Klik **New +** lalu pilih **Web Service**.
3.  Sambungkan ke repository GitHub kamu (atau upload manual jika opsi tersedia).
4.  **Setting:**
    *   **Name:** (Bebas, misal `pos-app-coffe`)
    *   **Region:** Singapore
    *   **Runtime:** **Python 3**
    *   **Build Command:** `pip install -r requirements.txt`
    *   **Start Command:** `gunicorn run:app`
5.  **Environment Variables (PENTING!):**
    Scroll ke bawah cari "Environment Variables", tambahkan:
    *   **Key:** `MONGO_URI`
    *   **Value:** (Paste link dari MongoDB Atlas tadi di sini)
    *   **Key:** `SECRET_KEY`
    *   **Value:** (Isi bebas acak, misal `kunci_rahasia_12345`)
6.  Klik **Create Web Service**.

Render akan mulai memproses. Tunggu 2-5 menit. Kalau berhasil, akan muncul tulisan **"Live"** dan kamu dapat link website (misal: `https://pos-app-coffe.onrender.com`).

---

## Selamat! 🎉
Aplikasi kamu sekarang online. Siapapun bisa membukanya dari HP atau laptop mana saja.

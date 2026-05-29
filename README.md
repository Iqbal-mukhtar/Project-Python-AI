# Simulated Strategy-Based Task Scheduling and Resource Limitation System

Sistem simulasi penjadwalan tugas (task scheduling) dan pembatasan kuota sumber daya harian pengguna yang dibangun dengan arsitektur pemrograman berorientasi objek (OOP) modular dan pemrograman asinkron (`asyncio`) di Python.

Proyek ini telah direfaktor dari versi prosedural awal menjadi kode standar industri dengan penekanan pada aspek **Keamanan (Security)**, **Skalabilitas (Scalability)**, dan **Ketahanan terhadap Race Conditions (Concurrency Safety)**.

---

## 🚀 Fitur Utama

1. **Modular & OOP Design**: Pembagian modul yang jelas antara Manajemen Pengguna (`models.py`), Strategi Aksi (`strategies.py`), Eksekutor (`executor.py`), dan Penjadwal (`scheduler.py`).
2. **Asynchronous Concurrency**: Menggunakan pustaka `asyncio` bawaan Python. Tugas-tugas yang berjalan di waktu yang sama akan dieksekusi secara konkuren tanpa saling memblokir (cocok untuk operasi I/O intensif seperti sinkronisasi dan pencadangan data).
3. **Pessimistic Quota Reservation**: Melindungi kuota harian pengguna dari masalah *race condition* selama eksekusi konkuren. Kuota dipesan terlebih dahulu sebelum tugas mulai berjalan dan dikembalikan jika tugas gagal.
4. **Security Path Sandboxing**: Membatasi jangkauan aksi file (seperti penghapusan atau sinkronisasi) hanya pada direktori `./sandbox/`. Setiap upaya manipulasi file di luar direktori aman akan langsung dicegah dengan log peringatan keamanan (*Security Alert*).
5. **Structured Logging**: Menggunakan pustaka `logging` Python dengan format log terstandarisasi untuk memudahkan pelacakan status keberhasilan, kegagalan, pembatasan kuota, dan peringatan keamanan.

---

## 📂 Struktur Direktori

```text
Project Python/
├── models.py          # Definisi kelas data User dan Task
├── strategies.py      # Implementasi OOP Strategy Pattern untuk tipe aksi (Sync, Backup, Delete)
├── executor.py        # Logika validasi kuota, sandboxing path, dan pemicu strategi
├── scheduler.py       # Penjadwal waktu asinkron
├── main.py            # Skrip demonstrasi & simulasi pengujian utama
├── .gitignore         # Daftar file/folder yang diabaikan oleh Git
└── README.md          # Dokumentasi proyek (file ini)
```

---

## 🛠️ Persyaratan Sistem

* **Python 3.8 ke atas**
* Tidak memerlukan pustaka pihak ketiga (*no external dependencies*). Semua menggunakan pustaka standar Python (`asyncio`, `logging`, `os`, `datetime`, `abc`, `dataclasses`).

---

## 💻 Cara Menjalankan & Menguji Proyek

### 1. Masuk ke Direktori Proyek
Buka Terminal / Command Prompt / PowerShell Anda, lalu jalankan:
```powershell
cd "d:\Project Python"
```

### 2. Jalankan Simulasi
Jalankan file utama `main.py` menggunakan Python interpreter Anda:
```powershell
python main.py
```

*Jika muncul pesan error "Python was not found" karena shortcut Windows Apps, gunakan path absolut Python Anda, contoh:*
```powershell
& "C:\Users\USER\AppData\Local\Android\Sdk\ndk\29.0.14033849\toolchains\llvm\prebuilt\windows-x86_64\python3\python.exe" main.py
```

---

## 📊 Memahami Log Hasil Uji Coba

Ketika Anda menjalankan `main.py`, sistem akan memicu simulasi tugas konkuren pada pukul **`12:00`**. Berikut skenario yang diuji secara otomatis:

* **Bob (Kuota: 5)**: Memiliki 2 tugas valid (`sync` dan `backup`). Keduanya akan berjalan secara konkuren.
* **Alice (Kuota: 2)**: Memiliki 3 tugas dijadwalkan secara bersamaan. Tugas ke-1 dan ke-2 berhasil dijalankan, sedangkan tugas ke-3 secara otomatis diblokir dengan peringatan `Quota Exceeded`.
* **Uji Keamanan (Bob)**: Bob mencoba menjalankan tugas `delete` dengan target path `D:\unauthorized_file.txt` (di luar folder sandbox). Sistem mendeteksi ini dan mengeluarkan peringatan `Security Alert` serta mengabaikan tugas tersebut.

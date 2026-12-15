# Pengelola Kontak

Aplikasi CLI pengelola kontak berbahasa Indonesia, dibuat dengan Python.
Simpan nama, nomor HP, email, grup, dan catatan — semua tersimpan rapi
di file `kontak.json` di folder yang sama.

## Cara menjalankan

```bash
python kontak.py tambah
python kontak.py daftar
python kontak.py cari budi
python kontak.py statistik
```

Tidak butuh dependensi apa pun, cukup Python 3.8+.

## Perintah

| Perintah | Fungsi |
| --- | --- |
| `tambah` | Tambah kontak baru (nama, nomor HP, email, grup, catatan) |
| `daftar` | Tampilkan semua kontak |
| `cari <kata>` | Cari kontak berdasarkan nama, nomor, atau email |
| `edit` | Ubah data kontak (tekan Enter untuk mempertahankan nilai lama) |
| `hapus` | Hapus kontak (dengan konfirmasi) |
| `statistik` | Tampilkan jumlah kontak per grup |
| `ekspor` | Ekspor semua kontak ke file CSV |

## Opsi

```bash
# Hanya tampilkan kontak dari satu grup
python kontak.py daftar --grup keluarga

# Urutkan daftar berdasarkan nama
python kontak.py daftar --urut nama

# Ekspor ke nama file lain
python kontak.py ekspor --file kontak-saya.csv
```

Grup yang tersedia: `keluarga`, `teman`, `kerja`, `lainnya`.

## Validasi

- Nomor HP harus 8–15 digit, boleh diawali `+` (contoh: `081234567890`).
- Email dicek formatnya kalau diisi (boleh kosong).
- Kalau nama atau nomor sudah ada, muncul peringatan duplikat sebelum
  kontak disimpan.

## Contoh sesi

```
$ python kontak.py tambah
Nama: Budi Santoso
Nomor HP: 081234567890
Email (boleh kosong): budi@example.com
Grup: keluarga, teman, kerja, lainnya
Grup [teman]:
Catatan (boleh kosong): Teman kuliah
Kontak 'Budi Santoso' berhasil ditambahkan.

$ python kontak.py daftar
=== DAFTAR KONTAK (1 kontak) ===
 No  Nama                   Nomor HP         Email                      Grup      Catatan
----------------------------------------------------------------------------------------------------
  1  Budi Santoso           081234567890     budi@example.com           teman     Teman kuliah

$ python kontak.py statistik
=== STATISTIK KONTAK ===
Total kontak : 1
  keluarga : 0
  teman    : 1
  kerja    : 0
  lainnya  : 0
Tanpa email : 0
```

## Penyimpanan data

Semua kontak disimpan di `kontak.json` (format JSON, mudah dibaca dan
dicadangkan). File ini sengaja tidak ikut masuk ke repo — lihat
`.gitignore`.

## Versi Android

Pengelola Kontak juga tersedia sebagai aplikasi Android. Unduh APK dari [GitHub Releases](https://github.com/indonlol123/pengelola-kontak/releases/latest), lalu pasang berkas `pengelola-kontak-v1.0.0.apk`. Kode sumber Android dan cara build ulang ada di folder [`android/`](android/).

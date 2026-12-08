#!/usr/bin/env python3
"""Pengelola Kontak — CLI sederhana berbahasa Indonesia.

Menyimpan kontak (nama, nomor HP, email, grup, catatan) ke file JSON.
Tidak butuh dependensi apa pun, cukup Python 3.8+ (stdlib saja).

Perintah:
    tambah    Tambah kontak baru
    daftar    Tampilkan semua kontak (bisa difilter per grup)
    cari      Cari kontak berdasarkan nama / nomor / email
    edit      Ubah data kontak
    hapus     Hapus kontak
    statistik Tampilkan jumlah kontak per grup
    ekspor    Ekspor semua kontak ke file CSV
"""

import argparse
import csv
import json
import os
import re
import sys

FILE_DATA = "kontak.json"
GRUP = ["keluarga", "teman", "kerja", "lainnya"]

# ---------------------------------------------------------------- utilitas

def muat():
    """Baca daftar kontak dari file JSON; kembalikan list kosong kalau belum ada."""
    if not os.path.exists(FILE_DATA):
        return []
    try:
        with open(FILE_DATA, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        print(f"Peringatan: file {FILE_DATA} rusak, mulai dari daftar kosong.")
        return []


def simpan(kontak):
    with open(FILE_DATA, "w", encoding="utf-8") as f:
        json.dump(kontak, f, ensure_ascii=False, indent=2)


def id_baru(kontak):
    return max((k["id"] for k in kontak), default=0) + 1


def valid_nomor(nomor):
    """Nomor HP boleh diawali +, lalu 8-15 digit (spasi/dash diabaikan)."""
    bersih = re.sub(r"[\s\-]", "", nomor)
    return re.fullmatch(r"\+?\d{8,15}", bersih) is not None


def valid_email(email):
    if not email:
        return True
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None


def tampilkan(kontak, judul="DAFTAR KONTAK"):
    if not kontak:
        print("Belum ada kontak.")
        return
    print(f"\n=== {judul} ({len(kontak)} kontak) ===")
    print(f"{'No':>3}  {'Nama':<22} {'Nomor HP':<16} {'Email':<26} {'Grup':<9} Catatan")
    print("-" * 100)
    for i, k in enumerate(kontak, 1):
        print(
            f"{i:>3}  {k['nama']:<22} {k['nomor']:<16} "
            f"{k.get('email', ''):<26} {k.get('grup', ''):<9} {k.get('catatan', '')}"
        )
    print()


def pilih_kontak(kontak, nomor_urut):
    """Ambil kontak berdasarkan nomor urut tampilan (1-based)."""
    if not 1 <= nomor_urut <= len(kontak):
        print(f"Nomor {nomor_urut} tidak ada (kontak 1-{len(kontak)}).")
        return None
    return kontak[nomor_urut - 1]


def minta(teks, wajib=False, nilai_lama=None):
    """Minta input; kalau nilai_lama diberikan, Enter kosong = pakai nilai lama."""
    suffix = f" [{nilai_lama}]" if nilai_lama else ""
    while True:
        jawaban = input(f"{teks}{suffix}: ").strip()
        if jawaban:
            return jawaban
        if nilai_lama is not None:
            return nilai_lama
        if not wajib:
            return ""
        print("  Wajib diisi, coba lagi.")


# ---------------------------------------------------------------- perintah

def cmd_tambah(args):
    kontak = muat()
    nama = minta("Nama", wajib=True)
    while True:
        nomor = minta("Nomor HP", wajib=True)
        if valid_nomor(nomor):
            break
        print("  Nomor tidak valid. Contoh: 081234567890 atau +6281234567890.")
    email = minta("Email (boleh kosong)")
    while not valid_email(email):
        print("  Format email tidak valid.")
        email = minta("Email (boleh kosong)")
    print(f"Grup: {', '.join(GRUP)}")
    grup = minta("Grup", nilai_lama="teman").lower()
    if grup not in GRUP:
        print(f"  Grup tidak dikenal, dipakai 'lainnya'.")
        grup = "lainnya"
    catatan = minta("Catatan (boleh kosong)")

    duplikat = [k for k in kontak
                if k["nama"].lower() == nama.lower() or k["nomor"] == nomor]
    if duplikat:
        print(f"Peringatan: sudah ada kontak mirip: {duplikat[0]['nama']} ({duplikat[0]['nomor']}).")
        if input("Tetap tambah? (y/n): ").strip().lower() != "y":
            print("Dibatalkan.")
            return

    kontak.append({
        "id": id_baru(kontak),
        "nama": nama,
        "nomor": nomor,
        "email": email,
        "grup": grup,
        "catatan": catatan,
    })
    simpan(kontak)
    print(f"Kontak '{nama}' berhasil ditambahkan.")


def cmd_daftar(args):
    kontak = muat()
    if args.grup:
        kontak = [k for k in kontak if k.get("grup") == args.grup]
        if not kontak:
            print(f"Tidak ada kontak di grup '{args.grup}'.")
            return
    if args.urut == "nama":
        kontak = sorted(kontak, key=lambda k: k["nama"].lower())
    tampilkan(kontak)


def cmd_cari(args):
    kontak = muat()
    kata = args.kata.lower()
    hasil = [k for k in kontak
             if kata in k["nama"].lower()
             or kata in k["nomor"]
             or kata in k.get("email", "").lower()]
    if not hasil:
        print(f"Tidak ada kontak yang cocok dengan '{args.kata}'.")
        return
    tampilkan(hasil, judul=f"HASIL PENCARIAN '{args.kata}'")


def cmd_edit(args):
    kontak = muat()
    if not kontak:
        print("Belum ada kontak.")
        return
    tampilkan(kontak)
    try:
        nomor_urut = int(input("Nomor kontak yang diubah: ").strip())
    except ValueError:
        print("Nomor harus angka.")
        return
    k = pilih_kontak(kontak, nomor_urut)
    if k is None:
        return
    print("Tekan Enter untuk mempertahankan nilai lama.")
    k["nama"] = minta("Nama", wajib=True, nilai_lama=k["nama"])
    while True:
        nomor = minta("Nomor HP", wajib=True, nilai_lama=k["nomor"])
        if valid_nomor(nomor):
            break
        print("  Nomor tidak valid.")
    k["nomor"] = nomor
    email = minta("Email", nilai_lama=k.get("email", ""))
    while not valid_email(email):
        print("  Format email tidak valid.")
        email = minta("Email", nilai_lama=k.get("email", ""))
    k["email"] = email
    print(f"Grup: {', '.join(GRUP)}")
    grup = minta("Grup", nilai_lama=k.get("grup", "lainnya")).lower()
    k["grup"] = grup if grup in GRUP else "lainnya"
    k["catatan"] = minta("Catatan", nilai_lama=k.get("catatan", ""))
    simpan(kontak)
    print(f"Kontak '{k['nama']}' berhasil diubah.")


def cmd_hapus(args):
    kontak = muat()
    if not kontak:
        print("Belum ada kontak.")
        return
    tampilkan(kontak)
    try:
        nomor_urut = int(input("Nomor kontak yang dihapus: ").strip())
    except ValueError:
        print("Nomor harus angka.")
        return
    k = pilih_kontak(kontak, nomor_urut)
    if k is None:
        return
    konfirmasi = input(f"Hapus '{k['nama']}' ({k['nomor']})? (y/n): ").strip().lower()
    if konfirmasi != "y":
        print("Dibatalkan.")
        return
    kontak.remove(k)
    simpan(kontak)
    print(f"Kontak '{k['nama']}' berhasil dihapus.")


def cmd_statistik(args):
    kontak = muat()
    print(f"\n=== STATISTIK KONTAK ===")
    print(f"Total kontak : {len(kontak)}")
    for grup in GRUP:
        jumlah = sum(1 for k in kontak if k.get("grup") == grup)
        print(f"  {grup:<9}: {jumlah}")
    tanpa_email = sum(1 for k in kontak if not k.get("email"))
    print(f"Tanpa email : {tanpa_email}")
    print()


def cmd_ekspor(args):
    kontak = muat()
    if not kontak:
        print("Belum ada kontak untuk diekspor.")
        return
    with open(args.file, "w", encoding="utf-8", newline="") as f:
        tulis = csv.writer(f)
        tulis.writerow(["Nama", "Nomor HP", "Email", "Grup", "Catatan"])
        for k in kontak:
            tulis.writerow([k["nama"], k["nomor"], k.get("email", ""),
                            k.get("grup", ""), k.get("catatan", "")])
    print(f"{len(kontak)} kontak diekspor ke {args.file}.")


# ---------------------------------------------------------------- main

def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="kontak.py",
        description="Pengelola kontak sederhana berbahasa Indonesia (data tersimpan di kontak.json).",
    )
    sub = parser.add_subparsers(dest="perintah", required=True)

    sub.add_parser("tambah", help="Tambah kontak baru").set_defaults(func=cmd_tambah)

    p_daftar = sub.add_parser("daftar", help="Tampilkan semua kontak")
    p_daftar.add_argument("--grup", choices=GRUP, help="Filter berdasarkan grup")
    p_daftar.add_argument("--urut", choices=["nama", "tambah"], default="tambah",
                          help="Urutkan berdasarkan nama atau urutan tambah")
    p_daftar.set_defaults(func=cmd_daftar)

    p_cari = sub.add_parser("cari", help="Cari kontak berdasarkan nama / nomor / email")
    p_cari.add_argument("kata", help="Kata kunci pencarian")
    p_cari.set_defaults(func=cmd_cari)

    sub.add_parser("edit", help="Ubah data kontak").set_defaults(func=cmd_edit)
    sub.add_parser("hapus", help="Hapus kontak").set_defaults(func=cmd_hapus)
    sub.add_parser("statistik", help="Tampilkan jumlah kontak per grup").set_defaults(func=cmd_statistik)

    p_ekspor = sub.add_parser("ekspor", help="Ekspor kontak ke file CSV")
    p_ekspor.add_argument("--file", default="kontak.csv", help="Nama file CSV (default: kontak.csv)")
    p_ekspor.set_defaults(func=cmd_ekspor)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()

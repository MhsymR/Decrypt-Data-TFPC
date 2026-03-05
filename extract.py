"""
==================================================
SCRIPT 1: EKSTRAK DIALOG KE XLSX
==================================================
Cara pakai:
1. Taruh script ini di folder yang SAMA dengan file .json.js
   Contoh: D:\1HGAME\...\data\dec\
2. Jalankan: python 1_EKSTRAK_KE_XLSX.py
3. Akan membuat file: DIALOG_TRANSLATE.xlsx
4. Upload ke Google Sheets, isi kolom TERJEMAHAN
5. Download kembali sebagai .xlsx
6. Jalankan script 2 untuk memasukkan terjemahan
==================================================
"""

import os
import json
import re
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

# ── Instalasi otomatis openpyxl jika belum ada ──
try:
    import openpyxl
except ImportError:
    print("Menginstall openpyxl...")
    os.system("pip install openpyxl")
    import openpyxl

from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

# ── Konfigurasi ──
FOLDER = os.path.dirname(os.path.abspath(__file__))  # Folder tempat script ini
OUTPUT_FILE = os.path.join(FOLDER, "DIALOG_TRANSLATE.xlsx")

# File yang DIABAIKAN (bukan dialog)
SKIP_FILES = {
    "SCRIPTS.js", "ENGINE.js", "SUMMARIES.json.js",
    "RESOURCES.json.js", "SUMMARIES.json.js"
}

def extract_text_from_file(filepath):
    """Ekstrak semua defaultText dari satu file json.js"""
    results = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Hapus prefix GS.dataCache
        content = re.sub(r'^GS\.dataCache\[.*?\]\s*=\s*', '', content.strip())

        data = json.loads(content)

        # Cari semua ShowMessage secara rekursif
        find_messages(data, results, os.path.basename(filepath))

    except Exception as e:
        print(f"  ⚠ Lewati {os.path.basename(filepath)}: {e}")

    return results

def find_messages(obj, results, filename, uid=""):
    """Rekursif cari semua gs.ShowMessage dan defaultText-nya"""
    if isinstance(obj, dict):
        # Cek apakah ini ShowMessage command
        if obj.get("id") == "gs.ShowMessage":
            params = obj.get("params", {})
            message = params.get("message", {})
            text = message.get("defaultText", "")
            obj_uid = obj.get("uid", "")
            if text and text.strip():
                voice = ""
                v = params.get("voice")
                if v:
                    voice = f"{v.get('folderPath','')}/{v.get('name','')}"
                results.append({
                    "file": filename,
                    "uid": obj_uid,
                    "teks_asli": text,
                    "terjemahan": "",
                    "voice": voice
                })
        else:
            for v in obj.values():
                find_messages(v, results, filename, uid)

    elif isinstance(obj, list):
        for item in obj:
            find_messages(item, results, filename, uid)

def buat_xlsx(semua_dialog):
    """Buat file XLSX yang rapi untuk diterjemahkan"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Dialog Game"

    # ── Style ──
    header_fill = PatternFill("solid", fgColor="2E4057")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    alt_fill    = PatternFill("solid", fgColor="F0F4F8")
    green_fill  = PatternFill("solid", fgColor="E8F5E9")
    border      = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'),  bottom=Side(style='thin')
    )
    wrap = Alignment(wrap_text=True, vertical="top")

    # ── Header ──
    headers = ["NO", "FILE", "UID", "TEKS ASLI (Jepang/Inggris)", "TERJEMAHAN (Indonesia)", "VOICE"]
    col_widths = [5, 30, 36, 50, 50, 25]

    for col, (h, w) in enumerate(zip(headers, col_widths), 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border
        ws.column_dimensions[cell.column_letter].width = w

    ws.row_dimensions[1].height = 25
    ws.freeze_panes = "A2"  # Freeze header

    # ── Data ──
    for i, d in enumerate(semua_dialog, 1):
        row = i + 1
        values = [i, d["file"], d["uid"], d["teks_asli"], d["terjemahan"], d["voice"]]
        fill = alt_fill if i % 2 == 0 else None

        for col, val in enumerate(values, 1):
            cell = ws.cell(row=row, column=col, value=val)
            cell.border = border
            cell.alignment = wrap
            if fill:
                cell.fill = fill

        ws.row_dimensions[row].height = 40

    # ── Info sheet ──
    ws2 = wb.create_sheet("PETUNJUK")
    petunjuk = [
        ["PETUNJUK PENGGUNAAN"],
        [""],
        ["1. Buka sheet 'Dialog Game'"],
        ["2. Kolom D = Teks asli game (JANGAN diedit!)"],
        ["3. Kolom E = TERJEMAHAN — isi di sini dengan terjemahan Indonesia"],
        ["4. Kolom F = Voice file (info saja, jangan diedit)"],
        ["5. Setelah selesai terjemahkan, simpan file ini"],
        ["6. Jalankan script: 2_IMPORT_TERJEMAHAN.py"],
        [""],
        ["TIPS GOOGLE SHEETS:"],
        ["- Upload file ini ke Google Sheets"],
        ["- Di kolom E, gunakan formula: =GOOGLETRANSLATE(D2,\"ja\",\"id\")"],
        ["- Atau terjemahkan manual untuk hasil lebih baik"],
        ["- Setelah selesai, Download As > .xlsx"],
    ]
    for row_data in petunjuk:
        ws2.append(row_data)
    ws2["A1"].font = Font(bold=True, size=14)
    ws2.column_dimensions["A"].width = 70

    wb.save(OUTPUT_FILE)
    print(f"\n✅ File berhasil dibuat: {OUTPUT_FILE}")

# ══════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════
print("=" * 55)
print("  EKSTRAK DIALOG GAME → XLSX")
print("=" * 55)
print(f"📂 Folder: {FOLDER}\n")

semua_dialog = []
file_list = sorted([
    f for f in os.listdir(FOLDER)
    if f.endswith('.json.js') and f not in SKIP_FILES
])

print(f"🔍 Menemukan {len(file_list)} file json.js...\n")

for fname in file_list:
    fpath = os.path.join(FOLDER, fname)
    hasil = extract_text_from_file(fpath)
    if hasil:
        print(f"  ✅ {fname}: {len(hasil)} dialog")
        semua_dialog.extend(hasil)
    else:
        print(f"  ⬜ {fname}: (tidak ada dialog)")

print(f"\n📊 Total dialog ditemukan: {len(semua_dialog)}")
print("📝 Membuat file XLSX...")

buat_xlsx(semua_dialog)

print(f"\n🎉 SELESAI!")
print(f"📁 Buka file: DIALOG_TRANSLATE.xlsx")
print(f"💡 Isi kolom TERJEMAHAN, lalu jalankan script 2")
print("=" * 55)

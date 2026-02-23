#!/system/bin/sh

# Tunggu sampai booting Android benar-benar selesai (UI sudah muncul)
until [ "$(getprop sys.boot_completed)" = "1" ]; do
    sleep 2
done

# Beri jeda tambahan 5 detik agar driver gamepad dan memori siap
sleep 2

# --- LOGIKA PINTAR (SMART DETECTOR) ---
PRO_SCRIPT="/data/adb/gpad2mouse_pro_v6_2.py"
FREE_SCRIPT="/data/adb/gpad2mouse_free.py"

if [ -f "$PRO_SCRIPT" ]; then
    # Jika file versi PRO ditemukan, jalankan versi PRO
    nohup python3 "$PRO_SCRIPT" > /dev/null 2>&1 &
elif [ -f "$FREE_SCRIPT" ]; then
    # Jika file PRO tidak ada, tapi file FREE ditemukan, jalankan versi FREE
    nohup python3 "$FREE_SCRIPT" > /dev/null 2>&1 &
else
    # Jika kedua file tidak ada, jangan lakukan apa-apa (keluar)
    exit 0
fi
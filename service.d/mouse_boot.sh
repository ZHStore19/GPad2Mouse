#!/system/bin/sh
# Tunggu boot selesai
until [ "$(getprop sys.boot_completed)" = "1" ]; do sleep 3; done
sleep 5

# Konfigurasi Path
STAGING_DIR="/sdcard/GPad2Mouse"
BASE_DIR="/data/adb/gpad2mouse"

# 1. INITIALIZE: Buat folder jika belum ada
if [ ! -d "$BASE_DIR" ]; then
    mkdir -p "$BASE_DIR"
fi

# 2. DEPLOY: Salin file dari Download/SDCard jika ada file baru (Optional)
# Jika Chief ingin mempermudah user, suruh taruh file di /sdcard/GPad2Mouse
if [ -d "$STAGING_DIR" ]; then
    cp -n $STAGING_DIR/* $BASE_DIR/ 2>/dev/null # -n artinya jangan timpa yang sudah ada
fi

# 3. SELECT & RUN: Cari versi PRO tertinggi, jika tidak ada cari versi FREE tertinggi
LATEST_PRO=$(ls $BASE_DIR/gpad2mouse_pro_v*.py 2>/dev/null | sort | tail -n 1)
LATEST_FREE=$(ls $BASE_DIR/gpad2mouse_free_v*.py 2>/dev/null | sort | tail -n 1)

if [ -n "$LATEST_PRO" ]; then
    nohup python3 "$LATEST_PRO" > /dev/null 2>&1 &
elif [ -n "$LATEST_FREE" ]; then
    nohup python3 "$LATEST_FREE" > /dev/null 2>&1 &
fi
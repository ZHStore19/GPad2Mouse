#!/system/bin/sh

until [ "$(getprop sys.boot_completed)" = "1" ]; do sleep 3; done
sleep 5

BASE_DIR="/data/adb/gpad2mouse"
STAGING_DIR="/sdcard/GPad2Mouse"
SECRET_KEY="# ZHSTORE_SECURE_AUTH_KEY_2026"

if [ ! -d "$BASE_DIR" ]; then
    mkdir -p "$BASE_DIR"
fi

if [ -d "$STAGING_DIR" ]; then
    cp -n $STAGING_DIR/* $BASE_DIR/ 2>/dev/null
fi

LATEST_PRO=$(ls $BASE_DIR/gpad2mouse_pro_v*.py 2>/dev/null | sort | tail -n 1)
LATEST_FREE=$(ls $BASE_DIR/gpad2mouse_free_v*.py 2>/dev/null | sort | tail -n 1)

VALIDATE_AND_RUN() {
    local TARGET_FILE=$1
    if head -n 5 "$TARGET_FILE" | grep -q "$SECRET_KEY"; then
        echo "Authentication Success: Running $TARGET_FILE"
        nohup python3 "$TARGET_FILE" > /dev/null 2>&1 &
    else
        echo "SECURITY ALERT: Unauthorized script blocked -> $TARGET_FILE"
    fi
}

if [ -n "$LATEST_PRO" ]; then
    VALIDATE_AND_RUN "$LATEST_PRO"
elif [ -n "$LATEST_FREE" ]; then
    VALIDATE_AND_RUN "$LATEST_FREE"
fi
import os, sys, struct, json, time

# Architecture Detection (32-bit vs 64-bit)
IS_64BIT = sys.maxsize > 2**32
EV_FMT = 'llHHi' if IS_64BIT else 'IIHHi'
EV_SIZE = 24 if IS_64BIT else 16

CONFIG_PATH = '/data/adb/gpad2mouse/config.json'
EV_KEY, EV_ABS = 1, 3

print("==================================================")
print("      GPad2Mouse Universal Configurator v2.0      ")
print("==================================================")
print("[!] Make sure the Gamepad is CONNECTED.")
time.sleep(1)

# 1. SCAN AND SELECT DEVICE
devices =[]
print("\nSearching for input devices...")
for i in range(20):
    sys_path = f"/sys/class/input/event{i}/device"
    if os.path.exists(sys_path + "/name"):
        try:
            with open(sys_path + "/name", 'r') as f: 
                name = f.read().strip()
            devices.append((i, name))
        except: pass

if not devices:
    print("[-] No device. Check connection or Root access (su).")
    sys.exit()

print("\nAvailable devices:")
for idx, (ev_num, name) in enumerate(devices):
    print(f"[{idx}] event{ev_num} - {name}")

try:
    choice = int(input("\nSelect your gamepad number [0, 1, 2...]: "))
    if choice < 0 or choice >= len(devices): raise ValueError
except:
    print("[-] Invalid selection. Exit.")
    sys.exit()

selected_ev = f"/dev/input/event{devices[choice][0]}"
selected_name = devices[choice][1]
sys_path = f"/sys/class/input/event{devices[choice][0]}/device"

# GET VID PID
try:
    with open(sys_path + "/id/vendor", 'r') as f: vid = f.read().strip()
    with open(sys_path + "/id/product", 'r') as f: pid = f.read().strip()
    vid_pid = f"{vid}:{pid}"
except:
    vid_pid = "custom_gamepad"

print(f"\n[+] Terpilih: {selected_ev} (VID:PID = {vid_pid})")
profile_name = input(f"Enter a profile name (Press ENTER to use '{selected_name}'): ").strip()
if not profile_name: profile_name = selected_name

# 2. CAPTURE LOGIC (Bisa mendeteksi EV_KEY atau EV_ABS)
def wait_for_input(prompt_msg, expected_types):
    print(f"\n>> {prompt_msg}")
    time.sleep(0.5) # Anti-bounce
    with open(selected_ev, 'rb') as f:
        while True:
            data = f.read(EV_SIZE)
            if not data: continue
            unpacked = struct.unpack(EV_FMT, data)
            type, code, value = unpacked[2], unpacked[3], unpacked[4]
            
            # Jika menangkap Tombol Biasa
            if EV_KEY in expected_types and type == EV_KEY and value == 1:
                print(f"[RECORDED] Tipe: KEY | Code: {code}")
                return code, None
            
            # Jika menangkap Analog / Trigger
            if EV_ABS in expected_types and type == EV_ABS:
                # Filter noise kecil. Deteksi perubahan signifikan.
                if abs(value) > 80 and abs(value - 32768) > 200 and abs(value - 128) > 50:
                    # Menentukan CENTER Otomatis
                    if value > 16000: center = 32768  # 16-bit standar (Bluetooth)
                    elif value > 80 and value < 300: center = 128 # 8-bit legacy (X3 mode jadul)
                    else: center = 0 # Wired / STB mode
                    
                    print(f"   [RECORDED] Tipe: ABS | Code: {code} | Center: {center}")
                    return code, center

print("\n--- BUTTON MAPPING ---")
print("Press and release the requested button.")

cfg = {"name": profile_name}

# MAP BUTTONS (Hanya butuh EV_KEY)
cfg['BTN_A'], _ = wait_for_input("Press 'A' (Down Action Button/Cross)...", [EV_KEY])
cfg['BTN_B'], _ = wait_for_input("Press 'B' (Right Action Button/Circle)...", [EV_KEY])
cfg['BTN_X'], _ = wait_for_input("Press 'X' (Left Action Button/Square)...", [EV_KEY])
cfg['BTN_Y'], _ = wait_for_input("Tekan 'Y' (Up Action Button/Triangle)...", [EV_KEY])
cfg['BTN_START'], _ = wait_for_input("Press 'START' (Or Options/Menu)...", [EV_KEY])
cfg['BTN_SELECT'], _ = wait_for_input("Press 'SELECT' (Or Share/Back)...",[EV_KEY])
cfg['BTN_LB'], _ = wait_for_input("Press 'LB' (Left Bumper / L1)...", [EV_KEY])
cfg['BTN_RB'], _ = wait_for_input("Press 'RB' (Right Bumper / R1)...", [EV_KEY])
cfg['BTN_L3'], _ = wait_for_input("Press 'L3' (Press LEFT Analog in/LThumb)...", [EV_KEY])
cfg['BTN_R3'], _ = wait_for_input("Press 'R3' (Press RIGHT Analog in/RThumb)...", [EV_KEY])

print("\n--- ANALOG MAPPING & TRIGGER ---")
print("Slide Analog, press fully the LT/RB when requested.")

# MAP ANALOGS
cfg['AXIS_X'], cfg['CENTER'] = wait_for_input("Slide the RIGHT Analog all the way to the RIGHT...", [EV_ABS])
cfg['AXIS_Y'], _ = wait_for_input("Slide the RIGHT Analog all the way to the DOWN...", [EV_ABS])
cfg['AXIS_SCROLL_X'], _ = wait_for_input("Slide the LEFT Analog all the way to the RIGHT..", [EV_ABS])
cfg['AXIS_SCROLL_Y'], _ = wait_for_input("Slide the LEFT Analog all the way DOWN...", [EV_ABS])

# MAP TRIGGERS (Bisa EV_KEY atau EV_ABS)
cfg['AXIS_LT'], _ = wait_for_input("Press the LEFT Trigger (LT / L2) until full...",[EV_KEY, EV_ABS])
cfg['AXIS_RT'], _ = wait_for_input("Press the RIGHT Trigger (RT / R2) until full...", [EV_KEY, EV_ABS])

print("\n==================================================")
print("[+] Mapping Completed!")

# 3. SAVE TO CONFIG.JSON
try:
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, 'r') as f: database = json.load(f)
    else: database = {}
except: database = {}

database[vid_pid] = cfg

try:
    # Buat folder jika belum ada
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, 'w') as f:
        json.dump(database, f, indent=2)
    print(f"[+] Configuration is saved to {CONFIG_PATH}")
    print(f"[+] Your gamepad ({selected_name} {vid_pid}) is now officially supported by GPad2Mouse!")
except Exception as e:
    print(f"[-] Failed to save config: {e}")

# --- TAMBAHKAN DI AKHIR SCRIPT MAPPER ---
print("\n[!] Restarting GPad2Mouse services to apply changes...")
try:
    # 1. Kill proses GPad2Mouse yang sedang berjalan (Pro atau Free)
    # Perintah ini aman karena hanya mencari baris perintah yang mengandung nama file kita
    os.system("pkill -f gpad2mouse_pro")
    os.system("pkill -f gpad2mouse_free")
    
    # 2. Jalankan kembali lewat mouse_boot.sh agar sistem memilih versi terbaru
    os.system("sh /data/adb/service.d/mouse_boot.sh &")
    
    print("[+] Services restarted successfully!")
    print("[!] Wait about 10 seconds, then slide the Right Analog to display the cursor.")
except:
    print("[-] Failed to auto-restart. Please manual reboot or run sh /data/adb/service.d/mouse_boot.sh on terminal (su)")

print("\n==================================================")
print("   ALL DONE! YOU CAN CLOSE THIS TERMINAL NOW      ")
print("==================================================")
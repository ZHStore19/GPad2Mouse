# ZHSTORE_SECURE_AUTH_KEY_2026
import os, struct, time, threading, fcntl, sys, json

# Deteksi otomatis (64-bit / 32-bit) - SYNC v7.1
IS_64BIT = sys.maxsize > 2**32
EV_FMT = 'llHHi' if IS_64BIT else 'IIHHi'
EV_SIZE = 24 if IS_64BIT else 16

CONFIG_PATH = '/data/adb/gpad2mouse/config.json'
DEADZONE_MODERN = 3000
DEADZONE_LEGACY = 15
SENSITIVITY = 2.2
SAFETY_TIMEOUT = 30 # Matikan skrip jika kursor bergerak tanpa henti selama 30 detik

UINPUT_PATH = '/dev/uinput'
EV_SYN, EV_KEY, EV_REL, EV_ABS = 0x00, 0x01, 0x02, 0x03
REL_X, REL_Y = 0x00, 0x01
BTN_LEFT = 0x110
BUS_USB = 0x03
UI_SET_EVBIT, UI_SET_KEYBIT, UI_SET_RELBIT = 0x40045564, 0x40045565, 0x40045566
UI_DEV_CREATE = 0x5501

state = {
    'dx': 0, 'dy': 0, 
    'running': True,
    'last_idle_time': time.time() # Untuk Safety Switch
}

axis_centers = {}

def get_gamepad_info():
    keywords =["X3", "Nintendo", "Microsoft", "X-Box", "Xbox", "Gamepad", "Controller", "Joystick", "DualShock", "Sony", "Wireless", "Pro"]
    for i in range(20): 
        sys_path = f"/sys/class/input/event{i}/device"
        if os.path.exists(sys_path + "/name"):
            try:
                with open(sys_path + "/name", 'r') as f: name = f.read().strip()
                if any(kw.lower() in name.lower() for kw in keywords):
                    with open(sys_path + "/id/vendor", 'r') as f: vid = f.read().strip()
                    with open(sys_path + "/id/product", 'r') as f: pid = f.read().strip()
                    return f"/dev/input/event{i}", f"{vid}:{pid}"
            except: continue
    return None, None

def load_config(vid_pid):
    # Hardcoded Fallback (Xbox Standard)
    fallback_cfg = {
        "name": "Hardcoded Fallback",
        "CENTER": 32768,
        "AXIS_X": 3,
        "AXIS_Y": 4,
        "AXIS_SCROLL_X": 0,
        "AXIS_SCROLL_Y": 1,
        "BTN_RB": 309
    }
    try:
        if not os.path.exists(CONFIG_PATH):
            print("[!] config.json missing. Using hardcoded backup.")
            return fallback_cfg
        
        with open(CONFIG_PATH, 'r') as f:
            db = json.load(f)
        
        # Ambil profil berdasarkan VID:PID, jika tidak ada ambil 'default', jika tidak ada pakai fallback
        return db.get(vid_pid, db.get('default', fallback_cfg))
    except Exception:
        return fallback_cfg

class VirtualMouse:
    def __init__(self):
        path = UINPUT_PATH if os.path.exists(UINPUT_PATH) else "/dev/input/uinput"
        self.fd = os.open(path, os.O_WRONLY | os.O_NONBLOCK)
        for b in[(UI_SET_EVBIT, EV_KEY), (UI_SET_EVBIT, EV_REL), (UI_SET_KEYBIT, BTN_LEFT), (UI_SET_RELBIT, REL_X), (UI_SET_RELBIT, REL_Y)]:
            fcntl.ioctl(self.fd, b[0], b[1])
        os.write(self.fd, struct.pack('80sHHHHi' + 'i'*256, b'GPad2Mouse-Free-v3.1', BUS_USB, 0x1, 0x1, 1, 0, *([0]*256)))
        fcntl.ioctl(self.fd, UI_DEV_CREATE)

    def write_rel(self, code, value):
        os.write(self.fd, struct.pack(EV_FMT, 0, 0, EV_REL, code, value))
    def syn(self): 
        os.write(self.fd, struct.pack(EV_FMT, 0, 0, EV_SYN, 0, 0))

def movement_worker(vmouse):
    while state['running']:
        if state['dx'] != 0 or state['dy'] != 0:
            vmouse.write_rel(REL_X, int(state['dx']))
            vmouse.write_rel(REL_Y, int(state['dy']))
            vmouse.syn()
            
            # SAFETY CHECK: Jika bergerak terus tanpa henti
            if time.time() - state['last_idle_time'] > SAFETY_TIMEOUT:
                print("\n[!] SAFETY ALERT: Constant movement detected for 30s. Auto-killing script to prevent lockout.")
                os._exit(1)
        else:
            # Jika analog diam, reset waktu idle
            state['last_idle_time'] = time.time()
            
        time.sleep(0.01)

def main():
    print("--- GPad2Mouse FREE v3.1 (Pro Engine) ---")
    print("Smooth Pointer Active! (Upgrade to PRO for Toggle, Scroll, & Shortcuts)")
    vmouse = VirtualMouse()
    threading.Thread(target=movement_worker, args=(vmouse,), daemon=True).start()
    
    current_device = None; cfg = None
    while state['running']:
        new_path, vid_pid = get_gamepad_info()
        if not new_path:
            if current_device: current_device = None
            time.sleep(2); continue
        
        if new_path != current_device:
            current_device = new_path
            cfg = load_config(vid_pid)
            axis_centers.clear()
            print(f"[+] Connected: {current_device}")
        
        try:
            with open(current_device, 'rb') as f:
                while state['running']:
                    data = f.read(EV_SIZE)
                    if not data: break
                    _, _, type, code, value = struct.unpack(EV_FMT, data)

                    # Click (Hanya RB/R1 sesuai standar)
                    if type == EV_KEY and code == cfg.get('BTN_RB', 309):
                        os.write(vmouse.fd, struct.pack(EV_FMT, 0, 0, EV_KEY, BTN_LEFT, value))
                        vmouse.syn()
                    
                    elif type == EV_ABS:
                        # 1. Ambil Titik Tengah
                        center = cfg.get('CENTER')
                        if center is None:
                            if code not in axis_centers:
                                if value > 10000: axis_centers[code] = 32768
                                elif value > 50 and value < 300: axis_centers[code] = 128
                                else: axis_centers[code] = 0
                            center = axis_centers[code]
                        
                        raw_val = value - center
                        
                        # --- REVISI SCALING (BIAR GAK KESURUPAN) ---
                        # Kita pakai angka 100 (sebelumnya 256) untuk stik 8-bit
                        val = raw_val * 256 if center == 128 else raw_val
                        
                        # Deadzone Dinamis
                        dz = DEADZONE_LEGACY if center == 128 else (4000 if center == 0 else DEADZONE_MODERN)
                        div = 8000 # Kita samakan pembaginya agar logikanya simpel
                        
                        if abs(val) < dz: val = 0
                        
                        # 2. Set Pergerakan
                        if code == cfg.get('AXIS_X', 3): state['dx'] = (val / div) * SENSITIVITY
                        elif code == cfg.get('AXIS_Y', 4): state['dy'] = (val / div) * SENSITIVITY
        except: current_device = None; time.sleep(1)

if __name__ == "__main__":
    try: main()
    except KeyboardInterrupt: state['running'] = False
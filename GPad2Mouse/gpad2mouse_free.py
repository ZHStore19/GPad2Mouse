import os, struct, fcntl, time, threading, json

# --- CONFIG ---
DEVICE_PATH = '/dev/input/eventX' # Replace X with your device obtained from the "getevent -l" command.
CONFIG_PATH = '/data/adb/config.json'

DEADZONE = 3000
SENSITIVITY = 2.2

# --- LOAD DATABASE ---
try:
    with open(CONFIG_PATH, 'r') as f:
        cfg = json.load(f)['default'] # Free version cuma baca default
except:
    print("Error: config.json hilang!")
    exit()

# Kernel Constants
UINPUT_PATH = '/dev/uinput'
EV_SYN, EV_KEY, EV_REL, EV_ABS = 0x00, 0x01, 0x02, 0x03
REL_X, REL_Y = 0x00, 0x01
BTN_LEFT = 0x110
UI_SET_EVBIT, UI_SET_KEYBIT, UI_SET_RELBIT = 0x40045564, 0x40045565, 0x40045566
UI_DEV_CREATE, UI_DEV_DESTROY = 0x5501, 0x5502

state = {'dx': 0, 'dy': 0, 'running': True}

class VirtualMouse:
    def __init__(self):
        self.fd = os.open(UINPUT_PATH if os.path.exists(UINPUT_PATH) else "/dev/input/uinput", os.O_WRONLY | os.O_NONBLOCK)
        for b in[(UI_SET_EVBIT, EV_KEY), (UI_SET_EVBIT, EV_REL), (UI_SET_KEYBIT, BTN_LEFT), (UI_SET_RELBIT, REL_X), (UI_SET_RELBIT, REL_Y)]:
            fcntl.ioctl(self.fd, b[0], b[1])
        os.write(self.fd, struct.pack('80sHHHHi' + 'i'*256, b'GPad2Mouse-Free', 0x03, 0x1, 0x1, 1, 0, *([0]*256)))
        fcntl.ioctl(self.fd, UI_DEV_CREATE)

    def write(self, t, c, v): os.write(self.fd, struct.pack('llHHi', 0, 0, t, c, v))
    def syn(self): self.write(EV_SYN, 0, 0)

def movement_worker(vmouse):
    while state['running']:
        if state['dx'] != 0 or state['dy'] != 0:
            vmouse.write(EV_REL, REL_X, int(state['dx']))
            vmouse.write(EV_REL, REL_Y, int(state['dy']))
            vmouse.syn()
        time.sleep(0.01)

def main():
    print("--- GPad2Mouse FREE ---")
    print("Smooth Pointer Active! (Upgrade to PRO for Toggle, Scroll, & Auto-Detect)")
    vmouse = VirtualMouse()
    threading.Thread(target=movement_worker, args=(vmouse,), daemon=True).start()
    
    try:
        with open(DEVICE_PATH, 'rb') as f:
            while state['running']:
                data = f.read(24)
                if not data: break
                _, _, type, code, value = struct.unpack('llHHi', data)

                if type == EV_KEY and code == cfg['BTN_RB']:
                    vmouse.write(EV_KEY, BTN_LEFT, value); vmouse.syn()
                elif type == EV_ABS:
                    val = value - 32768
                    if abs(val) < DEADZONE: val = 0
                    if code == cfg['AXIS_X']: state['dx'] = (val / 8000) * SENSITIVITY
                    elif code == cfg['AXIS_Y']: state['dy'] = (val / 8000) * SENSITIVITY
    except FileNotFoundError: print(f"Device {DEVICE_PATH} tidak ditemukan!")
    except KeyboardInterrupt: state['running'] = False

if __name__ == "__main__": main()
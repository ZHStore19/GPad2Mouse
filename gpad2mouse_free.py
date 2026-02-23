# MOUSE FREE VERSION - BASIC POINTER ONLY
import os, struct, fcntl, time

# User harus setting manual (Biar mereka ngerasa "Premium" lebih enak karena otomatis)
DEVICE_PATH = '/dev/input/eventX' 

# Kernel Constants
UINPUT_PATH = '/dev/uinput'
EV_KEY, EV_REL, EV_ABS = 0x01, 0x02, 0x03
REL_X, REL_Y = 0x00, 0x01
BTN_LEFT = 0x110
UI_SET_EVBIT, UI_SET_KEYBIT, UI_SET_RELBIT = 0x40045564, 0x40045565, 0x40045566
UI_DEV_CREATE = 0x5501

def start_free():
    fd = os.open(UINPUT_PATH, os.O_WRONLY | os.O_NONBLOCK)
    for b in [(UI_SET_EVBIT, EV_KEY), (UI_SET_EVBIT, EV_REL), (UI_SET_KEYBIT, BTN_LEFT), (UI_SET_RELBIT, REL_X), (UI_SET_RELBIT, REL_Y)]:
        fcntl.ioctl(fd, b[0], b[1])
    
    # 1116 bytes struct
    uinput_struct = struct.pack('80sHHHHi' + 'i'*256, b'Gamepad-Mouse-FREE', 0x03, 0x1, 0x1, 1, 0, *([0]*256))
    os.write(fd, uinput_struct)
    fcntl.ioctl(fd, UI_DEV_CREATE)
    
    print("BASIC MOUSE ACTIVE! (Upgrade to Premium for Toggle & Scroll)")
    
    with open(DEVICE_PATH, 'rb') as f:
        while True:
            data = f.read(24)
            _, _, type, code, value = struct.unpack('llHHi', data)
            
            if type == EV_ABS:
                val = (value - 32768) / 8000
                if code == 0x03: # ABS_RX
                    os.write(fd, struct.pack('llHHi', 0, 0, EV_REL, REL_X, int(val * 2)))
                elif code == 0x04: # ABS_RY
                    os.write(fd, struct.pack('llHHi', 0, 0, EV_REL, REL_Y, int(val * 2)))
                os.write(fd, struct.pack('llHHi', 0, 0, 0, 0, 0)) # Sync
            
            elif type == EV_KEY and code == 313: # R3 for Click
                os.write(fd, struct.pack('llHHi', 0, 0, EV_KEY, BTN_LEFT, value))
                os.write(fd, struct.pack('llHHi', 0, 0, 0, 0, 0))

if __name__ == "__main__":
    start_free()
<p align="center">
  <img src="https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjob7OQVAhkclKbh9Zkjw5d9AIJ7Rdk3FP6-d_U_OyE7nt811LQDrYboVKoN_BB-Tk3FnXqXBofYvl3AT-fKbg9A8ZPecHUlPmZqgV4UEEeIlrMy0X4Wp2mFiwfiWBdbai369yQePgut7hlxWnKZ2RLBCjFACA8TOZggF-itBgdzC5isjYoF0D9M9Y2nEJu/s320-rw/IMG_20260224_175410.webp" width="200" alt="GPad2Mouse Logo">
</p>

# 🎮 GPad2Mouse Pro v6.2 [ROOT] (Free Version)

The ultimate system-level driver to transform your Gamepad into a precision Virtual Mouse on Android. No third-party overlay apps, no input lag, 100% Kernel-level injection.

---

## 💎 PRO FEATURES (vs Free Version)
| Feature | Basic (Free) | Pro (Premium) |
| :--- | :--- | :--- |
| **Virtual Pointer** | ✅ Yes | ✅ Yes |
| **Hybrid Toggle** | ❌ No | ✅ **START + LB** |
| **Scrolling** | ❌ No | ✅ **Left Analog Scroll** |
| **System Shortcuts** | ❌ No | ✅ **Recent Apps & Notifications** |
| **Auto-Detect** | ❌ No | ✅ **Plug & Play (Auto-Connect)** |
| **Stability** | ⚠️ Basic | 🚀 **Ultra Smooth & Accelerated** |

---

## 🕹️ SUPPORTED CONTROLLERS
This script is mapped specifically for **X-Input** devices:
- **Cheap Gamepad X3 / T3** (Must be connected in **XBOX MODE** -> Hold `HOME + RB` to turn on).
- **Original Xbox 360 / Xbox One / Xbox Series Controllers**.

---

## 🛠️ PREREQUISITES
1. **Root Access:** Magisk, KernelSU, or APatch.
2. **Python Environment:** You MUST install **Py2Droid** (Python for Magisk). 
   👉 [Download Py2Droid Here](https://github.com/Mrakorez/py2droid/releases)

---

## 📦 INSTALLATION GUIDE
1. **Install Py2Droid:** Download the `.zip` module and flash it via your Root Manager (Magisk/KSU). Reboot your device.
2. **Deploy Script:** Copy `mouse_free.py` to `/data/adb/`. *(Note: You may need to edit the `DEVICE_PATH` inside this file if your gamepad is not on `event5` by using command `getevent -l -c 5` on terminal with `su`)*.
3. **Setup Auto-Boot:** Copy `mouse_boot.sh` to `/data/adb/service.d/`.
4. **Set Permissions:**
   Open terminal (su) and run:
   `chmod +x /data/adb/service.d/mouse_boot.sh`
5. **Testing:**
   Still in the terminal (su), run the script manually:
   `sh /data/adb/service.d/mouse_boot.sh`
   *(Wait 4-10 seconds for the cursor to appear. Move your Right Analog to test).*
   To disable the mouse, enter this command:
   `pkill python3`

---

## 🚀 GET THE PRO VERSION
Tired of manual configuration? Want to easily toggle between Game Mode and Mouse Mode while playing? 

👉 **[CLICK HERE TO GET THE PRO VERSION](https://zhstore19.blogspot.com/2026/02/gpad2mouse-gamepad-to-mouse-android-root.html)**

---

## 🙏 CREDITS & ACKNOWLEDGEMENTS
- Huge thanks to **[Mrakorez](https://github.com/Mrakorez)** for creating **Py2Droid**, the incredible Magisk module that makes running system-level Python on Android possible without Termux.
- Script developed and optimized by **ZHStore Tech-Lab © 2026**.
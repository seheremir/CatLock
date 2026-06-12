import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageSequence, ImageTk
import cv2
import os
import sys

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

import time
import ctypes
import hashlib
import math
import threading
import base64
import smtplib
from email.message import EmailMessage

try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    from cryptography.hazmat.primitives import padding
    from screeninfo import get_monitors
except ImportError:
    pass

try:
    from pynput import mouse, keyboard as pynput_keyboard
except ImportError:
    pass

try:
    import pystray
    from pystray import MenuItem as item
except ImportError:
    pass

# OS specific font detection
if sys.platform == "win32":
    FONT_FAMILY = "Segoe UI"
    FONT_LIGHT = "Segoe UI Light"
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
elif sys.platform == "darwin":
    FONT_FAMILY = "SF Pro Display"
    FONT_LIGHT = "Helvetica Neue Light"
else:
    FONT_FAMILY = "Ubuntu"
    FONT_LIGHT = "Ubuntu Light"

CONFIG_FILE = "config.json"
DEFAULT_BG = resource_path("default_background.gif")

# Theme Colors (Updated)
C_BG_NIGHT = "#0D0A14"
C_PANEL = "#1A1025"
C_PANEL_BORDER = "#9C27B0" # 44 opacity handled via borders
C_CLOCK = "#F0E6FF"
C_DATE = "#B89CC8"
C_ACCENT = "#E91E8C"
C_ACCENT_HOVER = "#C2185B"
C_ERROR = "#FF6B8A"
C_SUCCESS = "#00E676"
C_BORDER = "#9C27B0"
C_ENTRY_BG = "#140D1E"

LANG = {
    "en": {
        "title": "CatLock",
        "set_pwd": "Set Lock Password (Min 4):",
        "pwd_set": "Password set. Ready to lock.",
        "reset": "Reset All Data",
        "bg_media": "Background Media:",
        "browse_img": "Browse Image/GIF",
        "browse_vid": "Browse Video",
        "auto_lock": "Auto-Lock Timer (Minutes, 0 to disable):",
        "lock_btn": "LOCK SCREEN",
        "exit_btn": "EXIT APP",
        "hint": "Tap screen to unlock",
        "incorrect": "Incorrect Password! ({x} tries left)",
        "lockout": "Too many attempts. Wait {x}s",
        "unlocked": "Unlocked!",
        "lang_toggle": "TR / EN",
        "recovery": "Recovery Options:",
        "sq_ph": "Security Question (e.g. First pet's name?)",
        "sa_ph": "Security Answer",
        "wrong_ans": "Incorrect Answer!",
        "forgot": "Forgot Password?",
        "email_sent": "Recovery code sent to your email!",
        "email_fail": "Email failed. Check connection or app password.",
        "err_short": "Password must be at least 4 chars.",
        "err_match": "Passwords do not match.",
        "recovery_code_prompt": "Enter the 6-digit code sent to your email:"
    },
    "tr": {
        "title": "CatLock",
        "set_pwd": "Şifre Belirle (En az 4 karakter):",
        "pwd_set": "Şifre ayarlandı. Kilitlemeye hazır.",
        "reset": "Tüm Verileri Sıfırla",
        "bg_media": "Arka Plan Medyası:",
        "browse_img": "Resim/GIF Seç",
        "browse_vid": "Video Seç",
        "auto_lock": "Oto-Kilit (Dakika, 0 kapatır):",
        "lock_btn": "EKRANI KİLİTLE",
        "exit_btn": "ÇIKIŞ YAP",
        "hint": "Kilidi açmak için ekrana dokunun",
        "incorrect": "Hatalı Şifre! ({x} deneme kaldı)",
        "lockout": "Çok fazla deneme. {x} sn bekleyin",
        "unlocked": "Kilit Açıldı!",
        "lang_toggle": "EN / TR",
        "recovery": "Kurtarma Seçenekleri:",
        "sq_ph": "Güvenlik Sorusu (Örn: İlk evcil hayvanınızın adı?)",
        "sa_ph": "Güvenlik Cevabı",
        "wrong_ans": "Hatalı Cevap!",
        "forgot": "Şifremi Unuttum?",
        "email_sent": "Kurtarma kodu e-postanıza gönderildi!",
        "email_fail": "E-posta gönderilemedi. Bağlantıyı veya uygulama şifresini kontrol edin.",
        "err_short": "Şifre en az 4 karakter olmalıdır.",
        "err_match": "Şifreler eşleşmiyor.",
        "recovery_code_prompt": "E-postanıza gönderilen 6 haneli kodu girin:"
    }
}

def get_hash(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()

def get_machine_key():
    raw_key = (os.environ.get('COMPUTERNAME', 'cat') + os.environ.get('USERNAME', 'lock')).encode()
    return hashlib.sha256(raw_key).digest()

def encrypt_data(data: str) -> str:
    if not data: return ""
    key = get_machine_key()
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    padder = padding.PKCS7(algorithms.AES.block_size).padder()
    padded_data = padder.update(data.encode()) + padder.finalize()
    ct = encryptor.update(padded_data) + encryptor.finalize()
    return base64.b64encode(iv + ct).decode('utf-8')

def decrypt_data(b64_ct: str) -> str:
    if not b64_ct: return ""
    try:
        raw_data = base64.b64decode(b64_ct.encode('utf-8'))
        iv = raw_data[:16]
        ct = raw_data[16:]
        key = get_machine_key()
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        padded_data = decryptor.update(ct) + decryptor.finalize()
        unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
        data = unpadder.update(padded_data) + unpadder.finalize()
        return data.decode()
    except Exception:
        return ""

class CatLockApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("CatLock 🐱")
        self.geometry("540x800")
        self.resizable(False, False)
        
        try:
            icon_path = resource_path("ıcon.ico")
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
        except Exception:
            pass
            
        self.bg_path = ""
        self.bg_type = "gif"
        self.password_hash = ""
        self.auto_lock_time = 0
        self.security_question = ""
        self.security_answer_hash = ""
        self.lang = "en"
        
        self.is_locked = False
        self.wrong_attempts = 0
        self.lockout_until = 0
        self.last_heartbeat = time.time()
        self.secondary_monitors = []
        
        self.load_config()
        
        self.after(1000, self.heartbeat)
        self.watchdog = threading.Thread(target=self.watchdog_loop, daemon=True)
        self.watchdog.start()
        
        self.setup_main_ui()
        self.check_auto_lock()

    def t(self, key):
        return LANG.get(self.lang, LANG["en"]).get(key, key)

    def toggle_lang(self):
        self.lang = "tr" if self.lang == "en" else "en"
        self.save_config()
        self.setup_main_ui()

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    self.bg_path = config.get("bg_path", "")
                    self.bg_type = config.get("bg_type", "gif")
                    self.password_hash = config.get("password_hash", "")
                    self.auto_lock_time = config.get("auto_lock_time", 0)
                    self.security_question = config.get("sq", "")
                    self.security_answer_hash = config.get("sa_hash", "")
                    self.lang = config.get("lang", "en")
            except Exception:
                messagebox.showwarning("Warning", "Config file corrupted or missing. Starting fresh.")
        else:
            self.save_config()

    def save_config(self):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump({
                    "bg_path": self.bg_path, 
                    "bg_type": self.bg_type,
                    "password_hash": self.password_hash,
                    "auto_lock_time": self.auto_lock_time,
                    "sq": self.security_question,
                    "sa_hash": self.security_answer_hash,
                    "lang": self.lang
                }, f)
        except Exception:
            pass

    def get_idle_duration(self):
        if sys.platform == "win32":
            class LASTINPUTINFO(ctypes.Structure):
                _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]
            lii = LASTINPUTINFO()
            lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
            ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
            millis = ctypes.windll.kernel32.GetTickCount() - lii.dwTime
            return millis / 1000
        return 0

    def check_auto_lock(self):
        if not self.is_locked and self.auto_lock_time > 0 and self.password_hash:
            if self.get_idle_duration() > self.auto_lock_time * 60:
                self.lock_screen(auto=True)
        self.after(5000, self.check_auto_lock)

    def prevent_sleep(self):
        if sys.platform == "win32":
            try:
                ctypes.windll.kernel32.SetThreadExecutionState(0x80000003)
            except: pass

    def allow_sleep(self):
        if sys.platform == "win32":
            try:
                ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
            except: pass

    def block_keys(self):
        pass

    def unblock_keys(self):
        pass

    def heartbeat(self):
        self.last_heartbeat = time.time()
        self.after(1000, self.heartbeat)

    def watchdog_loop(self):
        while True:
            time.sleep(1)
            if self.is_locked and (time.time() - self.last_heartbeat > 10):
                os._exit(1)

    def blackout_secondary_monitors(self):
        if 'screeninfo' in sys.modules:
            try:
                monitors = get_monitors()
                for m in monitors:
                    if not m.is_primary:
                        top = ctk.CTkToplevel(self)
                        top.geometry(f"{m.width}x{m.height}+{m.x}+{m.y}")
                        top.overrideredirect(True)
                        top.configure(fg_color="#000000")
                        top.attributes("-topmost", True)
                        top.protocol("WM_DELETE_WINDOW", lambda: None)
                        top.bind("<Button-1>", self.show_unlock_panel)
                        top.bind("<KeyPress>", self.show_unlock_panel)
                        self.secondary_monitors.append(top)
            except: pass

    def restore_monitors(self):
        for top in self.secondary_monitors:
            top.destroy()
        self.secondary_monitors.clear()

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def get_date_str(self):
        t = time.localtime()
        if self.lang == "en":
            EN_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
            day_name = EN_DAYS[t.tm_wday]
            month_name = EN_MONTHS[t.tm_mon - 1]
            return f"{day_name}, {month_name} {t.tm_mday}"
        else:
            TR_DAYS = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
            TR_MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
            day_name = TR_DAYS[t.tm_wday]
            month_name = TR_MONTHS[t.tm_mon - 1]
            return f"{t.tm_mday} {month_name} {day_name}"

    def setup_main_ui(self):
        self.is_locked = False
        self.allow_sleep()
        self.unblock_keys()
        self.restore_monitors()
        
        self.clear_window()
        self.state('normal')
        self.attributes("-fullscreen", False)
        self.attributes("-topmost", False)
        
        self.protocol("WM_DELETE_WINDOW", self.hide_to_tray)
        self.unbind("<Button-1>")
        self.unbind("<Escape>")
        
        self.configure(fg_color=C_BG_NIGHT)
        
        # Main Scrollable Container to fit all elements
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(expand=True, fill="both")
        
        # Main Card
        main_frame = ctk.CTkFrame(scroll, fg_color=C_PANEL, corner_radius=20, border_color=C_PANEL_BORDER, border_width=1)
        main_frame.pack(pady=30, padx=20, fill="x")
        
        # Header
        header_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=28, pady=(28, 16))
        
        title_lbl = ctk.CTkLabel(header_frame, text=self.t("title"), font=ctk.CTkFont(family=FONT_FAMILY, size=28, weight="bold"), text_color=C_CLOCK)
        title_lbl.pack(side="left")
        
        lang_btn = ctk.CTkButton(header_frame, text=self.t("lang_toggle"), width=60, height=30, fg_color="transparent", border_width=1, border_color=C_BORDER, command=self.toggle_lang)
        lang_btn.pack(side="right")
        
        def create_divider(parent):
            ctk.CTkFrame(parent, height=1, fg_color=C_BORDER).pack(fill="x", padx=28, pady=(8, 16))
            
        def create_section_lbl(parent, text):
            ctk.CTkLabel(parent, text=text.upper(), font=ctk.CTkFont(family=FONT_FAMILY, size=11, weight="normal"), text_color=C_DATE, anchor="w").pack(fill="x", padx=28)
            create_divider(parent)

        # Password Section
        create_section_lbl(main_frame, self.t("set_pwd"))
        if not self.password_hash:
            self.pwd_entry = ctk.CTkEntry(main_frame, placeholder_text="Enter password...", show="*", height=44, corner_radius=10, border_color=C_BORDER, fg_color=C_ENTRY_BG)
            self.pwd_entry.pack(fill="x", padx=28, pady=(0, 10))
            
            self.pwd_confirm = ctk.CTkEntry(main_frame, placeholder_text="Confirm password...", show="*", height=44, corner_radius=10, border_color=C_BORDER, fg_color=C_ENTRY_BG)
            self.pwd_confirm.pack(fill="x", padx=28, pady=(0, 16))
        else:
            ctk.CTkLabel(main_frame, text=self.t("pwd_set"), font=ctk.CTkFont(family=FONT_FAMILY, size=13), text_color=C_SUCCESS, anchor="w").pack(fill="x", padx=28)
            reset_btn = ctk.CTkButton(main_frame, text=self.t("reset"), fg_color="transparent", border_width=1, border_color=C_BORDER, hover_color="#2D1B33", height=46, corner_radius=12, command=self.reset_password)
            reset_btn.pack(fill="x", padx=28, pady=(10, 16))

        # Recovery Section
        create_section_lbl(main_frame, self.t("recovery"))
        self.sq_entry = ctk.CTkEntry(main_frame, placeholder_text=self.t("sq_ph"), height=44, corner_radius=10, border_color=C_BORDER, fg_color=C_ENTRY_BG)
        self.sq_entry.insert(0, self.security_question)
        self.sq_entry.pack(fill="x", padx=28, pady=(0, 10))
        
        self.sa_entry = ctk.CTkEntry(main_frame, placeholder_text=self.t("sa_ph"), show="*", height=44, corner_radius=10, border_color=C_BORDER, fg_color=C_ENTRY_BG)
        self.sa_entry.pack(fill="x", padx=28, pady=(0, 16))

        # Auto Lock
        create_section_lbl(main_frame, self.t("auto_lock"))
        self.auto_entry = ctk.CTkEntry(main_frame, width=80, height=44, corner_radius=10, border_color=C_BORDER, fg_color=C_ENTRY_BG)
        self.auto_entry.insert(0, str(self.auto_lock_time))
        self.auto_entry.pack(padx=28, pady=(0, 20), anchor="w")

        # Bottom Buttons
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(0, 30))
        
        lock_btn = ctk.CTkButton(btn_frame, text=self.t("lock_btn"), fg_color=C_ACCENT, hover_color=C_ACCENT_HOVER, height=52, corner_radius=14, font=ctk.CTkFont(family=FONT_FAMILY, size=15, weight="bold"), command=self.lock_screen)
        lock_btn.pack(fill="x", pady=(0, 10))

        exit_btn = ctk.CTkButton(btn_frame, text=self.t("exit_btn"), fg_color="transparent", border_width=1, border_color="#555", text_color="#AAA", hover_color="#333", height=46, corner_radius=12, font=ctk.CTkFont(family=FONT_FAMILY, size=13, weight="bold"), command=self.quit_app)
        exit_btn.pack(fill="x")
        
        version_lbl = ctk.CTkLabel(scroll, text="CatLock v3.0", font=ctk.CTkFont(family=FONT_FAMILY, size=10), text_color="gray")
        version_lbl.pack(side="right", padx=20)

    def reset_password(self):
        self.password_hash = ""
        self.security_question = ""
        self.security_answer_hash = ""
        self.save_config()
        self.setup_main_ui()

    def hide_to_tray(self):
        try:
            self.auto_lock_time = int(self.auto_entry.get())
        except:
            self.auto_lock_time = 0
        self.save_config()
        self.withdraw()
        
        if 'pystray' in sys.modules:
            icon_path = resource_path("ıcon.ico")
            image = Image.open(icon_path) if os.path.exists(icon_path) else Image.new('RGB', (64, 64), color = (233, 30, 140))
            menu = (item('Open', self.show_from_tray), item('Quit', self.quit_app))
            self.tray_icon = pystray.Icon("name", image, "CatLock", menu)
            threading.Thread(target=self.tray_icon.run, daemon=True).start()
        else:
            self.quit_app()

    def show_from_tray(self):
        if hasattr(self, 'tray_icon'):
            self.tray_icon.stop()
        self.deiconify()

    def quit_app(self):
        if hasattr(self, 'tray_icon') and self.tray_icon:
            self.tray_icon.stop()
        self.quit()
        sys.exit(0)

    def lock_screen(self, auto=False):
        if not auto:
            try:
                self.auto_lock_time = int(self.auto_entry.get())
            except:
                self.auto_lock_time = 0
                
            if not self.password_hash:
                pwd = self.pwd_entry.get()
                confirm = self.pwd_confirm.get()
                if not pwd or len(pwd) < 4:
                    messagebox.showwarning("Warning", self.t("err_short"))
                    return
                if pwd != confirm:
                    messagebox.showwarning("Warning", self.t("err_match"))
                    return
                self.password_hash = get_hash(pwd)
            
            # Save recovery info
            if hasattr(self, 'sq_entry') and self.sq_entry.winfo_exists():
                self.security_question = self.sq_entry.get()
                ans = self.sa_entry.get()
                if ans:
                    self.security_answer_hash = hashlib.sha256(ans.strip().lower().encode()).hexdigest()
                
            self.save_config()
            
        self.is_locked = True
        self.prevent_sleep()
        self.block_keys()
        self.blackout_secondary_monitors()
        
        if hasattr(self, 'tray_icon'):
            self.tray_icon.stop()
            
        self.setup_lock_ui()

    def setup_lock_ui(self):
        self.clear_window()
        self.deiconify() 
        self.state('zoomed')
        self.attributes("-fullscreen", True)
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", lambda: None)
        self.configure(fg_color=C_BG_NIGHT)
        
        self.is_panel_visible = False
        self.media_running = True
        
        self.focus_force()
        self.grab_set()
        self.update_idletasks()
        
        self.screen_w = self.winfo_screenwidth()
        self.screen_h = self.winfo_screenheight()
        
        self.canvas = tk.Canvas(self, bg=C_BG_NIGHT, highlightthickness=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.bg_image_id = self.canvas.create_image(0, 0, anchor="nw")
        
        self.start_background_media()
        
        cx = self.screen_w / 2
        cy = self.screen_h / 2
        
        self.clock_id = self.canvas.create_text(cx, cy - 120, text="", font=(FONT_LIGHT, 120), fill=C_CLOCK)
        self.date_id = self.canvas.create_text(cx, cy + 20, text="", font=(FONT_FAMILY, 24), fill=C_DATE)
        
        self.unlock_entry = ctk.CTkEntry(self.canvas, placeholder_text="Password...", show="●", width=200, height=40, corner_radius=20, font=ctk.CTkFont(size=14), justify="center", border_color=C_BORDER, fg_color=C_ENTRY_BG, bg_color=C_BG_NIGHT)
        self.unlock_entry.place(relx=0.5, rely=0.9, x=-50, anchor="center")
        self.unlock_entry.bind('<Return>', lambda e: self.unlock_action())
        self.unlock_entry.bind('<FocusIn>', lambda e: self.unlock_entry.configure(border_color=C_ACCENT))
        self.unlock_entry.bind('<FocusOut>', lambda e: self.unlock_entry.configure(border_color=C_BORDER))
        
        self.show_pwd_btn = ctk.CTkButton(self.canvas, text="👁", width=40, height=40, corner_radius=20, fg_color=C_ENTRY_BG, border_color=C_BORDER, border_width=1, hover_color=C_PANEL, command=self.toggle_pwd_visibility, bg_color=C_BG_NIGHT)
        self.show_pwd_btn.place(relx=0.5, rely=0.9, x=80, anchor="center")

        if self.security_question and self.security_answer_hash:
            self.forgot_btn = ctk.CTkButton(self.canvas, text=self.t("forgot"), height=40, corner_radius=20, fg_color="transparent", text_color=C_DATE, hover_color=C_PANEL, command=self.trigger_recovery, bg_color=C_BG_NIGHT)
            self.forgot_btn.place(relx=0.5, rely=0.9, x=180, anchor="center")
            
        self.error_lbl = ctk.CTkLabel(self.canvas, text="", font=ctk.CTkFont(family=FONT_FAMILY, size=16), text_color=C_ERROR, bg_color=C_BG_NIGHT)
        self.error_lbl.place(relx=0.5, rely=0.95, anchor="center")
        
        self.update_clock()
        self.unlock_entry.focus_force()

    def toggle_pwd_visibility(self):
        if self.unlock_entry.cget("show") == "":
            self.unlock_entry.configure(show="●")
        else:
            self.unlock_entry.configure(show="")

    def start_background_media(self):
        target_path = DEFAULT_BG
        if not os.path.exists(target_path):
            return

        try:
            self.gif_frames = []
            img = Image.open(target_path)
            for frame in ImageSequence.Iterator(img):
                dur = frame.info.get('duration', 50)
                if dur < 10: dur = 50
                f = frame.copy().convert("RGBA").resize((self.screen_w, self.screen_h), Image.Resampling.LANCZOS)
                self.gif_frames.append((ImageTk.PhotoImage(f), dur))
            
            self.gif_index = 0
            self.play_gif()
        except Exception:
            pass

    def play_gif(self):
        if not hasattr(self, 'media_running') or not self.media_running: return
        if hasattr(self, 'gif_frames') and self.gif_frames:
            tk_img, dur = self.gif_frames[self.gif_index]
            self.canvas.itemconfig(self.bg_image_id, image=tk_img)
            self.gif_index = (self.gif_index + 1) % len(self.gif_frames)
            self.after(dur, self.play_gif)

    def update_clock(self):
        if hasattr(self, 'canvas') and self.canvas.winfo_exists():
            now = time.localtime()
            time_str = time.strftime("%H:%M", now)
            self.canvas.itemconfig(self.clock_id, text=time_str)
            self.canvas.itemconfig(self.date_id, text=self.get_date_str())
            self.after(1000, self.update_clock)

    def do_error_shake(self):
        def flash(t=0):
            offset = 15 if t % 2 == 0 else -15
            if t >= 6: 
                offset = 0
            self.unlock_entry.place(relx=0.5, rely=0.9, x=-50 + offset, anchor="center")
            self.show_pwd_btn.place(relx=0.5, rely=0.9, x=80 + offset, anchor="center")
            if hasattr(self, 'forgot_btn') and self.forgot_btn.winfo_exists():
                self.forgot_btn.place(relx=0.5, rely=0.9, x=180 + offset, anchor="center")
            
            if t >= 6: 
                self.error_lbl.configure(text="")
                self.unlock_entry.configure(state="normal")
                self.unlock_entry.focus_force()
                return
            
            color = C_ERROR if t % 2 == 0 else C_BORDER
            self.unlock_entry.configure(border_color=color)
            self.after(100, flash, t + 1)
            
        self.unlock_entry.configure(state="disabled")
        flash()

    def handle_lockout(self, remaining):
        if remaining > 0:
            self.error_lbl.configure(text=self.t("lockout").replace("{x}", str(remaining)), text_color=C_ERROR)
            self.after(1000, lambda: self.handle_lockout(remaining - 1))
        else:
            self.wrong_attempts = 0
            self.error_lbl.configure(text="")
            self.unlock_entry.configure(state="normal")
            self.unlock_entry.focus_force()

    def unlock_action(self):
        if time.time() < self.lockout_until:
            return
            
        pwd = self.unlock_entry.get()
        if get_hash(pwd) == self.password_hash:
            self.success_unlock()
        else:
            self.unlock_entry.delete(0, 'end')
            self.wrong_attempts += 1
            if self.wrong_attempts >= 5:
                self.unlock_entry.configure(state="disabled")
                self.lockout_until = time.time() + 30
                self.handle_lockout(30)
            else:
                self.error_lbl.configure(text=self.t("incorrect").replace("{x}", str(5 - self.wrong_attempts)), text_color=C_ERROR)
                self.do_error_shake()

    def minimize_after_unlock(self):
        self.media_running = False
        self.is_locked = False
        self.allow_sleep()
        self.unblock_keys()
        self.restore_monitors()
        os._exit(0)

    def success_unlock(self):
        self.unlock_entry.configure(border_color=C_SUCCESS)
        self.error_lbl.configure(text=self.t("unlocked"), text_color=C_SUCCESS)
        self.after(500, self.minimize_after_unlock)

    def trigger_recovery(self):
        if self.security_question and self.security_answer_hash:
            dialog = ctk.CTkInputDialog(text=self.security_question, title="Recovery")
            ans = dialog.get_input()
            if ans and hashlib.sha256(ans.strip().lower().encode()).hexdigest() == self.security_answer_hash:
                self.success_unlock()
            else:
                self.error_lbl.configure(text=self.t("wrong_ans"), text_color=C_ERROR)

if __name__ == "__main__":
    ctk.set_appearance_mode("Dark")
    app = CatLockApp()
    app.mainloop()

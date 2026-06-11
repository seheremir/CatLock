import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageSequence, ImageTk
import cv2
import os
import sys
import json
import time
import ctypes
import hashlib
import math
import threading

try:
    from pynput import mouse, keyboard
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
DEFAULT_BG = "default_background.gif"

# Sakura Theme Colors
C_BG_NIGHT = "#1A1025"
C_PANEL = "#2D1B33"
C_CLOCK = "#FFF0F5"
C_DATE = "#F4A7C3"
C_ACCENT = "#E91E8C"
C_ACCENT_HOVER = "#C2185B"
C_ERROR = "#FF6B8A"
C_SUCCESS = "#00E676"
C_BORDER = "#9C27B0"

EN_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

def get_hash(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()

class CatLockApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("CatLock 🐱")
        self.geometry("500x560")
        self.resizable(False, False)
        
        # Determine icon path dynamically
        icon_path = "ıcon.ico"
        if os.path.exists(icon_path):
            self.iconbitmap(icon_path)
        
        self.bg_path = ""
        self.bg_type = "gif"
        self.password_hash = ""
        self.auto_lock_time = 0 # in minutes
        self.is_locked = False
        
        self.wrong_attempts = 0
        self.lockout_until = 0
        
        self.last_activity = time.time()
        
        self.load_config()
        self.start_activity_listeners()
        
        # Build the main UI
        self.setup_main_ui()
        self.check_auto_lock()
        
    def start_activity_listeners(self):
        try:
            self.mouse_listener = mouse.Listener(on_move=self.on_activity, on_click=self.on_activity, on_scroll=self.on_activity)
            self.kbd_listener = keyboard.Listener(on_press=self.on_activity)
            self.mouse_listener.start()
            self.kbd_listener.start()
        except:
            pass # fallback if pynput fails

    def on_activity(self, *args):
        self.last_activity = time.time()

    def check_auto_lock(self):
        if not self.is_locked and self.auto_lock_time > 0 and self.password_hash:
            # Check if idle time exceeded auto_lock_time (in seconds)
            if time.time() - self.last_activity > self.auto_lock_time * 60:
                self.lock_screen(auto=True)
        self.after(5000, self.check_auto_lock)
        
    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    self.bg_path = config.get("bg_path", "")
                    self.bg_type = config.get("bg_type", "gif")
                    self.password_hash = config.get("password_hash", "")
                    self.auto_lock_time = config.get("auto_lock_time", 0)
            except:
                pass

    def save_config(self):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump({
                    "bg_path": self.bg_path, 
                    "bg_type": self.bg_type,
                    "password_hash": self.password_hash,
                    "auto_lock_time": self.auto_lock_time
                }, f)
        except:
            pass

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def get_english_date(self):
        t = time.localtime()
        day_name = EN_DAYS[t.tm_wday]
        month_name = EN_MONTHS[t.tm_mon - 1]
        return f"{day_name}, {month_name} {t.tm_mday}"

    def setup_main_ui(self):
        self.is_locked = False
        self.clear_window()
        self.state('normal')
        self.attributes("-fullscreen", False)
        self.attributes("-topmost", False)
        
        # Intercept close button to hide to tray instead
        self.protocol("WM_DELETE_WINDOW", self.hide_to_tray)
        self.unbind("<Button-1>")
        self.unbind("<Escape>")
        
        self.configure(fg_color=C_BG_NIGHT)
        
        main_frame = ctk.CTkFrame(self, fg_color="#21152B", corner_radius=15, width=460, height=540)
        main_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        title_lbl = ctk.CTkLabel(main_frame, text="CatLock 🐱", font=ctk.CTkFont(family=FONT_FAMILY, size=28, weight="bold"), text_color=C_CLOCK)
        title_lbl.place(x=230, y=30, anchor="center")
        
        # Password Setting
        y_offset = 70
        if not self.password_hash:
            pwd_lbl = ctk.CTkLabel(main_frame, text="Set Lock Password (Min 4 chars):", font=ctk.CTkFont(family=FONT_FAMILY, size=13), text_color=C_DATE)
            pwd_lbl.place(x=30, y=y_offset)
            
            self.pwd_entry = ctk.CTkEntry(main_frame, placeholder_text="Enter new password...", show="*", height=35, width=400, border_color=C_BORDER)
            self.pwd_entry.place(x=30, y=y_offset+30)
            
            self.pwd_confirm = ctk.CTkEntry(main_frame, placeholder_text="Confirm new password...", show="*", height=35, width=400, border_color=C_BORDER)
            self.pwd_confirm.place(x=30, y=y_offset+75)
            
            y_offset += 130
        else:
            pwd_lbl = ctk.CTkLabel(main_frame, text="Password is set. Ready to lock.", font=ctk.CTkFont(family=FONT_FAMILY, size=13), text_color=C_SUCCESS)
            pwd_lbl.place(x=30, y=y_offset)
            
            reset_btn = ctk.CTkButton(main_frame, text="Reset Password", fg_color="transparent", border_width=1, border_color=C_BORDER, text_color=C_CLOCK, hover_color=C_PANEL, height=30, width=120, command=self.reset_password)
            reset_btn.place(x=310, y=y_offset-5)
            y_offset += 40
        
        # Separator
        ctk.CTkFrame(main_frame, height=2, width=420, fg_color=C_BORDER).place(x=20, y=y_offset)
        y_offset += 20
        
        # Background Section
        bg_lbl = ctk.CTkLabel(main_frame, text="Background Media:", font=ctk.CTkFont(family=FONT_FAMILY, size=13), text_color=C_DATE)
        bg_lbl.place(x=30, y=y_offset)
        
        img_btn = ctk.CTkButton(main_frame, text="Browse Image/GIF", fg_color=C_PANEL, hover_color=C_BORDER, width=190,
                                command=lambda: self.browse_media("image"))
        img_btn.place(x=30, y=y_offset+30)
        
        vid_btn = ctk.CTkButton(main_frame, text="Browse Video", fg_color=C_PANEL, hover_color=C_BORDER, width=190,
                                command=lambda: self.browse_media("video"))
        vid_btn.place(x=240, y=y_offset+30)
        
        self.thumb_lbl = ctk.CTkLabel(main_frame, text="", width=60, height=60, fg_color="#1A1025", corner_radius=5)
        self.thumb_lbl.place(x=30, y=y_offset+75)
        
        display_path = os.path.basename(self.bg_path) if self.bg_path else "Default (Sakura Cat)"
        self.bg_path_lbl = ctk.CTkLabel(main_frame, text=display_path, text_color="gray", font=ctk.CTkFont(family=FONT_FAMILY, size=11), width=320, anchor="w")
        self.bg_path_lbl.place(x=100, y=y_offset+95)
        
        self.update_thumbnail()
        y_offset += 150
        
        # Separator
        ctk.CTkFrame(main_frame, height=2, width=420, fg_color=C_BORDER).place(x=20, y=y_offset)
        y_offset += 20
        
        # Auto-Lock settings
        auto_lbl = ctk.CTkLabel(main_frame, text="Auto-Lock Timer (Minutes, 0 to disable):", font=ctk.CTkFont(family=FONT_FAMILY, size=13), text_color=C_DATE)
        auto_lbl.place(x=30, y=y_offset)
        
        self.auto_entry = ctk.CTkEntry(main_frame, width=80, height=30)
        self.auto_entry.insert(0, str(self.auto_lock_time))
        self.auto_entry.place(x=350, y=y_offset-5)
        
        y_offset += 40
        
        # Lock and Exit Buttons
        lock_btn = ctk.CTkButton(main_frame, text="LOCK SCREEN", fg_color=C_ACCENT, hover_color=C_ACCENT_HOVER, 
                                 height=45, width=400, font=ctk.CTkFont(family=FONT_FAMILY, size=16, weight="bold"), command=self.lock_screen)
        lock_btn.place(x=30, y=430)

        exit_btn = ctk.CTkButton(main_frame, text="EXIT APP", fg_color="#424242", hover_color="#212121", 
                                 height=35, width=400, font=ctk.CTkFont(family=FONT_FAMILY, size=13, weight="bold"), command=self.quit_app)
        exit_btn.place(x=30, y=485)
        
        version_lbl = ctk.CTkLabel(main_frame, text="v2.0 · CatLock", font=ctk.CTkFont(family=FONT_FAMILY, size=10), text_color="gray")
        version_lbl.place(x=370, y=520)

    def update_thumbnail(self):
        target = self.bg_path if self.bg_path and os.path.exists(self.bg_path) else DEFAULT_BG
        try:
            pil_img = None
            if target.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                pil_img = Image.open(target).convert("RGBA").resize((60, 60), Image.Resampling.LANCZOS)
            elif target.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                cap = cv2.VideoCapture(target)
                ret, frame = cap.read()
                if ret:
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    pil_img = Image.fromarray(frame).convert("RGBA").resize((60, 60), Image.Resampling.LANCZOS)
                cap.release()
                
            if pil_img:
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(60, 60))
                self.thumb_lbl.configure(image=ctk_img)
        except Exception as e:
            pass

    def reset_password(self):
        self.password_hash = ""
        self.save_config()
        self.setup_main_ui()

    def hide_to_tray(self):
        # Save auto lock time
        try:
            self.auto_lock_time = int(self.auto_entry.get())
        except:
            self.auto_lock_time = 0
        self.save_config()
        
        self.withdraw()
        
        if 'pystray' in sys.modules:
            image = Image.open("ıcon.ico") if os.path.exists("ıcon.ico") else Image.new('RGB', (64, 64), color = (233, 30, 140))
            menu = (item('Open', self.show_from_tray), item('Quit', self.quit_app))
            self.tray_icon = pystray.Icon("name", image, "CatLock", menu)
            threading.Thread(target=self.tray_icon.run, daemon=True).start()
        else:
            self.quit_app() # If pystray fails, just exit on close

    def show_from_tray(self):
        if hasattr(self, 'tray_icon'):
            self.tray_icon.stop()
        self.deiconify()

    def quit_app(self):
        if hasattr(self, 'tray_icon') and self.tray_icon:
            self.tray_icon.stop()
        self.quit()
        sys.exit(0)

    def browse_media(self, m_type):
        if m_type == "image":
            file_path = filedialog.askopenfilename(filetypes=[("Image/GIF Files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif")])
            if file_path:
                self.bg_path = file_path
                self.bg_type = "gif" if file_path.lower().endswith(".gif") else "image"
        else:
            file_path = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4;*.avi;*.mov;*.mkv;*.webm")])
            if file_path:
                self.bg_path = file_path
                self.bg_type = "video"
                
        if file_path:
            self.bg_path_lbl.configure(text=os.path.basename(self.bg_path))
            self.update_thumbnail()
            self.save_config()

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
                messagebox.showwarning("Warning", "Password must be at least 4 characters long.")
                return
            if pwd != confirm:
                messagebox.showwarning("Warning", "Passwords do not match.")
                return
            self.password_hash = get_hash(pwd)
            self.save_config()
            
        self.is_locked = True
        
        if hasattr(self, 'tray_icon'):
            self.tray_icon.stop()
            
        self.setup_lock_ui()

    def setup_lock_ui(self):
        self.clear_window()
        self.deiconify() # Ensure it's visible if it was in tray
        
        self.state('zoomed')
        self.attributes("-fullscreen", True)
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", lambda: None)
        self.configure(fg_color=C_BG_NIGHT)
        
        self.media_running = True
        self.video_cap = None
        self.is_panel_visible = False
        
        # Use tk.Canvas to achieve true background transparency for text over the image
        self.canvas = tk.Canvas(self, bg=C_BG_NIGHT, highlightthickness=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.canvas.bind("<Button-1>", self.show_unlock_panel)
        
        self.bg_image_id = self.canvas.create_image(0, 0, anchor="nw")
        self.current_tk_image = None
        
        self.start_background_media()
        
        self.update_idletasks()
        self.screen_w = self.winfo_screenwidth()
        self.screen_h = self.winfo_screenheight()
        cx = self.screen_w / 2
        
        # The user wanted the darkest color from the default image, let's use #1A1025 (very dark purple-black)
        clock_color = "#1A1025"
        
        self.clock_id = self.canvas.create_text(cx, self.screen_h * 0.38, text="", font=(FONT_LIGHT, 120), fill=clock_color)
        self.date_id = self.canvas.create_text(cx, self.screen_h * 0.38 + 90, text="", font=(FONT_FAMILY, 20), fill=clock_color)
        self.update_clock()
        
        # Hint text
        self.hint_id = self.canvas.create_text(cx, self.screen_h * 0.85, text="Tap screen to unlock", font=(FONT_FAMILY, 14), fill=C_DATE)
        self.do_hint_pulse()
        
        # Lock icon (initially far below)
        self.icon_id = self.canvas.create_text(cx, self.screen_h * 1.5, text="🔒", font=("Arial", 30), fill=clock_color)
        
        # Error text
        self.error_id = self.canvas.create_text(cx, self.screen_h * 1.5, text="", font=(FONT_FAMILY, 13), fill=C_ERROR)
        
        # Password entry frame (No big background panel anymore)
        self.entry_frame = ctk.CTkFrame(self, fg_color="transparent")
        
        self.unlock_entry = ctk.CTkEntry(self.entry_frame, placeholder_text="Enter password...", show="●", width=200, height=45, corner_radius=22, font=ctk.CTkFont(size=18), justify="center", border_color=C_BORDER, fg_color="#1A1025")
        self.unlock_entry.pack(side="left", padx=(0, 10))
        self.unlock_entry.bind('<Return>', lambda e: self.unlock_action())
        self.unlock_entry.bind('<FocusIn>', lambda e: self.unlock_entry.configure(border_color=C_ACCENT))
        self.unlock_entry.bind('<FocusOut>', lambda e: self.unlock_entry.configure(border_color=C_BORDER))
        
        self.show_pwd_btn = ctk.CTkButton(self.entry_frame, text="👁", width=40, height=40, corner_radius=20, fg_color="#1A1025", hover_color=C_BORDER, command=self.toggle_pwd_visibility)
        self.show_pwd_btn.pack(side="left")
        
        # Bind Escape to hide panel
        self.bind("<Escape>", self.hide_unlock_panel)

    def toggle_pwd_visibility(self):
        if self.unlock_entry.cget("show") == "":
            self.unlock_entry.configure(show="●")
        else:
            self.unlock_entry.configure(show="")

    def do_hint_pulse(self, step=0, increasing=True):
        if self.is_panel_visible or not self.winfo_exists(): return
        
        # Simulate fading via hex color steps
        r = 244 - int(step * 10)
        g = 167 - int(step * 10)
        b = 195 - int(step * 10)
        hex_color = f"#{max(0, r):02x}{max(0, g):02x}{max(0, b):02x}"
        self.canvas.itemconfig(self.hint_id, fill=hex_color)
        
        if increasing:
            if step >= 10: increasing = False
            else: step += 1
        else:
            if step <= 0: increasing = True
            else: step -= 1
            
        self.after(50, self.do_hint_pulse, step, increasing)

    def start_background_media(self):
        target_path = self.bg_path
        target_type = self.bg_type
        
        if not target_path or not os.path.exists(target_path):
            target_path = DEFAULT_BG
            target_type = "gif"
            
        if not os.path.exists(target_path):
            self.canvas.configure(bg=C_BG_NIGHT)
            return

        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        try:
            if target_type == "image":
                pil_img = Image.open(target_path).resize((screen_w, screen_h), Image.Resampling.LANCZOS)
                self.current_tk_image = ImageTk.PhotoImage(pil_img)
                self.canvas.itemconfig(self.bg_image_id, image=self.current_tk_image)
                
            elif target_type == "gif":
                self.gif_frames = []
                img = Image.open(target_path)
                for frame in ImageSequence.Iterator(img):
                    f = frame.copy().convert("RGBA").resize((screen_w, screen_h), Image.Resampling.LANCZOS)
                    self.gif_frames.append(ImageTk.PhotoImage(f))
                self.gif_index = 0
                self.play_gif()
                
            elif target_type == "video":
                self.video_cap = cv2.VideoCapture(target_path)
                self.play_video()
        except Exception as e:
            print("Media load error:", e)

    def play_gif(self):
        if not self.media_running: return
        if self.gif_frames:
            self.current_tk_image = self.gif_frames[self.gif_index]
            self.canvas.itemconfig(self.bg_image_id, image=self.current_tk_image)
            self.gif_index = (self.gif_index + 1) % len(self.gif_frames)
            self.after(50, self.play_gif) # standard ~20fps

    def play_video(self):
        if not self.media_running or not self.video_cap: return
        ret, frame = self.video_cap.read()
        if not ret:
            self.video_cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.video_cap.read()
            if not ret: return
            
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(frame)
        
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        
        self.current_tk_image = ImageTk.PhotoImage(pil_img.resize((screen_w, screen_h), Image.Resampling.LANCZOS))
        self.canvas.itemconfig(self.bg_image_id, image=self.current_tk_image)
        self.after(33, self.play_video) # ~30fps

    def update_clock(self):
        if hasattr(self, 'canvas') and self.canvas.winfo_exists():
            current_time = time.strftime("%H:%M")
            self.canvas.itemconfig(self.clock_id, text=current_time)
            self.canvas.itemconfig(self.date_id, text=self.get_english_date())
            self.after(1000, self.update_clock)

    def show_unlock_panel(self, event=None):
        if self.is_panel_visible: return
        self.is_panel_visible = True
        self.canvas.itemconfig(self.hint_id, state="hidden")
        
        self.panel_target_rely = 0.6
        target_y = self.screen_h * self.panel_target_rely
        
        # Slide up animation
        def slide(current_y):
            if current_y <= target_y:
                self.entry_frame.place(relx=0.5, y=target_y, anchor="center")
                self.canvas.coords(self.icon_id, self.screen_w/2, target_y - 60)
                self.canvas.coords(self.error_id, self.screen_w/2, target_y + 50)
                self.unlock_entry.focus_set()
                return
            
            self.entry_frame.place(relx=0.5, y=current_y, anchor="center")
            self.canvas.coords(self.icon_id, self.screen_w/2, current_y - 60)
            self.canvas.coords(self.error_id, self.screen_w/2, current_y + 50)
            self.after(10, slide, current_y - (self.screen_h*0.02))
            
        start_y = self.screen_h * 1.2
        self.entry_frame.place(relx=0.5, y=start_y, anchor="center")
        slide(start_y)

    def hide_unlock_panel(self, event=None):
        if not self.is_panel_visible: return
        self.is_panel_visible = False
        self.unlock_entry.delete(0, 'end')
        
        target_y = self.screen_h * self.panel_target_rely
        
        def slide_down(current_y):
            if current_y >= self.screen_h * 1.2:
                self.entry_frame.place_forget()
                self.canvas.itemconfig(self.hint_id, state="normal")
                self.do_hint_pulse()
                return
            
            self.entry_frame.place(relx=0.5, y=current_y, anchor="center")
            self.canvas.coords(self.icon_id, self.screen_w/2, current_y - 60)
            self.canvas.coords(self.error_id, self.screen_w/2, current_y + 50)
            self.after(10, slide_down, current_y + (self.screen_h*0.03))
            
        slide_down(target_y)

    def do_error_shake(self):
        # Sine wave smooth shake
        def shake(t=0):
            target_y = self.screen_h * self.panel_target_rely
            if t >= math.pi * 4: # 2 cycles
                self.entry_frame.place(relx=0.5, y=target_y, x=0, anchor="center")
                self.canvas.coords(self.icon_id, self.screen_w/2, target_y - 60)
                self.canvas.coords(self.error_id, self.screen_w/2, target_y + 50)
                self.unlock_entry.focus_set()
                self.unlock_entry.configure(border_color=C_BORDER)
                return
            
            amplitude = 15 * math.exp(-t/2.5) # Dampened oscillation
            offset = math.sin(t * 4) * amplitude
            
            self.entry_frame.place(relx=0.5, y=target_y, x=offset, anchor="center")
            self.canvas.coords(self.icon_id, (self.screen_w/2) + offset, target_y - 60)
            self.canvas.coords(self.error_id, (self.screen_w/2) + offset, target_y + 50)
            
            self.unlock_entry.configure(border_color=C_ERROR if int(t*4)%2==0 else C_BORDER)
            self.after(15, shake, t + 0.2)
            
        shake()

    def handle_lockout(self, remaining):
        if remaining <= 0:
            self.wrong_attempts = 0
            self.canvas.itemconfig(self.error_id, text="")
            self.unlock_entry.configure(state="normal")
            self.unlock_entry.focus_set()
            return
            
        self.canvas.itemconfig(self.error_id, text=f"Too many attempts. Wait {remaining}s")
        self.after(1000, self.handle_lockout, remaining - 1)

    def unlock_action(self):
        if time.time() < self.lockout_until:
            return
            
        pwd = self.unlock_entry.get()
        if get_hash(pwd) == self.password_hash:
            # Success Animation
            self.unlock_entry.configure(border_color=C_SUCCESS)
            self.canvas.itemconfig(self.error_id, text="Unlocked!", fill=C_SUCCESS)
            
            def fade_out(opacity_level):
                if opacity_level >= 10:
                    self.media_running = False
                    if self.video_cap:
                        self.video_cap.release()
                    self.setup_main_ui()
                    return
                # Simulate fade out by overlaying a frame
                fade_frame = ctk.CTkFrame(self, fg_color=C_BG_NIGHT, corner_radius=0)
                fade_frame.place(x=0, y=0, relwidth=1, relheight=1)
                fade_frame.lift()
                self.after(30, fade_out, opacity_level + 1)
                
            self.after(200, fade_out, 0)
        else:
            self.unlock_entry.delete(0, 'end')
            self.wrong_attempts += 1
            if self.wrong_attempts >= 5:
                self.unlock_entry.configure(state="disabled")
                self.lockout_until = time.time() + 30
                self.handle_lockout(30)
            else:
                self.canvas.itemconfig(self.error_id, text=f"Incorrect Password! ({5 - self.wrong_attempts} tries left)", fill=C_ERROR)
                self.do_error_shake()

if __name__ == "__main__":
    ctk.set_appearance_mode("Dark")
    app = CatLockApp()
    app.mainloop()

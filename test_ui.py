import sys
import tkinter as tk
import customtkinter as ctk

app = ctk.CTk()
app.geometry("800x600")

canvas = tk.Canvas(app, bg="red")
canvas.place(x=0, y=0, relwidth=1, relheight=1)
canvas.create_rectangle(100, 100, 700, 500, fill="blue")

frame = ctk.CTkFrame(app, fg_color="transparent")
entry = ctk.CTkEntry(frame, placeholder_text="Password...")
entry.pack()

# Attempt 1: create_window
# canvas.create_window(400, 300, window=frame, anchor="center")

# Attempt 2: place + lift
frame.place(relx=0.5, rely=0.5, anchor="center")
frame.lift()

app.update()

# Take screenshot to verify
try:
    from PIL import ImageGrab
    x = app.winfo_rootx()
    y = app.winfo_rooty()
    w = app.winfo_width()
    h = app.winfo_height()
    img = ImageGrab.grab(bbox=(x, y, x+w, y+h))
    img.save("test_shot.png")
    print("Screenshot saved to test_shot.png")
except Exception as e:
    print("Error taking screenshot:", e)

app.destroy()

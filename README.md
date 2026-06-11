<h1 align="center">
  <br>
  <img src="ıcon.ico" alt="CatLock" width="120">
  <br>
  CatLock 🐱🔒
</h1>

<h4 align="center">A premium, minimalist, cross-platform screen locker application with a beautiful aesthetic.</h4>

<p align="center">
  <a href="https://github.com/YOUR_GITHUB_USERNAME/CatLock/releases/latest">
    <img src="https://img.shields.io/badge/Download-Windows-blue?style=for-the-badge&logo=windows" alt="Download for Windows">
  </a>
  <a href="https://github.com/YOUR_GITHUB_USERNAME/CatLock/releases/latest">
    <img src="https://img.shields.io/badge/Download-macOS-lightgrey?style=for-the-badge&logo=apple" alt="Download for macOS">
  </a>
  <a href="https://github.com/YOUR_GITHUB_USERNAME/CatLock/releases/latest">
    <img src="https://img.shields.io/badge/Download-Linux-yellow?style=for-the-badge&logo=linux" alt="Download for Linux">
  </a>
</p>

CatLock is not just a screen locker; it's a visual experience. It features advanced animations, video and GIF background support, system idle auto-locking, and top-tier security (SHA-256) all wrapped in a sleek, transparent interface.

## 🚀 Features

- **True Transparency UI:** Time and login elements blend seamlessly into your background image without ugly bounding boxes.
- **Media Backgrounds:** Support for static images (`.png`, `.jpg`), animated `.gif`, and video files (`.mp4`, `.avi`).
- **Premium Animations:** Smooth sine-wave shake physics on wrong passwords, slide-up unlock transitions, and "Tap screen to unlock" pulse hint.
- **Advanced Security:** Passwords are mathematically hashed via SHA-256. Brute-force protection triggers a 30-second lockout after 5 failed attempts.
- **Auto-Lock:** Configurable idle timer utilizing system-wide keyboard and mouse hooks to lock when you step away.
- **System Tray:** Runs silently in the background (tray icon) when closed.

## 📥 Download & Install

You don't need Python to run CatLock! Pre-compiled executables are available for all major operating systems.

1. Go to the [Releases Page](https://github.com/YOUR_GITHUB_USERNAME/CatLock/releases/latest).
2. Download the version for your OS:
   - **Windows:** Download `CatLock.exe`
   - **macOS:** Download the macOS binary
   - **Linux:** Download the Ubuntu/Linux binary
3. Double click and run!

*(Note: On macOS and Linux, you may need to grant executable permissions via `chmod +x CatLock`)*

## 🛠️ Run from Source (For Developers)

If you'd like to modify CatLock or run it directly via Python (requires Python 3.8+):

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_GITHUB_USERNAME/CatLock.git
cd CatLock

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python CatLock.py
```

## ⚙️ How it Works

1. **Setup:** Open the app, set a minimum 4-character password.
2. **Customize:** Browse and select your favorite Video, GIF, or Image for the lock screen background.
3. **Automate:** Set an Auto-Lock timer (in minutes) if desired.
4. **Lock:** Click **LOCK SCREEN**.
5. **Unlock:** To unlock, tap anywhere on the screen or press a key to bring up the unlock panel. Enter your password.

## 🤝 Contributing
Contributions, issues and feature requests are welcome!

## 📜 License
This project is [MIT](https://opensource.org/licenses/MIT) licensed.

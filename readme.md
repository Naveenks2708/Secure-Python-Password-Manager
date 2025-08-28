# 🔐 Python Password Manager

A simple, secure, and terminal-based **Password Manager** built with Python. It allows you to generate strong passwords, save them with tags, view/search saved passwords, and protect access with a master password.

---

## Features

- Generate **random secure passwords** with customizable length and character types.
- Generate **meaningful word-like passwords**.
- Generate **passphrase-style passwords**.
- Save passwords with **tags** and optional notes.
- View or search saved passwords (**admin access only**).
- Automatic **master password protection**.
- Password **entropy and strength calculation**.
- Auto-clear clipboard after copying passwords for extra security.
- Auto-delete passwords older than 90 days (configurable).

---

## Installation

1. Clone the repository:

```bash
git clone <your-repo-url>
cd <repo-folder>
```

2. Install required packages:

```bash
pip install -r requirements.txt
```

> Optional dependencies for clipboard functionality: `pyperclip`  

---

## Usage

1. Run the program:

```bash
python password_manager.py
```

2. **Set a master password** on the first run. This will protect access to all saved passwords.

3. Use the menu to:

- Generate passwords (Random / Meaningful / Passphrase)
- Save generated passwords under a tag
- View or search saved passwords (requires master password)
- Clear all saved passwords (requires master password)
- Exit the program

---

## Security Notes

- Master password is stored securely using SHA-256 hashing.
- Clipboard is cleared automatically after a configurable delay (default 15 seconds).
- Old passwords are purged automatically after 90 days (configurable).

---

## Requirements

- Python 3.8+
- Optional: `pyperclip` for clipboard support

---

## License

MIT License


import random
import string
import subprocess
import time
import os
import math
from datetime import datetime
import hashlib
import getpass
import threading

PASSWORD_FILE = "passwords.txt"
MASTER_FILE = "master.txt"
AUTO_DELETE_DAYS = 90
WARN_AFTER_DAYS = 30
CLIP_CLEAR_SECONDS = 15

# ---------- Utilities ----------
def shuffle(s: str) -> str:
    lst = list(s)
    random.shuffle(lst)
    return ''.join(lst)

def copy_to_clipboard(text: str):
    try:
        subprocess.run("clip", input=text, text=True, check=True)
        return
    except Exception:
        try:
            import pyperclip
            pyperclip.copy(text)
            return
        except Exception:
            pass

def clear_clipboard_after_delay(delay=CLIP_CLEAR_SECONDS):
    def _clear():
        time.sleep(delay)
        copy_to_clipboard("")
    threading.Thread(target=_clear, daemon=True).start()

def password_strength(pwd: str) -> str:
    score = 0
    if any(c.islower() for c in pwd): score += 1
    if any(c.isupper() for c in pwd): score += 1
    if any(c.isdigit() for c in pwd): score += 1
    if any(c in "!@#$%^&*()-_=+[]{};:,.<>?" for c in pwd): score += 1
    if len(pwd) >= 14: score += 1
    levels = ["Very Weak", "Weak", "Medium", "Strong", "Very Strong", "Excellent"]
    return levels[max(0, min(score, len(levels)-1))]

def entropy(pwd: str) -> int:
    pool = 0
    if any(c.islower() for c in pwd): pool += 26
    if any(c.isupper() for c in pwd): pool += 26
    if any(c.isdigit() for c in pwd): pool += 10
    if any(c in "!@#$%^&*()-_=+[]{};:,.<>?" for c in pwd): pool += 32
    if pool == 0: return 0
    return int(round(len(pwd) * math.log2(pool)))

def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def parse_header(line: str):
    try:
        inner = line.strip().lstrip("=").rstrip("=").strip()
        if "| Generated on " in inner:
            tag_part, date_part = inner.split("| Generated on ", 1)
            tag = tag_part.strip()
            gen_time = datetime.strptime(date_part.strip(), "%Y-%m-%d %H:%M:%S")
            return tag, gen_time
    except Exception:
        pass
    return None, None

# ---------- Master Password ----------
def hash_password(pwd: str) -> str:
    return hashlib.sha256(pwd.encode()).hexdigest()

def set_master_password():
    if not os.path.exists(MASTER_FILE):
        print("🔐 Set your master password (will be stored securely).")
        while True:
            pwd1 = getpass.getpass("Enter new master password: ")
            pwd2 = getpass.getpass("Confirm master password: ")
            if pwd1 != pwd2:
                print("❌ Passwords do not match. Try again.")
            elif len(pwd1) < 6:
                print("❌ Password too short (min 6 characters).")
            else:
                with open(MASTER_FILE, "w") as f:
                    f.write(hash_password(pwd1))
                print("✅ Master password set!")
                break

def verify_master():
    if not os.path.exists(MASTER_FILE):
        print("❌ No master password set. Please restart program.")
        return False
    attempt = getpass.getpass("🔑 Enter master password: ")
    with open(MASTER_FILE, "r") as f:
        stored_hash = f.read().strip()
    return hash_password(attempt) == stored_hash

# ---------- File parsing / maintenance ----------
def read_blocks_from_file():
    if not os.path.exists(PASSWORD_FILE):
        return []
    with open(PASSWORD_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()
    blocks = []
    current = None
    for ln in lines:
        if ln.strip().startswith("==="):
            if current:
                blocks.append(current)
            tag, gen_time = parse_header(ln)
            current = {"tag": tag or "Unknown", "time": gen_time, "lines": [], "header": ln.rstrip("\n")}
        else:
            if current is None: continue
            if ln.strip() == "": continue
            current["lines"].append(ln.rstrip("\n"))
    if current:
        blocks.append(current)
    return blocks

def write_blocks_to_file(blocks):
    with open(PASSWORD_FILE, "w", encoding="utf-8") as f:
        for b in blocks:
            timestamp = b["time"].strftime("%Y-%m-%d %H:%M:%S") if isinstance(b.get("time"), datetime) else now_str()
            f.write(f"\n=== {b.get('tag','Unknown')} | Generated on {timestamp} ===\n")
            for ln in b.get("lines", []):
                f.write(ln + "\n")

def purge_old_blocks(blocks):
    kept = []
    removed = False
    for b in blocks:
        gen_time = b.get("time")
        if isinstance(gen_time, datetime):
            if (datetime.now() - gen_time).days > AUTO_DELETE_DAYS:
                removed = True
                continue
        kept.append(b)
    return kept, removed

# ---------- Generators ----------
def generate_random_password(length, include_upper, include_lower, include_digits, include_special):
    char_pool = ""
    if include_upper: char_pool += string.ascii_uppercase
    if include_lower: char_pool += string.ascii_lowercase
    if include_digits: char_pool += string.digits
    if include_special: char_pool += "!@#$%^&*()-_=+[]{};:,.<>?"
    if not char_pool: char_pool = string.ascii_letters + string.digits + "!@#$%^&*()-_=+[]{};:,.<>?"
    chars = []
    if include_upper: chars.append(random.choice(string.ascii_uppercase))
    if include_lower: chars.append(random.choice(string.ascii_lowercase))
    if include_digits: chars.append(random.choice(string.digits))
    if include_special: chars.append(random.choice("!@#$%^&*()-_=+[]{};:,.<>?"))
    while len(chars) < length:
        chars.append(random.choice(char_pool))
    return shuffle(''.join(chars))

def make_word(length=5):
    vowels = "aeiou"
    consonants = "bcdfghjklmnpqrstvwxyz"
    s = ""
    for i in range(length):
        s += random.choice(consonants if i % 2 == 0 else vowels)
    return s.capitalize()

def generate_meaningful_password():
    base = make_word(random.randint(4,6))
    word = base[:-1] + base[-1].upper()
    number = str(random.randint(10,99))
    symbol = random.choice("!@#$%^&*")
    return word + number + symbol

def generate_passphrase(num_words=3):
    words = [make_word(random.randint(4,6)) for _ in range(num_words)]
    numbers = str(random.randint(10,99))
    symbol = random.choice("!@#$%^&*")
    return "".join(words) + numbers + symbol

# ---------- Save / View / Search ----------
def save_block(passwords, tag, note=None):
    ts = now_str()
    with open(PASSWORD_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n=== {tag} | Generated on {ts} ===\n")
        if note:
            f.write(f"# Note: {note}\n")
        for i, pwd in enumerate(passwords, start=1):
            f.write(f"{i}. {pwd}  | Strength: {password_strength(pwd)} | Entropy: {entropy(pwd)} bits\n")
    print(f"📂 Saved {len(passwords)} password(s) under tag '{tag}' (file: {PASSWORD_FILE})")

def view_blocks():
    if not verify_master():
        print("❌ Incorrect master password. Access denied.")
        return
    blocks = read_blocks_from_file()
    if not blocks:
        print("⚠️ No saved passwords found yet.")
        return
    blocks, removed = purge_old_blocks(blocks)
    if removed:
        write_blocks_to_file(blocks)
        print(f"🗑️ Removed blocks older than {AUTO_DELETE_DAYS} days.")
    for bi, b in enumerate(blocks, start=1):
        age_days = (datetime.now() - b["time"]).days if isinstance(b.get("time"), datetime) else "?"
        age_note = f"⚠️ {age_days} days old — consider rotating." if isinstance(age_days,int) and age_days>WARN_AFTER_DAYS else f"🟢 {age_days} days old"
        gen_time_str = b.get("time").strftime("%Y-%m-%d %H:%M:%S") if isinstance(b.get("time"), datetime) else "Unknown"
        print(f"\nBlock #{bi}  Tag: [{b.get('tag')}]  Generated: {gen_time_str}  {age_note}")
        for ln in b.get("lines", []):
            print("  " + ln)

def search_by_tag(tag_query):
    if not verify_master():
        print("❌ Incorrect master password. Access denied.")
        return
    tag_query = tag_query.lower().strip()
    blocks = read_blocks_from_file()
    matches = []
    for bi, b in enumerate(blocks, start=1):
        if tag_query in b.get("tag","").lower():
            matches.append((bi,b))
        else:
            for ln in b.get("lines",[]):
                if tag_query in ln.lower():
                    matches.append((bi,b))
                    break
    if not matches:
        print(f"❌ No matches for '{tag_query}'.")
        return
    for bi, b in matches:
        gen_time_str = b.get("time").strftime('%Y-%m-%d %H:%M:%S') if isinstance(b.get("time"), datetime) else "Unknown"
        print(f"\nBlock #{bi}  Tag: [{b.get('tag')}]  Generated: {gen_time_str}")
        for ln in b.get("lines", []):
            print("  " + ln)

def clear_all():
    if not verify_master():
        print("❌ Incorrect master password. Access denied.")
        return
    if os.path.exists(PASSWORD_FILE):
        confirm = input("⚠️ Delete ALL saved passwords? (y/n): ").lower()
        if confirm=="y":
            open(PASSWORD_FILE,"w").close()
            print("🗑️ All passwords cleared.")
        else:
            print("Cancelled.")
    else:
        print("No file to clear.")

# ---------- Main Menu ----------
def main():
    set_master_password()
    while True:
        print("\n🔐 Password Manager")
        print("1. Random Secure Password")
        print("2. Meaningful Word-like Password")
        print("3. Passphrase Style Password")
        print("4. View Saved Passwords (Admin)")
        print("5. Search Passwords by Tag (Admin)")
        print("6. Clear Saved Passwords (Admin)")
        print("7. Exit\n")

        mode = input("Choose mode (1-7): ").strip()
        passwords = []

        if mode=="1":
            length = int(input("Enter password length (min 10): ") or 12)
            length = max(length,10)
            include_upper = input("Include uppercase letters? (y/n): ").lower()=="y"
            include_lower = input("Include lowercase letters? (y/n): ").lower()=="y"
            include_digits = input("Include digits? (y/n): ").lower()=="y"
            include_special = input("Include special characters? (y/n): ").lower()=="y"
            count = int(input("How many passwords to generate?: ") or 1)
            for i in range(count):
                pwd = generate_random_password(length,include_upper,include_lower,include_digits,include_special)
                passwords.append(pwd)
                print(f"{i+1}. {pwd}  | Strength: {password_strength(pwd)} | Entropy: {entropy(pwd)} bits")

        elif mode=="2":
            count = int(input("How many passwords to generate?: ") or 1)
            for i in range(count):
                pwd = generate_meaningful_password()
                passwords.append(pwd)
                print(f"{i+1}. {pwd}  | Strength: {password_strength(pwd)} | Entropy: {entropy(pwd)} bits")

        elif mode=="3":
            count = int(input("How many passwords to generate?: ") or 1)
            num_words = int(input("How many words in passphrase (2-4 recommended)?: ") or 3)
            for i in range(count):
                pwd = generate_passphrase(num_words)
                passwords.append(pwd)
                print(f"{i+1}. {pwd}  | Strength: {password_strength(pwd)} | Entropy: {entropy(pwd)} bits")

        elif mode=="4":
            view_blocks()
            continue

        elif mode=="5":
            tag = input("Enter tag to search: ")
            search_by_tag(tag)
            continue

        elif mode=="6":
            clear_all()
            continue

        elif mode=="7":
            print("👋 Exiting...")
            return

        else:
            print("❌ Invalid choice.")
            continue

        if passwords:
            tag = input("Enter tag/category for these passwords: ").strip() or "General"
            note = input("Optional note/label: ").strip() or None
            save_block(passwords, tag, note)
            try:
                choice = int(input(f"Enter password number to copy (1-{len(passwords)}) or 0 to skip: "))
                if 1<=choice<=len(passwords):
                    copy_to_clipboard(passwords[choice-1])
                    clear_clipboard_after_delay()
                    print(f"✅ Password {choice} copied (auto-clears in {CLIP_CLEAR_SECONDS}s).")
            except Exception:
                pass

if __name__=="__main__":
    main()

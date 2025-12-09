#!/usr/bin/env python3
import base64
import hashlib
import sys
import collections
import re
import math
import zlib
import html
import quopri
import binascii
from datetime import datetime
from urllib.parse import quote, unquote
from typing import Callable, Dict, List, Optional, Tuple

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt
from rich.table import Table
from rich import box
from rich.text import Text
from rich.columns import Columns
from rich.bar import Bar

# ---------- Console ----------
console = Console()

# ---------- Constants ----------
MORSE_CODE_DICT = { 'A':'.-', 'B':'-...', 'C':'-.-.', 'D':'-..', 'E':'.', 
    'F':'..-.', 'G':'--.', 'H':'....', 'I':'..', 'J':'.---', 'K':'-.-', 
    'L':'.-..', 'M':'--', 'N':'-.', 'O':'---', 'P':'.--.', 'Q':'--.-', 
    'R':'.-.', 'S':'...', 'T':'-', 'U':'..-', 'V':'...-', 'W':'.--', 
    'X':'-..-', 'Y':'-.--', 'Z':'--..', '1':'.----', '2':'..---', '3':'...--', 
    '4':'....-', '5':'.....', '6':'-....', '7':'--...', '8':'---..', '9':'----.', 
    '0':'-----', ',':'--..--', '.':'.-.-.-', '?':'..--..', '/':'-..-.', '-':'-....-', 
    '(':'-.--.', ')':'-.--.-'
}

# ---------- Encoding / Decoding ----------
def encode_b64(text: str) -> str:
    try: return base64.b64encode(text.encode("utf-8")).decode("utf-8")
    except Exception as e: return f"[red]Error: {e}[/red]"

def decode_b64(text: str) -> str:
    try: return base64.b64decode(text.encode("utf-8")).decode("utf-8")
    except Exception as e: return f"[red]Error: {e}[/red]"

def encode_b32(text: str) -> str:
    try: return base64.b32encode(text.encode("utf-8")).decode("utf-8")
    except Exception as e: return f"[red]Error: {e}[/red]"

def decode_b32(text: str) -> str:
    try: return base64.b32decode(text.encode("utf-8")).decode("utf-8")
    except Exception as e: return f"[red]Error: {e}[/red]"

def encode_b85(text: str) -> str:
    try: return base64.a85encode(text.encode("utf-8")).decode("utf-8")
    except Exception as e: return f"[red]Error: {e}[/red]"

def decode_b85(text: str) -> str:
    try: return base64.a85decode(text.encode("utf-8")).decode("utf-8")
    except Exception as e: return f"[red]Error: {e}[/red]"

def encode_hex(text: str) -> str:
    try: return text.encode("utf-8").hex()
    except Exception as e: return f"[red]Error: {e}[/red]"

def decode_hex(text: str) -> str:
    try: return bytes.fromhex(text).decode("utf-8")
    except Exception as e: return f"[red]Error: {e}[/red]"

def encode_url(text: str) -> str:
    return quote(text)

def decode_url(text: str) -> str:
    return unquote(text)

def encode_binary(text: str) -> str:
    return ' '.join(format(ord(x), '08b') for x in text)

def decode_binary(text: str) -> str:
    try:
        text = text.replace(" ", "")
        chunks = [text[i:i+8] for i in range(0, len(text), 8)]
        return "".join(chr(int(c, 2)) for c in chunks)
    except Exception as e:
        return f"[red]Invalid binary data: {e}[/red]"

def encode_morse(text: str) -> str:
    text = text.upper()
    cipher = ''
    for letter in text:
        if letter != ' ':
            cipher += MORSE_CODE_DICT.get(letter, letter) + ' '
        else:
            cipher += ' / '
    return cipher.strip()

def decode_morse(text: str) -> str:
    text += ' '
    decipher = ''
    citext = ''
    for letter in text:
        if letter != ' ':
            i = 0
            citext += letter
        else:
            i += 1
            if i == 2:
                decipher += ' '
            else:
                found = False
                for key, val in MORSE_CODE_DICT.items():
                    if val == citext:
                        decipher += key
                        found = True
                        break
                if not found and citext:
                    decipher += "?"
                citext = ''
    return decipher

def encode_a1z26(text: str) -> str:
    res = []
    for ch in text.upper():
        if ch.isalpha():
            res.append(str(ord(ch) - 64))
        else:
            res.append(ch)
    return "-".join(res)

def decode_a1z26(text: str) -> str:
    tokens = re.split(r'[^0-9]', text)
    res = ""
    for t in tokens:
        if t:
            try:
                num = int(t)
                if 1 <= num <= 26:
                    res += chr(num + 64)
                else: res += f"[{t}]"
            except: res += t
    return res + " (Approximation)"

def encode_html(text: str) -> str:
    return html.escape(text)

def decode_html(text: str) -> str:
    return html.unescape(text)

def encode_quoted(text: str) -> str:
    return quopri.encodestring(text.encode("utf-8")).decode("utf-8")

def decode_quoted(text: str) -> str:
    return quopri.decodestring(text.encode("utf-8")).decode("utf-8")

def compress_zlib(text: str) -> str:
    try:
        comp = zlib.compress(text.encode("utf-8"))
        return base64.b64encode(comp).decode("utf-8")
    except Exception as e: return f"[red]Error: {e}[/red]"

def decompress_zlib(text: str) -> str:
    try:
        # Expecting base64 encoded zlib data
        data = base64.b64decode(text)
        return zlib.decompress(data).decode("utf-8")
    except Exception as e: return f"[red]Error: {e}[/red]"


# ---------- Ciphers ----------
def enc_caesar(text: str, key: int) -> str:
    res = []
    for ch in text:
        if ch.isalpha():
            shift = 65 if ch.isupper() else 97
            res.append(chr((ord(ch) - shift + key) % 26 + shift))
        else: res.append(ch)
    return "".join(res)

def dec_caesar(text: str, key: Optional[int] = None) -> str:
    if key is not None:
        return enc_caesar(text, -key)
    lines = []
    for k in range(1, 26):
        decoded = enc_caesar(text, -k)
        lines.append(f"[cyan]Key {k:02}[/cyan]: {decoded}")
    return "\n".join(lines)

    return enc_caesar(text, 13)

def rot47(text: str) -> str:
    res = []
    for char in text:
        val = ord(char)
        if 33 <= val <= 126:
            res.append(chr(33 + ((val + 14) % 94)))
        else:
            res.append(char)
    return "".join(res)


def atbash(text: str) -> str:
    result = ""
    for char in text:
        if char.isalpha():
            if char.isupper(): result += chr(90 - (ord(char) - 65))
            else: result += chr(122 - (ord(char) - 97))
        else: result += char
    return result

def vigenere(text: str, key: str, encrypt: bool = True) -> str:
    if not key: return text
    res, key_idx = [], 0
    key = key.lower()
    for ch in text:
        if ch.isalpha():
            base = 65 if ch.isupper() else 97
            k = ord(key[key_idx % len(key)]) - 97
            if not encrypt: k = -k
            res.append(chr((ord(ch) - base + k) % 26 + base))
            key_idx += 1
        else: res.append(ch)
    return "".join(res)

def xor_cipher(text: str, key: str) -> str:
    if not key: return text
    res = []
    for i, char in enumerate(text):
        k = key[i % len(key)]
        res.append(chr(ord(char) ^ ord(k)))
    return "".join(res)

def rail_fence_encypt(text: str, key: int) -> str:
    rail = [['\n' for _ in range(len(text))] for _ in range(key)]
    dir_down = False
    row, col = 0, 0
    for i in range(len(text)):
        if (row == 0) or (row == key - 1): dir_down = not dir_down
        rail[row][col] = text[i]
        col += 1
        if dir_down: row += 1
        else: row -= 1
    result = []
    for i in range(key):
        for j in range(len(text)):
            if rail[i][j] != '\n': result.append(rail[i][j])
    return "".join(result)

def scytale_enc(text: str, key: int) -> str:
    # Key is number of rows (diameter)
    if key <= 0: return text
    length = len(text)
    cols = math.ceil(length / key)
    res = [''] * length
    # Padding
    text += ' ' * (cols * key - length)
    
    encoded = []
    for i in range(cols):
        for j in range(key):
            idx = j * cols + i
            if idx < len(text):
                encoded.append(text[idx])
    return "".join(encoded).strip()

def scytale_dec(text: str, key: int) -> str:
    if key <= 0: return text
    length = len(text)
    cols = math.ceil(length / key)
    # Just encrypt with cols instead of rows to reverse
    return scytale_enc(text, cols)


def enc_affine(text: str, a: int, b: int) -> str:
    res = []
    for ch in text:
        if ch.isalpha():
            base = 65 if ch.isupper() else 97
            res.append(chr(((a * (ord(ch) - base)) + b) % 26 + base))
        else:
            res.append(ch)
    return "".join(res)

def dec_affine(text: str, a: int, b: int) -> str:
    # Find modular inverse of a
    a_inv = 0
    for i in range(26):
        if (a * i) % 26 == 1:
            a_inv = i
            break
    if a_inv == 0:
        return "Error: 'a' must be coprime to 26 (e.g. 1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25)"
    
    res = []
    for ch in text:
        if ch.isalpha():
            base = 65 if ch.isupper() else 97
            res.append(chr((a_inv * (ord(ch) - base - b)) % 26 + base))
        else:
            res.append(ch)
    return "".join(res)

def polybius_square(text: str, encrypt: bool = True) -> str:
    # Simple I/J merged version
    square = [
        ['A', 'B', 'C', 'D', 'E'],
        ['F', 'G', 'H', 'I', 'K'],
        ['L', 'M', 'N', 'O', 'P'],
        ['Q', 'R', 'S', 'T', 'U'],
        ['V', 'W', 'X', 'Y', 'Z']
    ]
    if encrypt:
        res = []
        for ch in text.upper():
            if ch == 'J': ch = 'I'
            if not ch.isalpha(): continue
            for r in range(5):
                for c in range(5):
                    if square[r][c] == ch:
                        res.append(f"{r+1}{c+1}")
        return " ".join(res)
    else:
        # Decrypt pairs
        text = text.replace(" ", "")
        if len(text) % 2 != 0: return "Error: Length must be even"
        res = []
        for i in range(0, len(text), 2):
            try:
                r, c = int(text[i]) - 1, int(text[i+1]) - 1
                res.append(square[r][c])
            except: res.append("?")
        return "".join(res)

def baconian(text: str, encrypt: bool = True) -> str:
    # Standard mapping (I=J, U=V is common variant but we will use 26 letter full mapping for simplicity if possible, 
    # but classic bacon is 24 letters. Let's strictly do A=0..Z=25 for simplicity A=aaaaa, B=aaaab...)
    lookup = {}
    for i in range(26):
        pattern = format(i, '05b').replace('0', 'a').replace('1', 'b')
        char = chr(65 + i)
        lookup[char] = pattern
        
    if encrypt:
        res = []
        for ch in text.upper():
            if ch.isalpha(): res.append(lookup[ch])
            else: res.append(ch)
        return " ".join(res)
    else:
        # Reverse lookup
        rev_lookup = {v: k for k, v in lookup.items()}
        text = text.lower().replace(" ", "")
        res = []
        for i in range(0, len(text), 5):
            chunk = text[i:i+5]
            if len(chunk) < 5: break
            res.append(rev_lookup.get(chunk, "?"))
        return "".join(res)



# ---------- Checksums & Utils ----------
def checksum(text: str, alg: str) -> str:
    data = text.encode("utf-8")
    if alg == "crc32": return hex(zlib.crc32(data))[2:]
    elif alg == "adler32": return hex(zlib.adler32(data))[2:]
    return "?"

def unix_to_date(text: str) -> str:
    try:
        ts = float(text)
        return datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S UTC')
    except: return "[red]Invalid Timestamp[/red]"

def date_to_unix(text: str) -> str:
    try:
        # Try various formats
        for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d', '%d/%m/%Y %H:%M:%S'):
            try:
                dt = datetime.strptime(text, fmt)
                return str(dt.timestamp())
            except: continue
        return "[red]Invalid Date format (try YYYY-MM-DD HH:MM:SS)[/red]"
    except: return "[red]Error[/red]"

# ---------- Hashing & Analysis ----------

def hash_string(text: str, alg: str) -> str:
    encoded = text.encode("utf-8")
    if alg == "sha256": return hashlib.sha256(encoded).hexdigest()
    elif alg == "sha512": return hashlib.sha512(encoded).hexdigest()
    elif alg == "md5": return hashlib.md5(encoded).hexdigest()
    elif alg == "sha1": return hashlib.sha1(encoded).hexdigest()
    return "Unknown Algorithm"

def analyze_frequency(text: str) -> None:
    letters = [ch.upper() for ch in text if ch.isalpha()]
    count = collections.Counter(letters)
    total = len(letters)
    if total == 0: return "No letters found to analyze."
    table = Table(title="Frequency Analysis", box=box.SIMPLE)
    table.add_column("Char", style="bold cyan")
    table.add_column("Count", justify="right")
    table.add_column("Freq %", justify="right")
    table.add_column("Bar")
    for char, freq in count.most_common():
        percent = (freq / total) * 100
        bar = "█" * int(percent / 2)
        table.add_row(char, str(freq), f"{percent:.1f}%", f"[blue]{bar}[/blue]")
    console.print(table)
    return None

# ---------- CIPHER IDENTIFIER (Advanced) ----------
def calculate_ioc(text: str) -> float:
    cleaned = [c.upper() for c in text if c.isalpha()]
    n = len(cleaned)
    if n <= 1: return 0.0
    counts = collections.Counter(cleaned)
    numerator = sum(v * (v - 1) for v in counts.values())
    denominator = n * (n - 1)
    return numerator / denominator

def calculate_chi_squared(text: str) -> float:
    # Compare against English letter frequencies
    english_freq = {
        'A': 8.2, 'B': 1.5, 'C': 2.8, 'D': 4.3, 'E': 13.0, 'F': 2.2, 'G': 2.0, 'H': 6.1,
        'I': 7.0, 'J': 0.15, 'K': 0.77, 'L': 4.0, 'M': 2.4, 'N': 6.7, 'O': 7.5, 'P': 1.9,
        'Q': 0.095, 'R': 6.0, 'S': 6.3, 'T': 9.1, 'U': 2.8, 'V': 0.98, 'W': 2.4, 'X': 0.15,
        'Y': 2.0, 'Z': 0.074
    }
    cleaned = [c.upper() for c in text if c.isalpha()]
    length = len(cleaned)
    if length == 0: return 999.0
    counts = collections.Counter(cleaned)
    chi = 0.0
    for char in english_freq:
        observed = counts.get(char, 0)
        expected = length * (english_freq[char] / 100.0)
        chi += ((observed - expected) ** 2) / expected
    return chi

def printable_ratio(s: str) -> float:
    if not s:
        return 0.0
    printable = 0
    for ch in s:
        code = ord(ch)
        if ch in "\r\n\t" or 32 <= code <= 126:
            printable += 1
    return printable / len(s)

def is_mostly_printable(s: str, min_ratio: float = 0.85) -> bool:
    return printable_ratio(s) >= min_ratio

def score_from_printable(r: float, base: float = 0.5, spread: float = 0.49) -> float:
    r = max(0.0, min(1.0, r))
    return base + spread * r

def score_from_length(length: int, ideal: int, min_score: float = 0.5, max_score: float = 0.95) -> float:
    if length <= 0:
        return min_score
    ratio = min(length / float(ideal), 1.0)
    return min_score + (max_score - min_score) * ratio

def score_from_ioc(ioc: float, target: float, window: float,
                   min_score: float = 0.0, max_score: float = 1.0) -> float:
    dist = abs(ioc - target)
    if dist >= window:
        return min_score
    frac = 1.0 - (dist / window)
    return min_score + frac * (max_score - min_score)

def english_score(text: str) -> float:
    """
    Rough "English-likeness" score based on chi-squared + letter/space ratio.
    """
    if not text:
        return 0.0
    total = len(text)
    letters_spaces = sum(1 for c in text if c.isalpha() or c in " \n\t'")
    ratio_ls = letters_spaces / total
    chi = calculate_chi_squared(text)
    # Map chi to 0..1 (0 at very high chi, ~1 for low chi)
    if chi >= 500:
        chi_comp = 0.0
    else:
        chi_comp = max(0.0, 1.0 - chi / 300.0)  # 0 at chi=300, ~1 at chi≈0
    score = 0.4 * ratio_ls + 0.6 * chi_comp
    return max(0.0, min(1.0, score))

def best_caesar_shift(text: str) -> Tuple[Optional[int], float]:
    best_shift, best_score = None, 0.0
    for k in range(26):
        dec = enc_caesar(text, -k)
        score = english_score(dec)
        if score > best_score:
            best_score, best_shift = score, k
    return best_shift, best_score

def detect_single_byte_xor(text: str) -> Optional[Tuple[int, float]]:
    """
    Try all 256 single-byte XOR keys; return (key, score) of best English-like candidate,
    or None if nothing clearly better than baseline.
    """
    try:
        data = text.encode("latin-1", "ignore")
    except Exception:
        return None
    if not data:
        return None

    baseline = english_score(text)
    best_key, best_score = None, 0.0
    for k in range(256):
        decrypted_bytes = bytes(b ^ k for b in data)
        try:
            decrypted = decrypted_bytes.decode("latin-1", "ignore")
        except Exception:
            continue
        score = english_score(decrypted)
        if score > best_score:
            best_score, best_key = score, k

    if best_key is not None and best_score > 0.55 and best_score - baseline > 0.2:
        return best_key, best_score
    return None

def identify_cipher(text: str) -> List[Tuple[str, float, str]]:
    candidates: List[Tuple[str, float, str]] = []
    text_stripped = text.strip()
    clean_no_space = re.sub(r"\s+", "", text_stripped)
    chars = set(clean_no_space)

    if not text_stripped:
        return []

    # -------------------------
    # 1. Structural / Format Detection
    # -------------------------

    # Brainfuck (only <>+-.,[])
    if chars.issubset(set("+-<>.,[]")) and len(chars) > 2 and len(clean_no_space) >= 5:
        bf_chars = sum(1 for c in text_stripped if c in "+-<>.,[]")
        bf_ratio = bf_chars / len(text_stripped) if text_stripped else 0.0
        score = 0.5 + 0.49 * bf_ratio
        candidates.append(("Brainfuck", score, "Contains only Brainfuck instructions"))

    # Whitespace language (Tabs and Spaces)
    if set(text_stripped).issubset(set(" \t\n\r")) and text_stripped:
        ws_ratio = sum(1 for c in text_stripped if c in " \t") / len(text_stripped)
        score = 0.6 + 0.39 * ws_ratio
        candidates.append(("Whitespace Language", score, "Only whitespace characters (spaces/tabs/newlines)"))

    # DNA Cipher (ACGT)
    if chars and chars.issubset(set("ACGTacgt")):
        if len(clean_no_space) >= 12 and len(set(ch.upper() for ch in clean_no_space)) >= 3:
            len_score = score_from_length(len(clean_no_space), ideal=64, min_score=0.55, max_score=0.9)
            diversity = len(set(ch.upper() for ch in clean_no_space)) / 4.0
            diversity = max(0.0, min(1.0, diversity))
            score = 0.5 + 0.4 * (0.5 * len_score + 0.5 * diversity)
            candidates.append(("DNA Cipher", score, "Only A/C/G/T and reasonably long"))

    # Octal (0-7 only)
    if chars and chars.issubset(set("01234567")) and len(clean_no_space) >= 3:
        score = score_from_length(len(clean_no_space), ideal=32, min_score=0.5, max_score=0.8)
        candidates.append(("Octal digits", score, "Digits 0–7 only (could be octal or numeric encoding)"))

    # Numeric-only formats (Decimal ASCII, Polybius / Tap Code)
    is_numbers = bool(re.fullmatch(r'^[\d\s]+$', text_stripped))
    if is_numbers:
        nums_raw = [n for n in re.split(r'\s+', text_stripped) if n]
        nums: List[int] = []
        valid_ints = True
        for n in nums_raw:
            try:
                nums.append(int(n))
            except ValueError:
                valid_ints = False
                break

        if valid_ints and nums:
            # Decimal / ASCII codes
            valid_bytes = all(0 <= n <= 255 for n in nums)
            if valid_bytes:
                decoded = "".join(chr(n) for n in nums)
                pr = printable_ratio(decoded)
                if pr > 0:
                    score = score_from_printable(pr, base=0.55, spread=0.4)
                    candidates.append(("Decimal ASCII", score, "Numbers 0–255 decoding to text"))
                else:
                    score = score_from_length(len(nums), ideal=32, min_score=0.4, max_score=0.7)
                    candidates.append(("Decimal Bytes", score, "Numbers 0–255 (not clearly text)"))

            # Polybius / Tap Code: only digits 1–6
            if chars.issubset(set("123456")):
                has_decimal_ascii = any(c[0] == "Decimal ASCII" for c in candidates)
                base_min = 0.45 if has_decimal_ascii else 0.6
                base_max = 0.75 if has_decimal_ascii else 0.85
                score = score_from_length(len(nums), ideal=25, min_score=base_min, max_score=base_max)
                candidates.append(("Polybius / Tap Code", score, "Digits 1–6 only (possible Polybius grid)"))

    # Binary (groups of 8 bits)
    if chars.issubset(set("01")) or chars.issubset(set("01 \t\n\r")):
        bit_string = clean_no_space
        if len(bit_string) >= 8 and len(bit_string) % 8 == 0:
            try:
                decoded = decode_binary(bit_string)
                if not decoded.startswith("[red]"):
                    pr = printable_ratio(decoded)
                    score = score_from_printable(pr, base=0.6, spread=0.39)
                    candidates.append(("Binary", score, "0/1 bits in 8-bit groups"))
            except Exception:
                pass

    # Baconian Cipher (two unique characters, length multiple of 5)
    if len(chars) == 2 and not chars.issubset(set("01")):
        if len(clean_no_space) >= 10 and len(clean_no_space) % 5 == 0:
            score = score_from_length(len(clean_no_space), ideal=50, min_score=0.55, max_score=0.85)
            candidates.append(("Bacon's Cipher", score, "Two unique symbols, total length multiple of 5"))

    # Hex / Hashes
    if re.fullmatch(r'^[0-9A-Fa-f]+$', clean_no_space) and len(clean_no_space) >= 2:
        l = len(clean_no_space)
        diversity = len(set(clean_no_space.lower())) / 16.0
        diversity = max(0.0, min(1.0, diversity))
        base_score = 0.6 + 0.35 * diversity

        if l == 32:
            score = min(0.95, base_score + 0.15)
            candidates.append(("MD5-like Hash", score, "32 hex chars (typical MD5 length)"))
        elif l == 40:
            score = min(0.95, base_score + 0.15)
            candidates.append(("SHA1-like Hash", score, "40 hex chars (typical SHA1 length)"))
        elif l == 64:
            score = min(0.95, base_score + 0.15)
            candidates.append(("SHA256-like Hash", score, "64 hex chars (typical SHA256 length)"))
        elif l == 128:
            score = min(0.95, base_score + 0.15)
            candidates.append(("SHA512-like Hash", score, "128 hex chars (typical SHA512 length)"))
        else:
            score = score_from_length(l, ideal=32, min_score=0.55, max_score=0.85)
            candidates.append(("Hex String", score, "Even-length hex string" if l % 2 == 0 else "Hex digits"))

    # Base64
    if re.fullmatch(r'[A-Za-z0-9+/]+={0,2}', clean_no_space) and len(clean_no_space) >= 8 and len(clean_no_space) % 4 == 0:
        try:
            decoded_bytes = base64.b64decode(clean_no_space, validate=True)
            decoded = decoded_bytes.decode("utf-8", "ignore")
            pr = printable_ratio(decoded)
            if pr > 0:
                score = score_from_printable(pr, base=0.6, spread=0.38)
                score = max(score, score_from_length(len(clean_no_space), ideal=32, min_score=0.6, max_score=0.95))
                candidates.append(("Base64", score, "Decodes to mostly printable text"))
            else:
                score = score_from_length(len(clean_no_space), ideal=32, min_score=0.5, max_score=0.8)
                candidates.append(("Base64", score, "Decodes but not clearly text (binary?)"))
        except Exception:
            score = score_from_length(len(clean_no_space), ideal=32, min_score=0.4, max_score=0.7)
            candidates.append(("Base64 (structural)", score, "Matches Base64 charset/length but strict decode failed"))

    # Base32
    if " " not in text_stripped and re.fullmatch(r'[A-Z2-7]+=*', clean_no_space) and len(clean_no_space) >= 8 and len(clean_no_space) % 8 == 0:
        try:
            decoded_bytes = base64.b32decode(clean_no_space, casefold=True)
            decoded = decoded_bytes.decode("utf-8", "ignore")
            pr = printable_ratio(decoded)
            if pr > 0:
                score = score_from_printable(pr, base=0.55, spread=0.4)
                score = max(score, score_from_length(len(clean_no_space), ideal=40, min_score=0.55, max_score=0.9))
                candidates.append(("Base32", score, "Decodes to mostly printable text"))
            else:
                score = score_from_length(len(clean_no_space), ideal=40, min_score=0.5, max_score=0.8)
                candidates.append(("Base32", score, "Decodes but not clearly text"))
        except Exception:
            pass

    # Ascii85 (<~ ... ~>)
    if text_stripped.startswith("<~") and text_stripped.endswith("~>"):
        try:
            decoded_bytes = base64.a85decode(text_stripped.encode("utf-8"))
            decoded = decoded_bytes.decode("utf-8", "ignore")
            pr = printable_ratio(decoded)
            if pr > 0:
                score = score_from_printable(pr, base=0.6, spread=0.35)
                candidates.append(("Ascii85", score, "Wrapped in <~ ~> and decodes correctly"))
            else:
                score = 0.55
                candidates.append(("Ascii85", score, "Wrapped in <~ ~>, decodes to non-text"))
        except Exception:
            score = 0.5
            candidates.append(("Ascii85 (structural)", score, "Wrapped in <~ ~>, decode failed or non-text"))

    # URL-encoded
    if "%" in text_stripped and re.search(r'%[0-9A-Fa-f]{2}', text_stripped):
        decoded = decode_url(text_stripped)
        if decoded != text_stripped:
            pr = printable_ratio(decoded)
            if pr > 0:
                score = score_from_printable(pr, base=0.6, spread=0.35)
                candidates.append(("URL-encoded", score, "Contains %xx patterns and decodes to readable text"))

    # Morse Code
    morse_charset = set(".-/ ")
    if set(text_stripped).issubset(morse_charset) and any(ch in ".-" for ch in text_stripped):
        decoded = decode_morse(text_stripped)
        decoded_clean = decoded.replace("?", "")
        pr = printable_ratio(decoded_clean)
        if decoded_clean and pr > 0:
            score = score_from_printable(pr, base=0.6, spread=0.35)
            candidates.append(("Morse Code", score, "Morse-like text that decodes to readable letters"))
        else:
            score = 0.5
            candidates.append(("Morse Code (structural)", score, "Only .-/ and spaces in Morse-like pattern"))

    # A1Z26
    a1_tokens = re.findall(r'\d+', text_stripped)
    if a1_tokens:
        try:
            nums_a1 = [int(t) for t in a1_tokens]
            if nums_a1 and all(1 <= n <= 26 for n in nums_a1) and len(nums_a1) >= 3:
                decoded = decode_a1z26(text_stripped)
                decoded_clean = decoded.replace(" (Approximation)", "")
                pr = printable_ratio(decoded_clean)
                if pr > 0:
                    score = score_from_printable(pr, base=0.6, spread=0.35)
                    candidates.append(("A1Z26", score, "Numbers 1–26 decode to letters A–Z"))
        except ValueError:
            pass

    # -------------------------
    # 2. Classical Cipher Analysis
    # -------------------------
    alpha_only = "".join(c for c in text if c.isalpha())
    alpha_count = len(alpha_only)
    ioc = calculate_ioc(text) if alpha_count >= 20 else 0.0
    chi = calculate_chi_squared(text) if alpha_count >= 20 else 999.0
    baseline_english = english_score(text) if alpha_count >= 5 else 0.0

    if alpha_count >= 30:
        # Monoalphabetic / English-like
        mono_score_raw = score_from_ioc(ioc, target=0.0667, window=0.02, min_score=0.0, max_score=1.0)
        if mono_score_raw > 0:
            chi_penalty = 1.0 if chi <= 80 else max(0.0, 1.0 - (chi - 80) / 400.0)
            mono_score = 0.5 + 0.45 * mono_score_raw * chi_penalty

            if chi < 80:
                candidates.append((
                    "Likely English plaintext / simple transposition",
                    mono_score,
                    f"IoC {ioc:.3f} and chi² {chi:.1f} close to English"
                ))

            mono_family_score = 0.45 + 0.45 * mono_score_raw
            candidates.append((
                "Simple monoalphabetic (Caesar/Affine/Atbash/Substitution)",
                mono_family_score,
                f"Monoalphabetic-like IoC ({ioc:.3f}), non-random letter distribution"
            ))

        # Polyalphabetic family
        poly_score_raw = score_from_ioc(ioc, target=0.045, window=0.015, min_score=0.0, max_score=1.0)
        if poly_score_raw > 0:
            poly_score = 0.45 + 0.4 * poly_score_raw
            candidates.append((
                "Polyalphabetic (Vigenère-family)",
                poly_score,
                f"Flattened IoC ({ioc:.3f}) typical of polyalphabetic ciphers"
            ))

    # Caesar key detection
    if alpha_count >= 10:
        best_shift, best_shift_score = best_caesar_shift(text)
        if best_shift is not None and best_shift_score > 0.55 and best_shift_score - baseline_english > 0.2:
            caesar_conf = 0.6 + 0.35 * (best_shift_score - baseline_english)
            caesar_conf = max(0.0, min(1.0, caesar_conf))
            candidates.append((
                f"Caesar Cipher (shift {best_shift})",
                caesar_conf,
                f"Best shift {best_shift} yields English-like text"
            ))

    # Atbash detection
    if alpha_count >= 10:
        atbash_text = atbash(text)
        atbash_score = english_score(atbash_text)
        if atbash_score > 0.55 and atbash_score - baseline_english > 0.2:
            atbash_conf = 0.6 + 0.35 * (atbash_score - baseline_english)
            atbash_conf = max(0.0, min(1.0, atbash_conf))
            candidates.append((
                "Atbash Cipher",
                atbash_conf,
                "Atbash transform produces English-like text"
            ))

    # Single-byte XOR detection
    sx = detect_single_byte_xor(text)
    if sx is not None:
        key, score = sx
        xor_conf = 0.6 + 0.35 * (score - baseline_english)
        xor_conf = max(0.0, min(1.0, xor_conf))
        candidates.append((
            f"XOR (single-byte key 0x{key:02X})",
            xor_conf,
            "Single-byte XOR key yields English-like text"
        ))

    # -------------------------
    # 3. De-duplicate & sort
    # -------------------------
    merged: Dict[str, Tuple[float, str]] = {}
    for name, score, reason in candidates:
        score = max(0.0, min(1.0, score))
        if name not in merged or score > merged[name][0]:
            merged[name] = (score, reason)

    final = [(name, score, reason) for name, (score, reason) in merged.items()]
    final.sort(key=lambda x: x[1], reverse=True)
    return final

# ---------- UI Utilities ----------
def reverse_text(text: str) -> str: return text[::-1]

def display_header() -> None:
    console.clear()
    art = """
                                                                                                             
                                                                                                           
▄█████ ▄▄▄▄  ▄▄ ▄▄ ▄▄▄▄ ▄▄▄▄▄▄ ▄▄▄    ▄▄▄▄  ▄▄ ▄▄   ▄▄▄▄  ▄▄ ▄▄  ▄▄▄▄ ▄▄▄▄▄▄ ▄▄ ▄▄  ▄▄  ▄██▄  ██  ██ ▄▄ ▄▄ 
██     ██▄█▄ ▀███▀ ██▄█▀  ██  ██▀██   ██▄██ ▀███▀   ██▀██ ██ ██ ███▄▄   ██   ██ ███▄██ ██  ██ ▀█████ ▀█▄█▀ 
▀█████ ██ ██   █   ██     ██  ▀███▀   ██▄█▀   █     ████▀ ▀███▀ ▄▄██▀   ██   ██ ██ ▀██  ▀██▀      ██ ██ ██ 
                                                                                                                           
    """
    console.print(art, style="bold cyan", justify="center")
    
    header_text = Text()
    header_text.append("🔐 CRYPTO TOOLBOX", style="bold white")
    header_text.append(" - Advanced Encryption & Hashing", style="italic blue")
    header_text.append("\nby dustin04x", style="bold magenta")
    console.print(header_text, justify="center")
    console.print()

def display_menu() -> None:
    table_enc = Table(title="Encoding", box=box.SIMPLE, show_header=False, expand=True)
    table_enc.add_column("ID", width=3, style="bold cyan")
    table_enc.add_column("Tool")
    table_enc.add_row("1", "Base64")
    table_enc.add_row("2", "Base32")
    table_enc.add_row("3", "Ascii85")
    table_enc.add_row("4", "Hex Str")
    table_enc.add_row("5", "URL Enc")
    table_enc.add_row("6", "HTML Ent")
    table_enc.add_row("7", "Quoted P.")
    table_enc.add_row("8", "Binary")
    
    table_ciph = Table(title="Ciphers", box=box.SIMPLE, show_header=False, expand=True)
    table_ciph.add_column("ID", width=3, style="bold cyan")
    table_ciph.add_column("Tool")
    table_ciph.add_row("9", "Caesar")
    table_ciph.add_row("10", "ROT13")
    table_ciph.add_row("11", "ROT47")
    table_ciph.add_row("12", "Atbash")
    table_ciph.add_row("13", "Vigenère")
    table_ciph.add_row("14", "XOR")
    table_ciph.add_row("15", "Rail Fence")
    table_ciph.add_row("16", "Scytale")
    table_ciph.add_row("17", "Affine")
    table_ciph.add_row("18", "Polybius")
    table_ciph.add_row("19", "Bacon")

    table_util = Table(title="Utils/Hash", box=box.SIMPLE, show_header=False, expand=True)
    table_util.add_column("ID", width=3, style="bold cyan")
    table_util.add_column("Tool")
    table_util.add_row("20", "SHA256")
    table_util.add_row("21", "MD5")
    table_util.add_row("22", "SHA1")
    table_util.add_row("23", "CRC32")
    table_util.add_row("24", "Adler32")
    table_util.add_row("25", "Morse")
    table_util.add_row("26", "A1Z26")
    table_util.add_row("27", "Zlib (B64)")
    table_util.add_row("28", "Unix Time")
    
    table_ana = Table(title="Analysis", box=box.SIMPLE, show_header=False, expand=True)
    table_ana.add_column("ID", width=3, style="bold cyan")
    table_ana.add_column("Tool")
    table_ana.add_row("29", "Freq. Ana")
    table_ana.add_row("30", "Reverse")
    table_ana.add_row("[yellow]99[/yellow]", "[yellow]Identify[/yellow]")
    table_ana.add_row("0", "Exit")

    console.print(Columns([
        Panel(table_enc, border_style="blue"),
        Panel(table_ciph, border_style="green"),
        Panel(table_util, border_style="magenta"),
        Panel(table_ana, border_style="white")
    ], expand=True))

try:
    import pyperclip
    HAS_CLIPBOARD = True
except ImportError:
    HAS_CLIPBOARD = False

# ... (Previous imports will be above this, but I need to insert this near top OR locally in function. Global is better.)

# ...

def show_result(title: str, result: str) -> None:
    if result is None: return
    console.print()
    console.print(f"[bold cyan]--- {title} ---[/bold cyan]")
    if "\n" in str(result): console.print(Panel(str(result), border_style="green"))
    else: console.print(f"[green]➜[/green] {result}")
    
    # Options
    actions = ["[Enter] Menu"]
    if HAS_CLIPBOARD: actions.append("[C]opy")
    actions.append("[S]ave")
    
    console.print(f"\n[dim]{' / '.join(actions)}[/dim]")
    choice = console.input("[bold yellow]Action > [/bold yellow]").lower().strip()
    
    if choice == 'c' and HAS_CLIPBOARD:
        try:
            pyperclip.copy(str(result))
            console.print("[green]✓ Copied to clipboard[/green]")
            console.input("[dim]Press Enter...[/dim]")
        except Exception as e:
            console.print(f"[red]Clipboard error: {e}[/red]")
    elif choice == 's':
        filename = Prompt.ask("Filename", default="output.txt")
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(str(result))
            console.print(f"[green]✓ Saved to {filename}[/green]")
            console.input("[dim]Press Enter...[/dim]")
        except Exception as e:
            console.print(f"[red]Write error: {e}[/red]")


def show_identifier_result(candidates: List[Tuple[str, float, str]]) -> None:
    console.print()
    console.print("[bold cyan]--- Identification Results (Top 10) ---[/bold cyan]")
    if not candidates:
        console.print("[yellow]Unknown or highly ambiguous format.[/yellow]")
    else:
        table = Table(box=box.SIMPLE, expand=True)
        table.add_column("Rank", style="dim")
        table.add_column("Cipher", style="bold white")
        table.add_column("Conf.", style="bold green")
        table.add_column("Reason", style="italic")
        
        # Show top 10 results
        for idx, (name, score, reason) in enumerate(candidates[:10]):
            perc = int(score * 100)
            color = "green" if perc > 80 else "yellow" if perc > 50 else "red"
            table.add_row(str(idx+1), name, f"[{color}]{perc}%[/{color}]", reason)
            
        console.print(Panel(table, border_style="blue"))
    console.input("\n[dim]Press Enter...[/dim]")

def handle_generic_encode(kind: str) -> None:
    mode = Prompt.ask("[bold yellow]Action[/bold yellow]", choices=["encode", "decode", "e", "d"], default="encode")[0].lower()
    text = Prompt.ask("Enter text")
    res, title = "", ""
    if kind == "b64": res, title = (encode_b64(text) if mode=='e' else decode_b64(text)), "Base64"
    elif kind == "b32": res, title = (encode_b32(text) if mode=='e' else decode_b32(text)), "Base32"
    elif kind == "b85": res, title = (encode_b85(text) if mode=='e' else decode_b85(text)), "Ascii85"
    elif kind == "hex": res, title = (encode_hex(text) if mode=='e' else decode_hex(text)), "Hex"
    elif kind == "url": res, title = (encode_url(text) if mode=='e' else decode_url(text)), "URL"
    elif kind == "bin": res, title = (encode_binary(text) if mode=='e' else decode_binary(text)), "Binary"
    elif kind == "morse": res, title = (encode_morse(text) if mode=='e' else decode_morse(text)), "Morse"
    elif kind == "a1z26": res, title = (encode_a1z26(text) if mode=='e' else decode_a1z26(text)), "A1Z26"
    elif kind == "html": res, title = (encode_html(text) if mode=='e' else decode_html(text)), "HTML Entity"
    elif kind == "qp": res, title = (encode_quoted(text) if mode=='e' else decode_quoted(text)), "Quoted Printable"
    elif kind == "zlib": res, title = (compress_zlib(text) if mode=='e' else decompress_zlib(text)), "Zlib (Base64)"
    elif kind == "ts": res, title = (date_to_unix(text) if mode=='e' else unix_to_date(text)), "Time Conversion"
    show_result(title, res)

def handle_caesar() -> None:
    mode = Prompt.ask("Action", choices=["encode", "decode", "crack", "e", "d", "c"]).lower()
    text = Prompt.ask("Enter text")
    if mode.startswith('c'):
        show_result("Caesar Crack", dec_caesar(text))
    else:
        key = IntPrompt.ask("Shift key")
        show_result("Caesar", enc_caesar(text, key) if mode.startswith('e') else dec_caesar(text, key))

def handle_vigenere() -> None:
    mode = Prompt.ask("Action", choices=["encode", "decode", "e", "d"]).lower()
    text = Prompt.ask("Enter text")
    key = Prompt.ask("Key").strip()
    show_result("Vigenère", vigenere(text, key, encrypt=mode.startswith('e')))

def handle_rail() -> None:
    text = Prompt.ask("Enter text")
    key = IntPrompt.ask("Number of rails")
    show_result("Rail Fence (Enc)", rail_fence_encypt(text, key))

def handle_xor() -> None:
    text, key = Prompt.ask("Enter text"), Prompt.ask("Enter key")
    res = xor_cipher(text, key)
    show_result("XOR", f"Raw: {res}\nHex: {res.encode('utf-8', 'replace').hex()}")

def handle_hash_tool(alg: str) -> None:
    text = Prompt.ask("Enter text")
    show_result(f"{alg.upper()} Hash", hash_string(text, alg))

def handle_freq() -> None:
    analyze_frequency(Prompt.ask("Enter text"))
    console.input("\n[dim]Press Enter...[/dim]")

def handle_identifier() -> None:
    console.print("[bold yellow]Paste text/hash to identify:[/bold yellow]")
    text = Prompt.ask("Input")
    show_identifier_result(identify_cipher(text))

def handle_affine() -> None:
    mode = Prompt.ask("Action", choices=["encode", "decode", "e", "d"]).lower()
    text = Prompt.ask("Enter text")
    a = IntPrompt.ask("Enter A (slope, must be coprime to 26)", default=5)
    b = IntPrompt.ask("Enter B (intercept)", default=8)
    show_result("Affine", enc_affine(text, a, b) if mode.startswith('e') else dec_affine(text, a, b))

def handle_polybius() -> None:
    mode = Prompt.ask("Action", choices=["encode", "decode", "e", "d"]).lower()
    text = Prompt.ask("Enter text")
    show_result("Polybius", polybius_square(text, encrypt=mode.startswith('e')))

def handle_bacon() -> None:
    mode = Prompt.ask("Action", choices=["encode", "decode", "e", "d"]).lower()
    text = Prompt.ask("Enter text")
    show_result("Baconian", baconian(text, encrypt=mode.startswith('e')))

def handle_scytale() -> None:
    mode = Prompt.ask("Action", choices=["encode", "decode", "e", "d"]).lower()
    text = Prompt.ask("Enter text")
    key = IntPrompt.ask("Key (Diameter/Rows)")
    show_result("Scytale", scytale_enc(text, key) if mode.startswith('e') else scytale_dec(text, key))

def main() -> None:
    handlers = {
        "1": lambda: handle_generic_encode("b64"), "2": lambda: handle_generic_encode("b32"),
        "3": lambda: handle_generic_encode("b85"), "4": lambda: handle_generic_encode("hex"),
        "5": lambda: handle_generic_encode("url"), "6": lambda: handle_generic_encode("html"),
        "7": lambda: handle_generic_encode("qp"), "8": lambda: handle_generic_encode("bin"),
        "9": handle_caesar, "10": lambda: show_result("ROT13", rot13(Prompt.ask("Enter text"))),
        "11": lambda: show_result("ROT47", rot47(Prompt.ask("Enter text"))),
        "12": lambda: show_result("Atbash", atbash(Prompt.ask("Enter text"))),
        "13": handle_vigenere, "14": handle_xor, "15": handle_rail,
        "16": handle_scytale, "17": handle_affine, "18": handle_polybius, "19": handle_bacon,
        "20": lambda: handle_hash_tool("sha256"), "21": lambda: handle_hash_tool("md5"),
        "22": lambda: handle_hash_tool("sha1"), "23": lambda: show_result("CRC32", checksum(Prompt.ask("Text"), "crc32")),
        "24": lambda: show_result("Adler32", checksum(Prompt.ask("Text"), "adler32")),
        "25": lambda: handle_generic_encode("morse"), "26": lambda: handle_generic_encode("a1z26"),
        "27": lambda: handle_generic_encode("zlib"), "28": lambda: handle_generic_encode("ts"),
        "29": handle_freq, "30": lambda: show_result("Reverse", reverse_text(Prompt.ask("Enter text"))),
        "99": handle_identifier
    }
    while True:
        display_header()
        display_menu()
        choice = Prompt.ask("\n[bold yellow]Select[/bold yellow]", default="1")
        if choice == "0":
            console.print("\n[bold cyan]Goodbye! Stay safe. 🔐[/bold cyan]")
            break
        if choice in handlers:
            handlers[choice]()
        else:
            console.input("[red]Invalid. Press Enter...[/red]")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)

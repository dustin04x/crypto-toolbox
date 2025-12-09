# Crypto Toolbox

A powerful, interactive command-line interface (CLI) tool for encryption, decryption, hashing, and analysis. Built with Python and **Rich**, it offers a lightweight, terminal-based alternative to CyberChef, strictly focused on cryptography and data transformation.

![Badge](https://img.shields.io/badge/Python-3.8+-blue.svg) ![Badge](https://img.shields.io/badge/License-MIT-green.svg)

## Features

This toolbox includes **30+ tools** organized into intuitive categories:

### Encoding & Decoding
*   **Base64**, **Base32**, **Ascii85**: Standard encoding schemes for binary-to-text.
*   **Hex Strings**: Convert text to hex representation and vice versa.
*   **URL Encode**: Percent-encoding for web safety.
*   **HTML Entities**: Escape/Unescape HTML special characters (e.g., `<` &rarr; `&lt;`).
*   **Quoted Printable**: MIME encoding for email and text transfer.
*   **Binary**: Convert text to 8-bit binary strings.
*   **Morse Code**: Classic dots-and-dashes encoding.
*   **A1Z26**: Simple substitution cipher (A=1, B=2, ..., Z=26).

### Ciphers (Classic & Modern)
*   **Caesar Cipher**: Shift letters with a key (includes **Brute Force Cracker**).
*   **ROT13**: Famous Caesar shift of 13.
*   **ROT47**: Extends ROT13 to the full ASCII range.
*   **Atbash**: Reverses the alphabet (A&harr;Z).
*   **Vigenère**: Polyalphabetic substitution using a keyword.
*   **XOR Cipher**: Bitwise exclusive OR encryption with a key.
*   **Rail Fence**: Transposition cipher using a zig-zag pattern.
*   **Scytale**: Ancient cylinder-based transposition cipher.
*   **Affine**: Mathematical substitution cipher ($E(x) = (ax + b) \mod 26$).
*   **Polybius Square**: Grid-based coordinate cipher (A-Z &rarr; 11-55).
*   **Baconian**: Steganographic cipher using 5-bit binary patterns (A vs B).

### Utilities & Hashing
*   **Hashes**: MD5, SHA1, SHA256, SHA512.
*   **Checksums**: CRC32, Adler32 (fast integrity checks).
*   **Zlib Compression**: Deflate/Inflate data (wrapped in Base64 for portability).
*   **Unix Timestamp**: Convert between Epoch seconds and human-readable ISO dates.

### Analysis & Identification
*   **Cipher Identifier**: An advanced heuristic engine that analyzes unknown text.
    *   **Structural Analysis**: Detects Base64, Hex, Brainfuck, Baconian, DNA, etc.
    *   **Statistical Analysis**: Uses **Index of Coincidence (IoC)** and **Chi-Squared tests** to distinguish between Monoalphabetic (Caesar/Sub) and Polyalphabetic (Vigenère) ciphers.
    *   **Scoring**: Ranks the **Top 10** candidates with confidence percentages.
*   **Frequency Analysis**: Visual bar chart of letter frequencies.
*   **Reverse Text**: Simple utility to reverse strings.

## Installation

### 1. Prerequisites
*   **Python 3.8+**

### 2. Setup (Recommended)
It is best practice to run this tool in a virtual environment to avoid conflicts.

```bash
# Clone the repository
git clone https://github.com/dustin04x/crypto-toolbox.git
cd crypto-toolbox

# Create Virtual Environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install Dependencies
pip install -r requirements.txt
```

## Usage

Run the tool using Python:

```bash
python crypto_toolbox.py
```

### Interface Preview
The tool features a categorized dashboard for quick access:

```text
  Encoding    |   Ciphers     |  Utils/Hash   |  Analysis
 ─────────────┼───────────────┼───────────────┼────────────
  1 Base64    |  9  Caesar    | 20 SHA256     | 29 Freq.
  2 Base32    | 10  ROT13     | 23 CRC32      | 30 Reverse
  ...         | 17  Affine    | 28 Unix Time  | 99 Identify
```

### Examples
*   **Affine Cipher**: Requires a numeric Slope (A) and Intercept (B).
    *   *Try:* Slope `5`, Intercept `8`.
    *   *Note:* Slope must be coprime to 26 (e.g., 1, 3, 5, 7, 9...).
*   **Cipher Identifier**:
    *   Select Option `99`.
    *   Paste a mystery string like `U2VjcmV0` or `... --- ...`.
    *   The tool will tell you it's **Base64** or **Morse Code** with high confidence.

## How the Identifier Works

The **Identify** tool (Option 99) is the brain of the operation. It doesn't just guess; it analyzes:
*   **Character Sets**: Is it only 0-9? Hex characters? A-Z?
*   **Entropy & Distribution**: Does it look like random noise (encrypted) or structured text?
*   **Language scoring**: Decodes potential candidates and checks if the result looks like English.

## License
This project is open-source. Feel free to modify, expand, or add new ciphers!

---
*Created by dustin04x*

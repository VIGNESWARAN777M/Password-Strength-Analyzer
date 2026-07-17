import re

FALLBACK_COMMON_PASSWORDS = {
    "123456", "password", "123456789", "12345", "12345678", "1234", "qwerty",
    "password123", "letmein123", "letmein", "admin", "1234567", "welcome",
    "login", "secret", "security", "football", "monkey", "charlie", "trustno1"
}

KEYBOARD_ROWS = [
    "1234567890-=",
    "qwertyuiop[]\\",
    "asdfghjkl;'",
    "zxcvbnm,./"
]

def load_dictionary(filepath: str) -> set[str]:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            words = {line.strip().lower() for line in f if line.strip()}
            return words
    except Exception:
        return FALLBACK_COMMON_PASSWORDS


def check_dictionary_match(password: str, dictionary: set[str]) -> tuple[bool, str]:
    password_lower = password.lower()
    
    if password_lower in dictionary:
        return True, "Direct Match: Matches a common weak password."

    leet_map = {
        '@': 'a', '4': 'a', '3': 'e', '1': 'i', '!': 'i', 
        '0': 'o', '$': 's', '5': 's', '7': 't', '8': 'b'
    }
    
    normalized_chars = []
    for char in password_lower:
        normalized_chars.append(leet_map.get(char, char))
    normalized_password = "".join(normalized_chars)
    
    if normalized_password in dictionary and normalized_password != password_lower:
        return True, f"Obfuscated Match: Simple leet-speak variation of common word '{normalized_password}'."

    return False, ""


def check_sequential_patterns(password: str) -> list[str]:
    warnings = []
    password_lower = password.lower()
    
    repeat_match = re.search(r'(.)\1{3,}', password_lower)
    if repeat_match:
        warnings.append(f"Consecutive Repetition: Avoid repeating the character '{repeat_match.group(1)}' multiple times.")

    seq_asc_count = 1
    seq_desc_count = 1
    max_sequence_len = 4
    
    for i in range(len(password) - 1):
        diff = ord(password[i+1]) - ord(password[i])
        
        if diff == 1:
            seq_asc_count += 1
            if seq_asc_count >= max_sequence_len:
                warnings.append("Sequential Run: Detected consecutive ascending sequence (e.g., 'abcd' or '1234').")
                break
        else:
            seq_asc_count = 1
            
        if diff == -1:
            seq_desc_count += 1
            if seq_desc_count >= max_sequence_len:
                warnings.append("Sequential Run: Detected consecutive descending sequence (e.g., 'dcba' or '4321').")
                break
        else:
            seq_desc_count = 1
            
    return warnings


def check_keyboard_walks(password: str) -> list[str]:
    warnings = []
    password_lower = password.lower()
    min_walk_len = 4
    
    for row in KEYBOARD_ROWS:
        for i in range(len(row) - min_walk_len + 1):
            pattern = row[i : i + min_walk_len]
            if pattern in password_lower:
                warnings.append(f"Keyboard Walk: Detected horizontal keyboard walk pattern '{pattern}'.")
                return warnings
            rev_pattern = pattern[::-1]
            if rev_pattern in password_lower:
                warnings.append(f"Keyboard Walk: Detected reverse keyboard walk pattern '{rev_pattern}'.")
                return warnings

    return warnings


def analyze_password_weaknesses(password: str, dictionary: set[str] = None) -> list[str]:
    if not password:
        return []
        
    if dictionary is None:
        dictionary = FALLBACK_COMMON_PASSWORDS
        
    warnings = []
    
    is_dict, dict_warn = check_dictionary_match(password, dictionary)
    if is_dict:
        warnings.append(f"❌ {dict_warn}")
        
    seq_warnings = check_sequential_patterns(password)
    for w in seq_warnings:
        warnings.append(f"⚠️ {w}")
        
    walk_warnings = check_keyboard_walks(password)
    for w in walk_warnings:
        warnings.append(f"⚠️ {w}")
        
    return warnings

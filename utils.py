import hashlib

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

def check_hibp_breach(password: str) -> tuple[bool, int, str]:
    if not password:
        return False, 0, "No input provided."

    if not REQUESTS_AVAILABLE:
        return False, 0, "Offline Mode (requests library not installed)."

    try:
        sha1_hash = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()
        prefix = sha1_hash[:5]
        suffix = sha1_hash[5:]
        
        url = f"https://api.pwnedpasswords.com/range/{prefix}"
        response = requests.get(url, timeout=3.0)
        
        if response.status_code != 200:
            return False, 0, f"API Error (HTTP {response.status_code})"
            
        lines = response.text.splitlines()
        for line in lines:
            if ":" in line:
                resp_suffix, count_str = line.split(":")
                if resp_suffix.strip() == suffix:
                    count = int(count_str.strip())
                    return True, count, f"Found in breach database! Exposed {count:,} times."
                    
        return False, 0, "Not found in breach database."
        
    except requests.exceptions.RequestException as e:
        return False, 0, f"API Offline (Connection error)"
    except Exception as e:
        return False, 0, f"Error: {str(e)}"


def format_crack_time(seconds: float) -> str:
    if seconds < 0.001:
        return "Under 1 millisecond"
    elif seconds < 1:
        return "Less than a second"
    elif seconds < 60:
        return f"{int(seconds)} seconds"
    elif seconds < 3600:
        return f"{int(seconds / 60)} minutes"
    elif seconds < 86400:
        return f"{int(seconds / 3600)} hours"
    elif seconds < 31536000:
        return f"{int(seconds / 86400)} days"
    elif seconds < 3153600000:
        return f"{int(seconds / 31536000):,} years"
    else:
        return f"{int(seconds / 31536000):,} centuries"

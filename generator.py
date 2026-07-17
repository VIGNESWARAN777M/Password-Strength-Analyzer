import secrets
import string

def generate_secure_password(
    length: int = 16,
    include_upper: bool = True,
    include_lower: bool = True,
    include_digits: bool = True,
    include_special: bool = True,
    exclude_ambiguous: bool = False
) -> str:
    if length < 4:
        raise ValueError("Password length must be at least 4 characters for adequate pool distribution.")

    upper_pool = string.ascii_uppercase
    lower_pool = string.ascii_lowercase
    digits_pool = string.digits
    special_pool = string.punctuation

    if exclude_ambiguous:
        ambiguous_chars = "l1O0I|"
        for char in ambiguous_chars:
            upper_pool = upper_pool.replace(char, "")
            lower_pool = lower_pool.replace(char, "")
            digits_pool = digits_pool.replace(char, "")
            special_pool = special_pool.replace(char, "")

    active_pools = []
    collective_pool = ""

    if include_upper:
        active_pools.append(upper_pool)
        collective_pool += upper_pool
    if include_lower:
        active_pools.append(lower_pool)
        collective_pool += lower_pool
    if include_digits:
        active_pools.append(digits_pool)
        collective_pool += digits_pool
    if include_special:
        active_pools.append(special_pool)
        collective_pool += special_pool

    if not active_pools:
        raise ValueError("At least one character set must be selected to generate a password.")

    if length < len(active_pools):
        raise ValueError(f"Password length ({length}) is too short for the {len(active_pools)} active pools selected.")

    password_chars = []
    for pool in active_pools:
        password_chars.append(secrets.choice(pool))

    remaining_length = length - len(password_chars)
    for _ in range(remaining_length):
        password_chars.append(secrets.choice(collective_pool))

    secure_shuffled = sorted(password_chars, key=lambda char: secrets.randbelow(1000000000))

    return "".join(secure_shuffled)

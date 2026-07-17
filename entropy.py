import math
import string

def calculate_pool_size(password: str) -> int:
    pool_size = 0
    has_lowercase = False
    has_uppercase = False
    has_digits = False
    has_special = False
    has_other = False

    for char in password:
        if char.islower():
            has_lowercase = True
        elif char.isupper():
            has_uppercase = True
        elif char.isdigit():
            has_digits = True
        elif char in string.punctuation:
            has_special = True
        else:
            has_other = True

    if has_lowercase:
        pool_size += 26
    if has_uppercase:
        pool_size += 26
    if has_digits:
        pool_size += 10
    if has_special:
        pool_size += 33
    if has_other:
        pool_size += 10

    return pool_size


def get_entropy_category(entropy_bits: float) -> str:
    if entropy_bits < 28:
        return "Very Weak"
    elif entropy_bits < 40:
        return "Weak"
    elif entropy_bits < 60:
        return "Moderate"
    elif entropy_bits < 80:
        return "Strong"
    else:
        return "Very Strong"


def calculate_entropy(password: str) -> tuple[float, str]:
    if not password:
        return 0.0, "Very Weak"
        
    length = len(password)
    pool_size = calculate_pool_size(password)
    
    entropy_bits = length * math.log2(pool_size)
    category = get_entropy_category(entropy_bits)
    
    return round(entropy_bits, 2), category

import os
import string
from flask import Flask, jsonify, request, render_template

# Import logic engines
from entropy import calculate_entropy, calculate_pool_size
from generator import generate_secure_password
from analyzer import analyze_password_weaknesses
from utils import check_hibp_breach, format_crack_time

app = Flask(__name__)

# Route: Main Dashboard Page
@app.route("/")
def index():
    return render_template("index.html")


# Route: Real-Time Password Complexity Analyzer
@app.route("/api/analyze", methods=["POST"])
def analyze_password():
    data = request.get_json() or {}
    password = data.get("password", "")
    
    if not password:
        return jsonify({
            "entropy": 0.00,
            "pool_size": 0,
            "category": "Very Weak",
            "score": 0,
            "crack_time": "Instantaneous",
            "vulnerabilities": []
        })

    # 1. Math Analysis (entropy.py)
    entropy_val, category = calculate_entropy(password)
    pool = calculate_pool_size(password)

    # 2. Time-to-Crack calculations (utils.py)
    # Estimate based on standard GPU mining cluster running 100 billion guesses/sec
    gpu_guesses_per_sec = 100_000_000_000
    total_possibilities = 2 ** (entropy_val - 1) if entropy_val > 0 else 0
    crack_time_seconds = total_possibilities / gpu_guesses_per_sec if total_possibilities > 0 else 0
    crack_time_readable = format_crack_time(crack_time_seconds)

    # 3. Local pattern analysis (analyzer.py)
    vulnerabilities = analyze_password_weaknesses(password)

    # 4. Score formulation (0-100)
    entropy_points = min(50, int((entropy_val / 80) * 50))
    length_points = min(20, len(password) * 1.5)
    
    # Pool points
    pool_points = 0
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in string.punctuation for c in password)
    if has_lower: pool_points += 5
    if has_upper: pool_points += 5
    if has_digit: pool_points += 10
    if has_special: pool_points += 10
    
    base_score = int(entropy_points + length_points + pool_points)
    
    # Deductions for pattern warnings
    deductions = len(vulnerabilities) * 15
    
    # Check if this request includes breach validation override
    is_leaked = data.get("is_leaked", False)
    if is_leaked:
        deductions += 90
        
    score = max(0, min(100, base_score - deductions))

    # Formulate output structure
    return jsonify({
        "entropy": round(entropy_val, 2),
        "pool_size": pool,
        "category": category,
        "score": score,
        "crack_time": crack_time_readable,
        "vulnerabilities": vulnerabilities
    })


# Route: Privacy-preserving Leak checker
@app.route("/api/check-breach", methods=["POST"])
def check_breach():
    data = request.get_json() or {}
    password = data.get("password", "")
    
    if not password:
        return jsonify({
            "is_leaked": False,
            "count": 0,
            "message": "No password provided."
        })
        
    is_leaked, count, message = check_hibp_breach(password)
    
    return jsonify({
        "is_leaked": is_leaked,
        "count": count,
        "message": message
    })


# Route: Cryptographically secure password generator
@app.route("/api/generate", methods=["POST"])
def generate_password():
    data = request.get_json() or {}
    length = int(data.get("length", 16))
    include_upper = bool(data.get("include_upper", True))
    include_lower = bool(data.get("include_lower", True))
    include_digits = bool(data.get("include_digits", True))
    include_special = bool(data.get("include_special", True))
    exclude_ambiguous = bool(data.get("exclude_ambiguous", False))
    
    try:
        password = generate_secure_password(
            length=length,
            include_upper=include_upper,
            include_lower=include_lower,
            include_digits=include_digits,
            include_special=include_special,
            exclude_ambiguous=exclude_ambiguous
        )
        return jsonify({
            "success": True,
            "password": password
        })
    except ValueError as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400


if __name__ == "__main__":
    # Support standard cloud port binding (GCP, Render, Railway bind to PORT env)
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=True)

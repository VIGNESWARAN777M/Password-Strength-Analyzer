document.addEventListener("DOMContentLoaded", () => {
    // DOM Elements - Inputs
    const passwordInput = document.getElementById("passwordInput");
    const showPasswordCheckbox = document.getElementById("showPasswordCheckbox");
    const togglePasswordVisibility = document.getElementById("togglePasswordVisibility");
    const btnAnalyze = document.getElementById("btnAnalyze");
    const btnClear = document.getElementById("btnClear");
    
    // DOM Elements - Generator
    const genLength = document.getElementById("genLength");
    const lengthDisplay = document.getElementById("lengthDisplay");
    const genUpper = document.getElementById("genUpper");
    const genLower = document.getElementById("genLower");
    const genDigits = document.getElementById("genDigits");
    const genSpecial = document.getElementById("genSpecial");
    const genAmbiguous = document.getElementById("genAmbiguous");
    const btnGenerate = document.getElementById("btnGenerate");

    // DOM Elements - Displays
    const gaugeProgress = document.getElementById("gaugeProgress");
    const gaugeScore = document.getElementById("gaugeScore");
    const gaugeLabel = document.getElementById("gaugeLabel");
    
    const entropyValue = document.getElementById("entropyValue");
    const poolSize = document.getElementById("poolSize");
    const crackTime = document.getElementById("crackTime");
    const breachStatus = document.getElementById("breachStatus");
    
    const strengthLabel = document.getElementById("strengthLabel");
    const suggestionsArea = document.getElementById("suggestionsArea");

    // State Variables
    let isLeaked = false;
    let leakCount = 0;
    let typingTimer = null;
    const debounceDelay = 200; // ms

    // --- Dynamic UI Render Helpers ---
    
    function updateRadialGauge(score) {
        // SVG Circumference is 2 * pi * r (2 * 3.14159 * 50 = 314.16)
        const circumference = 314.16;
        const offset = circumference - (circumference * (score / 100));
        
        gaugeProgress.style.strokeDashoffset = offset;
        gaugeScore.textContent = score;

        // Apply Color and text categorization based on score
        let color = "#94a3b8"; // Muted Default
        let label = "IDLE";
        
        // Remove existing color classes
        gaugeLabel.className = "gauge-label-txt";
        
        if (score > 0) {
            if (score < 25) {
                color = "#ff2d55"; // VWeak Crimson
                label = "CRITICAL";
                gaugeLabel.classList.add("text-danger");
            } else if (score < 50) {
                color = "#ff9500"; // Weak Orange
                label = "WEAK";
                gaugeLabel.classList.add("text-warning");
            } else if (score < 75) {
                color = "#ffcc00"; // Medium Yellow
                label = "MODERATE";
                gaugeLabel.classList.add("text-medium");
            } else if (score < 90) {
                color = "#34c759"; // Strong Green
                label = "STRONG";
                gaugeLabel.classList.add("text-success");
            } else {
                color = "#00e676"; // VStrong Matrix Green
                label = "SECURE";
                gaugeLabel.classList.add("text-vstrong");
            }
        }
        
        gaugeProgress.style.stroke = color;
        gaugeLabel.textContent = label;
    }

    function updateStrengthMeter(level) {
        const segments = [
            document.getElementById("seg1"),
            document.getElementById("seg2"),
            document.getElementById("seg3"),
            document.getElementById("seg4"),
            document.getElementById("seg5")
        ];
        
        // Reset segments background
        segments.forEach(seg => {
            seg.style.backgroundColor = "var(--color-border)";
        });
        
        strengthLabel.className = "segment-level-lbl";
        
        let color = "var(--color-border)";
        let label = "IDLE";
        
        if (level >= 1) {
            segments[0].style.backgroundColor = "var(--color-vweak)";
            label = "VERY WEAK";
            strengthLabel.classList.add("text-danger");
        }
        if (level >= 2) {
            segments[1].style.backgroundColor = "var(--color-weak)";
            label = "WEAK";
            strengthLabel.classList.add("text-warning");
        }
        if (level >= 3) {
            segments[2].style.backgroundColor = "var(--color-medium)";
            label = "MEDIUM";
            strengthLabel.classList.add("text-medium");
        }
        if (level >= 4) {
            segments[3].style.backgroundColor = "var(--color-strong)";
            label = "STRONG";
            strengthLabel.classList.add("text-success");
        }
        if (level >= 5) {
            segments[4].style.backgroundColor = "var(--color-vstrong)";
            label = "VERY SECURE";
            strengthLabel.classList.add("text-vstrong");
        }
        
        if (level === 0) {
            strengthLabel.classList.add("text-muted");
        }
        
        strengthLabel.textContent = label;
    }

    function updateSuggestions(warnings, passwordLength) {
        suggestionsArea.innerHTML = "";
        
        if (passwordLength === 0) {
            suggestionsArea.innerHTML = '<div class="log-line log-normal">System Idle. Please enter a password above or click \'Generate Password\' to initiate security telemetry analysis.</div>';
            return;
        }

        // Add standard length notice
        if (passwordLength < 8) {
            const line = document.createElement("div");
            line.className = "log-line log-danger";
            line.textContent = "❌ CRITICAL: Password length is extremely short (under 8 chars).";
            suggestionsArea.appendChild(line);
        } else {
            const line = document.createElement("div");
            line.className = "log-line log-success";
            line.textContent = "✔️ PASS: Password meets standard length rules.";
            suggestionsArea.appendChild(line);
        }

        // Add HIBP exposure check alert if applicable
        if (isLeaked) {
            const line = document.createElement("div");
            line.className = "log-line log-danger";
            line.textContent = `❌ BREACH ERROR: Found in threat leak database! Exposed ${leakCount.toLocaleString()} times.`;
            suggestionsArea.appendChild(line);
        }

        // Add heuristic warnings
        warnings.forEach(warn => {
            const line = document.createElement("div");
            if (warn.startsWith("❌")) {
                line.className = "log-line log-danger";
            } else if (warn.startsWith("⚠️")) {
                line.className = "log-line log-warning";
            } else {
                line.className = "log-line log-normal";
            }
            line.textContent = warn;
            suggestionsArea.appendChild(line);
        });

        // Add success log if no warnings found
        if (warnings.length === 0 && !isLeaked && passwordLength >= 8) {
            const line = document.createElement("div");
            line.className = "log-line log-success";
            line.textContent = "✔️ SUCCESS: Cryptographic telemetry meets high compliance standards.";
            suggestionsArea.appendChild(line);
        }
    }

    // --- Core API Integration Functions ---

    function runLocalAnalysis() {
        const password = passwordInput.value;
        
        if (!password) {
            clearDashboardData();
            return;
        }

        fetch("/api/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                password: password,
                is_leaked: isLeaked
            })
        })
        .then(res => res.json())
        .then(data => {
            // Update Text statistics
            entropyValue.textContent = `${data.entropy.toFixed(2)} bits`;
            poolSize.textContent = `${data.pool_size} characters`;
            crackTime.textContent = `${data.crack_time} (GPU)`;

            // Update score radial indicator
            updateRadialGauge(data.score);

            // Compute visual segment tier (1 to 5)
            let level = 0;
            if (data.score > 0) {
                if (data.score < 25) level = 1;
                else if (data.score < 50) level = 2;
                else if (data.score < 75) level = 3;
                else if (data.score < 90) level = 4;
                else level = 5;
            }
            updateStrengthMeter(level);

            // Update logger box
            updateSuggestions(data.vulnerabilities, password.length);
        })
        .catch(err => {
            console.error("Analysis API failure: ", err);
        });
    }

    function runBreachAnalysis() {
        const password = passwordInput.value;
        if (!password) return;

        breachStatus.textContent = "SEARCHING...";
        breachStatus.className = "stat-value monospace text-medium";

        fetch("/api/check-breach", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ password: password })
        })
        .then(res => res.json())
        .then(data => {
            isLeaked = data.is_leaked;
            leakCount = data.count;

            if (isLeaked) {
                breachStatus.textContent = `COMPROMISED (Found ${leakCount.toLocaleString()} times)`;
                breachStatus.className = "stat-value monospace text-danger";
            } else {
                if (data.message.includes("Offline") || data.message.includes("Error")) {
                    breachStatus.textContent = data.message.toUpperCase();
                    breachStatus.className = "stat-value monospace text-warning";
                } else {
                    breachStatus.textContent = "SECURE (0 leaks found)";
                    breachStatus.className = "stat-value monospace text-success";
                }
            }

            // Run re-analysis local call to incorporate HIBP leak point deductions
            runLocalAnalysis();
        })
        .catch(err => {
            console.error("Breach API failure: ", err);
            breachStatus.textContent = "API OFFLINE";
            breachStatus.className = "stat-value monospace text-warning";
        });
    }

    function generatePassword() {
        const payload = {
            length: parseInt(genLength.value),
            include_upper: genUpper.checked,
            include_lower: genLower.checked,
            include_digits: genDigits.checked,
            include_special: genSpecial.checked,
            exclude_ambiguous: genAmbiguous.checked
        };

        fetch("/api/generate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        })
        .then(res => {
            if (!res.ok) {
                return res.json().then(errData => { throw new Error(errData.error); });
            }
            return res.json();
        })
        .then(data => {
            if (data.success) {
                // Clear any leftover leak states for the new password
                isLeaked = false;
                leakCount = 0;
                breachStatus.textContent = "UNKNOWN / IDLE";
                breachStatus.className = "stat-value monospace text-muted";

                passwordInput.value = data.password;
                runLocalAnalysis();
            }
        })
        .catch(err => {
            suggestionsArea.innerHTML = `<div class="log-line log-danger">❌ GENERATOR ERROR: ${err.message}</div>`;
        });
    }

    function clearDashboardData() {
        passwordInput.value = "";
        isLeaked = false;
        leakCount = 0;
        
        entropyValue.textContent = "0.00 bits";
        poolSize.textContent = "0 characters";
        crackTime.textContent = "Instantaneous (GPU)";
        
        breachStatus.textContent = "UNKNOWN / IDLE";
        breachStatus.className = "stat-value monospace text-muted";
        
        updateRadialGauge(0);
        updateStrengthMeter(0);
        updateSuggestions([], 0);
    }

    // --- Input Event Bindings & Listeners ---

    // Real-Time Debounced Keypress Listener
    passwordInput.addEventListener("input", () => {
        // Clear HIBP breach state instantly upon typing modifications
        isLeaked = false;
        leakCount = 0;
        breachStatus.textContent = "UNKNOWN / IDLE";
        breachStatus.className = "stat-value monospace text-muted";

        clearTimeout(typingTimer);
        typingTimer = setTimeout(runLocalAnalysis, debounceDelay);
    });

    // Toggle Masking Checkbox
    showPasswordCheckbox.addEventListener("change", () => {
        if (showPasswordCheckbox.checked) {
            passwordInput.type = "text";
            togglePasswordVisibility.textContent = "🙈";
        } else {
            passwordInput.type = "password";
            togglePasswordVisibility.textContent = "👁️";
        }
    });

    // Toggle Masking Button
    togglePasswordVisibility.addEventListener("click", () => {
        if (passwordInput.type === "password") {
            passwordInput.type = "text";
            showPasswordCheckbox.checked = true;
            togglePasswordVisibility.textContent = "🙈";
        } else {
            passwordInput.type = "password";
            showPasswordCheckbox.checked = false;
            togglePasswordVisibility.textContent = "👁️";
        }
    });

    // Slider display update
    genLength.addEventListener("input", (e) => {
        lengthDisplay.textContent = e.target.value;
    });

    // Button Triggers
    btnAnalyze.addEventListener("click", runBreachAnalysis);
    btnClear.addEventListener("click", clearDashboardData);
    btnGenerate.addEventListener("click", generatePassword);
});

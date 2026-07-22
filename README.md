# Responsive Password Strength Analyzer & Breach Monitor (Flask Web App)

A modern, responsive, cybersecurity-themed single-page web dashboard containerized with Docker and ready for cloud deployment. The application utilizes Flask for API routing and reuses Python engines for Shannon Entropy math, pattern analysis, and secure HIBP checks.

---

## Features
1. **Dynamic Dashboard UI:** A beautiful cyber-ops glassmorphic frontend built with responsive CSS grid templates for desktops, laptops, tablets, and smartphones.
2. **Shannon Entropy Gauge:** Calculates mathematical entropy values ($H = N \log_2 R$) in bits.
3. **Vulnerability Heuristics Logger:** Scans for QWERTY rows walk patterns, sequential progressions, duplicate runs, and parses leet-speak dictionary entries.
4. **Secure HIBP API Integration:** Queries the Have I Been Pwned database securely using k-Anonymity ranges.
5. **CSPRNG Generator:** Generates secure passwords via server-side cryptographically secure modules.
6. **Multi-cloud Deployable:** Ready for containerized deployment or WSGI Python hosting.



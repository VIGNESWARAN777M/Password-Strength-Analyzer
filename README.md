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

---

## Local Setup & Run

### Method 1: Local Python Environment
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the application:
   ```bash
   python app.py
   ```
3. Open browser preview at: `http://localhost:8080`

### Method 2: Local Docker Compose
1. Build and run container:
   ```bash
   docker compose up --build
   ```
2. Open browser preview at: `http://localhost:8080`

---

## Cloud Deployment Guide

### 1. Deploying to Render
- Create a new **Web Service** on Render.
- Connect your GitHub repository.
- **Settings:**
  - Build Command: `pip install -r requirements.txt`
  - Start Command: `gunicorn app:app` (Render automatically binds to port 10000; Flask's setup will adapt via the `$PORT` environment variable).
  - *Alternatively:* Select **Docker** environment type, and Render will build the project using the root `Dockerfile` automatically.

### 2. Deploying to Railway
- Create a new project on Railway.
- Connect your GitHub repository.
- Railway detects the `Dockerfile` automatically, builds the image, and deploys it on an exposed public URL. No manual start commands are required.

### 3. Deploying to Azure App Service
- Deploy via VS Code Azure extension or Azure CLI:
  ```bash
  az webapp up --name password-shield-analyzer --resource-group cybersecurity-rg --plan secure-web-plan --runtime "PYTHON|3.11"
  ```
- Azure detects `app.py` and runs it using gunicorn by default.

### 4. Deploying to Google Cloud (GCP Cloud Run)
- Build your container image using Google Artifact Registry:
  ```bash
  gcloud builds submit --tag gcr.io/[PROJECT_ID]/password-analyzer
  ```
- Deploy to Cloud Run:
  ```bash
  gcloud run deploy password-analyzer --image gcr.io/[PROJECT_ID]/password-analyzer --platform managed --allow-unauthenticated
  ```
- GCF Cloud Run reads the `EXPOSE 8080` parameter and routes environmental variables properly.

# Unsold Cargo Dashboard - Access & Deployment Guide

## 📋 Current Setup (Local Access)

### Running Locally
1. **Open Anaconda Prompt**
2. **Navigate to project directory:**
   ```powershell
   cd "C:\Users\Fred Asiedu\Desktop\python\pycharm\unsoldcargoes\unsoldcargoes"
   ```
3. **Run Streamlit:**
   ```powershell
   python -m streamlit run unsold_dashboard.py
   ```
4. **Access dashboard:**
   - Local URL: `http://localhost:8501`
   - Network URL: `http://192.168.x.x:8501` (accessible from other devices on your network)

---

## 🚀 Deployment Options

### Option 1: Streamlit Cloud (Recommended - Easiest)

**Pros:** Free, easy, automatic updates from GitHub

**Steps:**
1. **Create a GitHub account** (if you don't have one)
2. **Initialize Git repository:**
   ```powershell
   git init
   git add .
   git commit -m "Initial commit - Unsold Cargo Dashboard"
   ```
3. **Create a GitHub repository:**
   - Go to https://github.com/new
   - Name it (e.g., `unsold-cargo-dashboard`)
   - Don't initialize with README
   - Click "Create repository"
4. **Push your code:**
   ```powershell
   git remote add origin https://github.com/YOUR_USERNAME/unsold-cargo-dashboard.git
   git branch -M main
   git push -u origin main
   ```
5. **Deploy to Streamlit Cloud:**
   - Go to https://share.streamlit.io/
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Set main file: `unsold_dashboard.py`
   - Click "Deploy"

**⚠️ Important: Handle credentials securely**
- DON'T commit `.env` file to GitHub
- Use Streamlit Cloud's secrets management:
  - In Streamlit Cloud: Settings → Secrets
  - Add: `DATABASE_URL = "your_connection_string"`
- Or use environment variables in deployment settings

---

### Option 2: Deploy on Your Server/VPS

**Requirements:**
- Server with Python
- Public IP or domain name
- Port 8501 open

**Steps:**
1. **Copy files to server** (via SSH, FTP, etc.)
2. **Install dependencies:**
   ```bash
   pip install streamlit pandas plotly sqlalchemy psycopg2-binary python-dotenv
   ```
3. **Set up .env file** on server
4. **Run Streamlit:**
   ```bash
   streamlit run unsold_dashboard.py --server.port 8501 --server.address 0.0.0.0
   ```
5. **Use a process manager** (PM2, supervisor, systemd) to keep it running

---

### Option 3: Docker Container

**Benefits:** Consistent environment, easy deployment

**Create `Dockerfile`:**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "unsold_dashboard.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
```

**Deploy:**
```bash
docker build -t unsold-dashboard .
docker run -p 8501:8501 --env-file .env unsold-dashboard
```

---

## 🔐 Security Best Practices

### For Local Development:
- ✅ `.env` file is already in `.gitignore` (should be)
- ✅ Never commit credentials to Git

### For Deployment:
1. **Streamlit Cloud Secrets:**
   - Use Settings → Secrets in Streamlit Cloud
   - Add your `DATABASE_URL` there

2. **Environment Variables:**
   - Set `DATABASE_URL` in deployment environment
   - Never hardcode credentials

3. **Network Security:**
   - Use VPN for database access
   - Consider IP whitelisting
   - Use read-only database credentials (you're already doing this!)

---

## 📦 Files Needed for Deployment

### Required Files:
- ✅ `unsold_dashboard.py` - Main dashboard code
- ✅ `requirements.txt` - Python dependencies
- ✅ `.env` - Database credentials (NOT in Git, use secrets)

### Optional Files:
- `README.md` - Documentation
- `.gitignore` - To exclude `.env` and other sensitive files

---

## 🔗 Sharing the Dashboard

### Scenario 1: Team Members on Same Network
- Share the Network URL: `http://192.168.x.x:8501`
- They can access directly (if firewall allows)

### Scenario 2: Public Access (Streamlit Cloud)
- Share the Streamlit Cloud URL: `https://your-app-name.streamlit.app`
- Anyone with the link can access
- Control access via authentication (if needed)

### Scenario 3: Organization Access
- Deploy on internal server
- Use VPN or firewall rules
- Set up authentication if needed

---

## 💡 Tips

1. **For Streamlit Cloud:** Free tier is great for small teams
2. **For Enterprise:** Consider Streamlit Enterprise or self-hosted
3. **Monitoring:** Use Streamlit Cloud analytics or add custom logging
4. **Updates:** Push to GitHub → Auto-deploys on Streamlit Cloud
5. **Backup:** Keep local copy and Git repository


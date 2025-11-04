# 🚀 Quick Guide: How to Share Your Dashboard

## Option 1: Streamlit Cloud (Recommended - Free & Easy)

### Quick Steps:

1. **Create a GitHub repository:**
   ```powershell
   # In your project directory
   git init
   git add .
   git commit -m "Initial commit - Unsold Cargo Dashboard"
   ```
   
2. **Push to GitHub:**
   - Go to https://github.com/new
   - Create a new repository (e.g., `unsold-cargo-dashboard`)
   - Copy the repository URL
   - Run:
   ```powershell
   git remote add origin https://github.com/YOUR_USERNAME/unsold-cargo-dashboard.git
   git branch -M main
   git push -u origin main
   ```

3. **Deploy to Streamlit Cloud:**
   - Go to https://share.streamlit.io/
   - Sign in with GitHub
   - Click "New app"
   - Select your repository and branch (`main`)
   - Set main file: `unsold_dashboard.py`
   - Click "Deploy"

4. **Set up database credentials:**
   - In Streamlit Cloud: Settings → Secrets
   - Add this:
   ```
   DATABASE_URL = "your_database_connection_string_here"
   ```
   - Click "Save"

5. **Share the URL:**
   - Your dashboard will be available at: `https://your-app-name.streamlit.app`
   - Share this URL with anyone!

**✅ Benefits:**
- Free hosting
- Public URL (or private with authentication)
- Auto-updates when you push to GitHub
- No server management needed

---

## Option 2: Share on Local Network (Quick & Temporary)

If you just want to share with people on your same network:

1. **Find your IP address:**
   ```powershell
   ipconfig
   # Look for IPv4 Address (e.g., 192.168.1.100)
   ```

2. **Run Streamlit with network access:**
   ```powershell
   python -m streamlit run unsold_dashboard.py --server.address 0.0.0.0 --server.port 8501
   ```

3. **Share the URL:**
   - Share: `http://192.168.1.100:8501` (replace with your IP)
   - People on your network can access it

**⚠️ Limitations:**
- Only works on same network (WiFi/LAN)
- Your computer must stay on
- Less secure (local network only)

---

## Option 3: Deploy on Your Own Server

If you have a server/VPS with public IP:

1. **Copy files to server** (via SSH, FTP, etc.)
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Set up .env file** on server with database credentials
4. **Run with process manager:**
   ```bash
   # Using PM2 (recommended)
   npm install -g pm2
   pm2 start "streamlit run unsold_dashboard.py --server.port 8501 --server.address 0.0.0.0" --name unsold-dashboard
   pm2 save
   pm2 startup  # Auto-start on server reboot
   ```

**✅ Benefits:**
- Full control
- Can use custom domain
- More secure (can add authentication)

---

## 🔐 Security Checklist

Before sharing publicly:

- ✅ `.env` file is in `.gitignore` (already done)
- ✅ Use Streamlit Cloud Secrets for database credentials (don't commit to Git)
- ✅ Database credentials are read-only (already configured)
- ✅ Consider adding authentication if needed (Streamlit Cloud has options)

---

## 📝 Quick Reference

**For most users:** Use **Streamlit Cloud** (Option 1) - it's the easiest!

**For immediate local sharing:** Use **Local Network** (Option 2)

**For enterprise/private:** Use **Own Server** (Option 3)

---

## 🆘 Need Help?

- Streamlit Cloud docs: https://docs.streamlit.io/streamlit-cloud
- GitHub setup: https://docs.github.com/en/get-started/quickstart
- Database connection issues: Check VPN and firewall settings


# Quick GitHub Setup for Streamlit Cloud

## Step 1: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `unsold-cargo-dashboard` (or any name you prefer)
3. Choose: **Private** (recommended for sensitive data) or **Public**
4. Don't initialize with README
5. Click "Create repository"

## Step 2: Push Your Code to GitHub

Open PowerShell/Command Prompt in your project directory and run:

```powershell
# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - Unsold Cargo Dashboard"

# Add your GitHub repository as remote (replace YOUR_USERNAME and REPO_NAME)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 3: Deploy on Streamlit Cloud

1. Go back to Streamlit Cloud deployment page
2. **Repository:** Enter `YOUR_USERNAME/REPO_NAME` (e.g., `fredasiedu/unsold-cargo-dashboard`)
3. **Branch:** Enter `main`
4. **Main file path:** Enter `unsold_dashboard.py`
5. Click "Deploy"

## Step 4: Add Database Credentials

After deployment:
1. Go to your app settings in Streamlit Cloud
2. Click "Secrets" (or "Settings" → "Secrets")
3. Add:
   ```
   DATABASE_URL = "your_database_connection_string_here"
   ```
4. Save and redeploy

Your dashboard will be live at: `https://your-app-name.streamlit.app`


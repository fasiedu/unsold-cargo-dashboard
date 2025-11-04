# Step-by-Step: Push Code to GitHub

## Step 1: Install Git (if not installed)
Download from: https://git-scm.com/download/win
Install with default settings, then restart PowerShell.

## Step 2: Open PowerShell in Your Project Directory
Navigate to: `C:\Users\Fred Asiedu\Desktop\python\pycharm\unsoldcargoes\unsoldcargoes`

## Step 3: Initialize Git Repository (if not already done)
```powershell
git init
```

## Step 4: Add All Files
```powershell
git add .
```

## Step 5: Commit Files
```powershell
git commit -m "Initial commit - Unsold Cargo Dashboard"
```

## Step 6: Connect to GitHub Repository
```powershell
git remote add origin https://github.com/fasiedu/unsold-cargo-dashboard.git
```

## Step 7: Set Main Branch
```powershell
git branch -M main
```

## Step 8: Push to GitHub
```powershell
git push -u origin main
```

**Note:** You'll be prompted for your GitHub username and password/token.
- Username: `fasiedu`
- Password: Use a Personal Access Token (not your password)
  - Get one here: https://github.com/settings/tokens
  - Create token with `repo` permissions

---

## Alternative: Use GitHub Desktop (Easier GUI)

1. Download GitHub Desktop: https://desktop.github.com/
2. Sign in with your GitHub account
3. Click "File" → "Add Local Repository"
4. Select your project folder
5. Click "Publish repository" to push to GitHub

This is easier if you're not comfortable with command line!


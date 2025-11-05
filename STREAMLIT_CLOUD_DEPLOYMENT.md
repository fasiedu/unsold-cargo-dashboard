# 🚀 Streamlit Cloud Deployment Guide

## Prerequisites

1. **GitHub Repository**: Your code must be in a GitHub repository
2. **Streamlit Cloud Account**: Sign up at [share.streamlit.io](https://share.streamlit.io)
3. **Database Access**: Ensure your RDS database allows connections from Streamlit Cloud IPs

---

## Step-by-Step Deployment

### 1. Push Your Code to GitHub

If you haven't already:

```bash
git add .
git commit -m "Initial commit - Unsold Cargo Dashboard"
git push origin main
```

### 2. Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click **"New app"**
3. Connect your GitHub account if needed
4. Fill in:
   - **Repository**: `your-username/your-repo-name`
   - **Branch**: `main`
   - **Main file path**: `unsold_dashboard.py`
5. Click **"Deploy"**

### 3. Set Up Database Secrets

**CRITICAL**: After deployment, you MUST add your database credentials:

1. Go to your app's **Settings** (⚙️ icon in top right)
2. Click **"Secrets"** in the left sidebar
3. Add the following:

```toml
DATABASE_URL = "postgresql://username:password@hostname:5432/database?sslmode=require"
```

**Important Notes:**
- Replace `username`, `password`, `hostname`, and `database` with your actual values
- Include `?sslmode=require` at the end for AWS RDS
- The connection string should match your `.env` file format

### 4. Configure Database Security Group

Your AWS RDS security group must allow connections from Streamlit Cloud:

1. Go to AWS RDS Console
2. Select your database instance
3. Click **"Modify"**
4. Go to **"Connectivity"** → **"Security groups"**
5. Edit the security group inbound rules:
   - **Type**: PostgreSQL
   - **Port**: 5432
   - **Source**: `0.0.0.0/0` (allows from anywhere)
     - OR restrict to Streamlit Cloud IPs (check Streamlit docs for current IPs)

**Security Note**: Using `0.0.0.0/0` allows connections from anywhere. For production, consider:
- Using a VPN
- Restricting to specific IP ranges
- Using AWS security groups with specific rules

---

## Troubleshooting

### Connection Timeout Error

**Problem**: `timeout expired` error

**Solutions**:
1. ✅ Check that `DATABASE_URL` is set in Streamlit Secrets
2. ✅ Verify RDS security group allows connections
3. ✅ Ensure connection string includes `?sslmode=require`
4. ✅ Check database is running and accessible
5. ✅ Verify username/password are correct

### Database URL Not Found

**Problem**: "DATABASE_URL not found" error

**Solution**: 
- Make sure you've added `DATABASE_URL` to Streamlit Secrets (not just `.env` file)
- The `.env` file is NOT deployed to Streamlit Cloud for security reasons

### Connection Refused

**Problem**: Connection refused errors

**Solutions**:
1. Check RDS security group inbound rules
2. Verify database is publicly accessible (if using public endpoint)
3. Check VPC/subnet configurations
4. Ensure database is not in maintenance mode

---

## Security Best Practices

1. **Never commit `.env` file** - It's already in `.gitignore`
2. **Use Streamlit Secrets** - Don't hardcode credentials
3. **Restrict Database Access** - Limit RDS security group to specific IPs when possible
4. **Use SSL** - Always include `sslmode=require` for RDS connections
5. **Rotate Credentials** - Change database passwords periodically

---

## File Structure

Your repository should have:

```
your-repo/
├── unsold_dashboard.py    # Main dashboard file
├── requirements.txt        # Python dependencies
├── .gitignore             # Ignores .env file
└── README.md              # Optional documentation
```

---

## Testing Deployment

After deployment:

1. ✅ App loads without errors
2. ✅ Can see sidebar filters
3. ✅ Database connection works (no timeout errors)
4. ✅ Charts and tables display correctly
5. ✅ Filters update data correctly

---

## Need Help?

- Streamlit Cloud Docs: https://docs.streamlit.io/streamlit-cloud
- Streamlit Community: https://discuss.streamlit.io
- AWS RDS Docs: https://docs.aws.amazon.com/rds/


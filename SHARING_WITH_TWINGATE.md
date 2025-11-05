# 🌐 Sharing Dashboard with Colleague (Twingate Setup)

## Option 1: Streamlit Cloud (Easiest - Recommended)

**Best for:** Quick sharing, works across countries

### Steps:
1. **Deploy to Streamlit Cloud** (see `STREAMLIT_CLOUD_DEPLOYMENT.md`)
2. **Share the URL** with your colleague
3. **Database Access:** Ensure your AWS RDS security group allows connections from Streamlit Cloud IPs

**Pros:**
- ✅ Works from anywhere (no VPN needed)
- ✅ No server management
- ✅ Automatic updates from GitHub

**Cons:**
- ⚠️ Requires database to be publicly accessible (or use Streamlit Cloud's allowed IPs)
- ⚠️ Need to configure RDS security group

---

## Option 2: Twingate Access to Your Local Machine

**Best for:** Secure access, keeping data internal

### Setup Steps:

1. **Configure Twingate Resource:**
   - In Twingate admin console, create a new resource:
     - **Name:** `Unsold Cargo Dashboard`
     - **Resource Type:** TCP
     - **Address:** `localhost` (or your machine's local IP)
     - **Port:** `8501`

2. **Run Streamlit on Your Machine:**
   ```powershell
   cd "C:\Users\Fred Asiedu\Desktop\python\pycharm\unsoldcargoes\unsoldcargoes"
   python -m streamlit run unsold_dashboard.py --server.address 0.0.0.0 --server.port 8501
   ```

3. **Share Twingate Resource:**
   - Assign the resource to your colleague in Twingate
   - They connect via Twingate and access: `http://localhost:8501` (or the Twingate resource URL)

**Pros:**
- ✅ Keeps database internal (no public access needed)
- ✅ Secure via Twingate
- ✅ Full control

**Cons:**
- ⚠️ Your machine must be running
- ⚠️ Requires Twingate admin access

---

## Option 3: Server Accessible via Twingate

**Best for:** Dedicated server, always available

### Setup Steps:

1. **Deploy to Server/VM:**
   - Install Streamlit on a server accessible via Twingate
   - Copy your dashboard files
   - Install dependencies: `pip install -r requirements.txt`
   - Run: `streamlit run unsold_dashboard.py --server.address 0.0.0.0 --server.port 8501`

2. **Configure Twingate:**
   - Create Twingate resource pointing to server IP:Port
   - Assign to your colleague

3. **Configure Database Access:**
   - Ensure server can access database (via Twingate or direct connection)

**Pros:**
- ✅ Always available (no need for your machine to be on)
- ✅ Secure via Twingate
- ✅ Can handle multiple users

**Cons:**
- ⚠️ Requires a server/VM
- ⚠️ More setup required

---

## Option 4: Twingate Connector + Local Sharing

**Best for:** Temporary sharing, testing

### Steps:

1. **Run Streamlit locally:**
   ```powershell
   python -m streamlit run unsold_dashboard.py --server.address 0.0.0.0
   ```

2. **Find your local IP:**
   ```powershell
   ipconfig
   ```
   Look for IPv4 address (e.g., `192.168.1.114`)

3. **Share via Twingate:**
   - If Twingate allows resource sharing, create a resource for your IP:8501
   - Or use Twingate's internal DNS if configured

---

## Quick Setup Checklist

### For Streamlit Cloud:
- [ ] Push code to GitHub
- [ ] Deploy on Streamlit Cloud
- [ ] Add `DATABASE_URL` to Streamlit Secrets
- [ ] Configure RDS security group to allow Streamlit Cloud IPs
- [ ] Share URL with colleague

### For Twingate Local Access:
- [ ] Ensure Streamlit runs on `0.0.0.0` (not just localhost)
- [ ] Create Twingate resource for port 8501
- [ ] Assign resource to colleague
- [ ] Share connection details

### For Twingate Server:
- [ ] Set up server/VM
- [ ] Install Streamlit and dependencies
- [ ] Configure database access
- [ ] Create Twingate resource
- [ ] Test connection

---

## Troubleshooting

### Can't access via Twingate?
- Check Twingate resource configuration (IP, port)
- Verify Streamlit is running on `0.0.0.0` not `localhost`
- Check firewall rules on your machine/server
- Verify colleague has access to the Twingate resource

### Database connection issues?
- Ensure database is accessible from where Streamlit runs
- Check security groups/firewall rules
- Verify `.env` file or Streamlit Secrets are configured correctly

### Port conflicts?
- Change port: `streamlit run unsold_dashboard.py --server.port 8502`
- Update Twingate resource with new port

---

## Security Notes

- ✅ Twingate provides secure access without exposing services publicly
- ✅ Database credentials stay secure (in `.env` or Streamlit Secrets)
- ✅ Use Twingate access policies to control who can access
- ⚠️ Don't commit `.env` file to GitHub
- ⚠️ Use strong passwords for database access


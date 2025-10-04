# Quick Start Guide

## 🎮 Easiest Way: Launch the App

```bash
python3 app.py
# or
./start
```

**Visual interface with menus, CSV browser, and safety confirmations!**

---

## ✅ Setup Complete

Your LinkedIn automation CLI is ready! Here's what was installed:

### Files Created
- ✅ `runner.py` - Main CLI (240 lines)
- ✅ `config.yaml` - Your defaults
- ✅ `.env` - Credentials file (edit this!)
- ✅ `requirements.txt` - Python deps (installed)
- ✅ `inb/` - Core automation library (cloned)
- ✅ `sample_contacts.csv` - Example CSV for messaging

## 🚀 First Run (Safe Mode)

### 1. Edit your credentials
```bash
# Open .env and add your LinkedIn login
nano .env
```

### 2. Test with dry-run (no network calls)
```bash
# Test connection search
python3 runner.py connect --dry-run

# Test messaging
python3 runner.py message sample_contacts.csv --dry-run

# Test cookie refresh
python3 runner.py refresh-cookies --dry-run
```

### 3. Customize your search
Edit `config.yaml` to change:
- Search keyword (default: "CRE leasing director")
- Daily limits (invites: 20, messages: 30)
- Message template
- Delay timing

## 📝 Real Usage Examples

### Send connection requests (keyword search)
```bash
python3 runner.py connect --keyword "Product Manager" --limit 10
```

### Send connection requests to specific URLs ⭐ NEW
```bash
# Create CSV: profile_url,first_name,company
python3 runner.py connect-csv targets.csv

# Test first
python3 runner.py connect-csv targets.csv --dry-run
```

### Message contacts from CSV
```bash
# Create your CSV with: profile_url,first_name,message
python3 runner.py message my_contacts.csv
```

### Fix expired session
```bash
python3 runner.py refresh-cookies
```

## ⚠️ Known Issues

**inb dependencies installation failed?**
- This is due to `grpcio` compatibility with Python 3.9/Cython
- You can still use `--dry-run` mode to test the wrapper
- For full functionality, try:
  - Using Python 3.11+ in a virtual environment
  - Running in Docker (see README for command)
  - Installing dependencies individually

**To fix, try:**
```bash
# Create virtual environment with newer Python
python3.11 -m venv venv
source venv/bin/activate
pip install -r inb/requirements.txt
```

## 🎯 Next Steps

1. **Edit `.env`** with real credentials
2. **Test with `--dry-run`** first
3. **Start small** (5-10 invites) to test behavior
4. **Monitor `logs/`** for activity tracking
5. **Respect LinkedIn limits** to avoid account issues

## 📊 View Logs

```bash
# See all actions
cat logs/actions.csv

# See errors only
cat logs/errors.csv
```

## 🛡️ Safety Features Active

✅ Random 25-65s delays between actions  
✅ Max 5 invites/hour, 20/day  
✅ Max 30 messages/day  
✅ Security challenge detection  
✅ Ctrl-C graceful shutdown  
✅ All actions logged to CSV  

---

**Ready to go!** Start with `python3 runner.py connect --dry-run`

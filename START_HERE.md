# 🚀 START HERE - Simple Interface

## ✅ Crash Test Passed!

Your CSV file "Leasing Directors _ 700 - Sheet2.csv" with 700+ LinkedIn URLs was successfully tested and works perfectly!

---

## 🎮 NEW: Simple App Interface

### Launch the App

```bash
python3 app.py
```

**What you get:**
- 📋 **Visual menu** - No commands to remember
- 🔍 **CSV file browser** - Auto-detects all CSV files
- 👁️ **Preview mode** - See what will happen before running
- ⚠️ **Safety confirmations** - "Type 'yes'" for real actions
- 📊 **Quick stats** - See CSV count and action logs
- ⚙️ **Config editor** - Edit settings from the app

---

## 📋 App Menu Structure

```
Main Menu
├── 1. 🔗 Send connection requests (from CSV)
│   ├── Lists all CSV files with line counts
│   ├── Shows preview of selected file
│   ├── Option: Dry-run or Send for real
│   └── Safety: Requires "yes" confirmation
│
├── 2. 🔍 Send connection requests (keyword search)
│   ├── Enter keyword (or use default)
│   ├── Enter limit (or use default 20)
│   └── Option: Dry-run or Send
│
├── 3. 💬 Send messages (from CSV)
│   ├── Select CSV file
│   └── Send DMs with throttling
│
├── 4. 🔄 Refresh cookies
│   └── Fix expired LinkedIn sessions
│
├── 5. 📊 View logs
│   ├── View all actions
│   ├── View errors only
│   ├── View last 20 actions
│   └── View last 20 errors
│
├── 6. ⚙️ Configuration
│   ├── Edit config.yaml
│   ├── Edit .env (credentials)
│   └── View current settings
│
└── 0. 🚪 Exit
```

---

## 🎯 Quick Workflow Example

### 1. Launch the app
```bash
python3 app.py
```

### 2. First time? Set up credentials
- Press `6` (Configuration)
- Press `2` (Edit .env)
- Add your LinkedIn email/password
- Save and exit

### 3. Send connection requests
- Press `1` (Send from CSV)
- Select your CSV file (e.g., "Leasing Directors _ 700 - Sheet2.csv")
- Press `1` for dry-run (test first!)
- Review output
- Go back and press `2` to send for real
- Type `yes` to confirm

### 4. Monitor progress
- Press `5` (View logs)
- Press `3` (Last 20 actions)
- See what was sent

---

## 💡 Pro Tips

### For Your "Leasing Directors" CSV
```bash
# Quick test with your file
python3 app.py
# → Select option 1 (Connect from CSV)
# → Choose "Leasing Directors _ 700 - Sheet2.csv"
# → Choose option 1 (Dry-run first)
```

**The app automatically:**
- ✅ Detects "linkedin" column (not just "profile_url")
- ✅ Validates all 700+ URLs
- ✅ Shows preview before running
- ✅ Counts lines and shows file size
- ✅ Requires explicit "yes" for real actions

---

## 🔄 Alternative: Command Line

If you prefer command-line:

```bash
# Test your CSV
python3 runner.py connect-csv "Leasing Directors _ 700  - Sheet2.csv" --dry-run

# Send to first 20 profiles (test small first!)
python3 runner.py connect-csv "Leasing Directors _ 700  - Sheet2.csv" --limit 20

# Send to all 700+ (be careful with LinkedIn limits!)
python3 runner.py connect-csv "Leasing Directors _ 700  - Sheet2.csv"
```

---

## ⚡ Key Features

### Smart CSV Detection
The app now accepts ANY of these column names:
- ✅ `profile_url`
- ✅ `linkedin` (your file uses this!)
- ✅ `url`
- ✅ `LinkedIn`
- ✅ `Profile URL`

### Auto-Discovery
- Scans current directory for all `.csv` files
- Shows file size and line count
- Preview first 3 lines before running

### Safety First
- All destructive actions require typing "yes"
- Dry-run always available
- Progress saved on Ctrl-C
- All actions logged

---

## 📊 Understanding the Limits

Your current config (30-65s delays, 5/hour, 20/day):

**If you send to all 700 contacts:**
- At 5/hour: ~140 hours = ~6 days
- At 20/day: 35 days total
- Random 30-65s between each = very safe

**Recommended approach:**
```bash
# Day 1: Test with 5
python3 app.py → Option 1 → Dry-run → Confirm first 5 look good

# Day 2: Send 20
python3 app.py → Option 1 → Send (limit will stop at 20)

# Monitor logs
python3 app.py → Option 5 → View last 20 actions

# Continue daily batches or adjust config.yaml daily_invites
```

---

## 🆘 Help

### App not finding CSV?
```bash
# Make sure CSV is in same directory as app.py
ls *.csv

# Or run from directory with CSV files
cd /path/to/csv/files
python3 /path/to/INB/app.py
```

### Want to process all 700?
Edit `config.yaml`:
```yaml
daily_invites: 50  # Increase from 20 (be careful!)
```

### See detailed logs?
```bash
# From app: Press 5, then 1
# Or command line:
cat logs/actions.csv
```

---

## 🎉 You're All Set!

Your "Leasing Directors" CSV is validated and ready to go.

**Launch the app:**
```bash
python3 app.py
```

**Or use command line:**
```bash
python3 runner.py connect-csv "Leasing Directors _ 700  - Sheet2.csv" --dry-run
```

Start with dry-run, review output, then send for real! 🚀

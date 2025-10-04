# 🌐 React Web App Guide

## ✅ Web Interface Built!

A beautiful React web app with Flask backend for your LinkedIn automation.

---

## 🚀 Start the Web App

### Option 1: Quick Start
```bash
python3 server.py
```

### Option 2: Using the script
```bash
./start-web.sh
```

**Then open your browser to:**
```
http://localhost:3000
```

---

## 🎨 Features

### Modern UI
- 💜 **Beautiful gradient design** with glassmorphic cards
- 📱 **Fully responsive** - works on desktop, tablet, mobile
- 🎨 **Tailwind CSS** for modern styling
- ⚡ **React** for smooth interactions

### Dashboard
- 📊 **Quick stats** - CSV files, actions logged, errors, credentials status
- 🔄 **Real-time updates** after each action
- 📈 **Visual indicators** with color-coded cards

### Tabs

**1. 📋 Connect from CSV**
- Auto-discovers all CSV files in directory
- Shows file size and line count
- Preview mode before sending
- Buttons: Dry Run (preview) or Send (real)

**2. 🔍 Keyword Search**
- Enter search keyword
- Set connection limit
- Uses defaults from config.yaml if fields empty
- Dry run and send options

**3. 📊 Logs**
- View actions log (last 50)
- View errors log (last 50)
- Sortable table with timestamps
- Color-coded status badges

**4. ⚙️ Config**
- View current configuration
- Shows keyword, daily limits, delays
- Refresh cookies button
- Edit config.yaml manually

---

## 🖼️ Screenshots

### Main Dashboard
```
┌─────────────────────────────────────────────┐
│  🔗 LinkedIn Automation Controller          │
│  Safe • Throttled • Logged                  │
│                                              │
│  [3]         [0]         [0]         [✅]   │
│  CSV Files   Actions     Errors      Creds  │
└─────────────────────────────────────────────┘
```

### CSV Connection Tab
```
┌─────────────────────────────────────────────┐
│ Select CSV File (3 available)               │
│ ▼ Leasing Directors _ 700 ... (700 URLs)   │
│                                              │
│ [👁️ Dry Run]  [🚀 Send Requests]           │
└─────────────────────────────────────────────┘
```

---

## 📡 API Endpoints

The Flask backend provides these REST APIs:

### Status & Info
- `GET /api/status` - System status
- `GET /api/csv-files` - List CSV files
- `GET /api/csv-preview/<filename>` - Preview CSV

### Actions
- `POST /api/connect-csv` - Send connections from CSV
- `POST /api/connect-keyword` - Search and connect
- `POST /api/message` - Send messages
- `POST /api/refresh-cookies` - Refresh session

### Logs & Config
- `GET /api/logs/actions` - Get actions log
- `GET /api/logs/errors` - Get errors log
- `GET /api/config` - Get configuration
- `POST /api/config` - Update configuration

---

## 🔧 Technical Stack

### Frontend
- **React 18** - UI framework
- **Tailwind CSS** - Utility-first styling
- **Babel Standalone** - JSX transformation
- **Fetch API** - HTTP requests

### Backend
- **Flask 3.1** - Python web framework
- **Flask-CORS** - Cross-origin support
- **PyYAML** - Config parsing
- **Subprocess** - CLI integration

---

## 💡 How It Works

```
Browser (React)  →  Flask Server  →  runner.py  →  inb/inb.py  →  LinkedIn
     ↓                    ↓              ↓
   UI/UX            REST API        CLI Logic
```

1. **React UI** sends HTTP requests to Flask
2. **Flask server** calls runner.py via subprocess
3. **runner.py** executes automation with inb
4. **Output** returns through chain to browser

---

## 🎯 Your "Leasing Directors" CSV

The web app automatically detects your file:

```
Leasing Directors _ 700 - Sheet2.csv
├── 700+ LinkedIn URLs
├── Auto-detected in dropdown
├── Shows as: (700 URLs, 52.0KB)
└── Ready to process
```

**Workflow:**
1. Open http://localhost:3000
2. Click "Connect from CSV" tab
3. Select "Leasing Directors..." from dropdown
4. Click "👁️ Dry Run" to test (shows what would happen)
5. Review output in console
6. Click "🚀 Send Requests" when ready
7. Confirm alert (requires confirmation for safety)
8. Watch progress in output console
9. View logs in "Logs" tab

---

## ⚙️ Configuration

### Before First Use

**1. Set credentials:**
```bash
nano .env
```
Add:
```
LINKEDIN_EMAIL=your.email@example.com
LINKEDIN_PASSWORD=your_password
```

**2. Verify settings:**
Open browser → Config tab → Check:
- Daily invites: 20
- Max/hour: 5
- Delay: 30-65s

---

## 🔒 Safety Features

### UI Safety
- ✅ **Confirmation dialogs** for all real actions
- ✅ **Dry run default** - Preview before sending
- ✅ **Output console** - See what's happening
- ✅ **Real-time stats** - Monitor activity

### Backend Safety
- ✅ **Rate limiting** enforced by runner.py
- ✅ **Logging** to CSV files
- ✅ **Error handling** with detailed messages
- ✅ **Timeout protection** (5 min max per command)

---

## 📊 Output Console

The dark console at bottom shows live output:

```
Processing...

🔗 Sending connection requests to 700 profiles (dry-run: True)
[DRY-RUN] Would connect to: doug-healey-86b15b2 - http://www...
[DRY-RUN] Would connect to: oconnorsean - http://www...
...
📊 Complete: 0 connection requests sent
```

**Features:**
- Real-time streaming output
- Scrollable for long outputs
- Clear button to reset
- Monospace font for readability

---

## 🐛 Troubleshooting

### Server won't start
```bash
# Check if port 3000 is in use
lsof -i :3000

# Kill existing process
pkill -f server.py

# Try again
python3 server.py
```

### "Module not found" error
```bash
# Install dependencies
pip3 install -r requirements.txt
```

### CSV not showing up
```bash
# CSV must be in same directory as server.py
ls *.csv

# Refresh the page
# Or click another tab and back
```

### Credentials not detected
```bash
# Edit .env file
nano .env

# Add credentials
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=yourpassword

# Restart server
```

### Can't connect to LinkedIn
```bash
# Click "Config" tab
# Click "🔄 Refresh LinkedIn Cookies"
# Wait for completion
```

---

## 🎨 Customization

### Change Port
Edit `server.py`:
```python
app.run(debug=True, host='0.0.0.0', port=3000)
#                                          ↑
#                                    Change this
```

### Change Theme Colors
Edit `web/index.html` - find:
```html
<style>
    body { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
</style>
```

### Add Features
- Backend: Add routes in `server.py`
- Frontend: Add components in `web/index.html` React code

---

## 📈 Monitoring

### View Logs in Browser
1. Click "📊 Logs" tab
2. Click "View Actions" or "View Errors"
3. See table with timestamps

### View Logs in Terminal
```bash
# Actions
cat logs/actions.csv

# Errors
cat logs/errors.csv

# Live monitoring
tail -f logs/actions.csv
```

---

## 🚀 Production Tips

### Long-Running Campaigns
```bash
# Run server in background with nohup
nohup python3 server.py > server.log 2>&1 &

# View server logs
tail -f server.log

# Stop server
pkill -f server.py
```

### Multiple Sessions
- Open multiple browser tabs (same session)
- Each action queues properly
- Logs show all activity

### Scheduled Runs
- Use browser interface during work hours
- Monitor in real-time
- Review logs at end of day

---

## 🎉 Quick Start Checklist

- [ ] Flask installed (`pip3 install flask flask-cors`)
- [ ] Credentials in `.env` file
- [ ] Server running (`python3 server.py`)
- [ ] Browser open to `http://localhost:3000`
- [ ] CSV file showing in dropdown
- [ ] Tested with dry-run
- [ ] Ready to send! 🚀

---

## 📞 Common Workflows

### Workflow 1: Test CSV
1. Start server: `python3 server.py`
2. Open: `http://localhost:3000`
3. Tab: "Connect from CSV"
4. Select: Your CSV file
5. Click: "👁️ Dry Run"
6. Review: Output console
7. Tab: "Logs" to verify

### Workflow 2: Send Connections
1. Ensure credentials set
2. Select CSV
3. Click: "🚀 Send Requests"
4. Confirm: Alert dialog
5. Watch: Progress in console
6. Check: Dashboard stats update
7. View: Logs tab for details

### Workflow 3: Keyword Search
1. Tab: "Keyword Search"
2. Enter: "Product Manager"
3. Set: Limit to 10
4. Click: "👁️ Dry Run"
5. Review: Output
6. Click: "🚀 Send" if good
7. Confirm and watch

---

**Web app is ready to use!** 🌐

Start with:
```bash
python3 server.py
```

Then open: **http://localhost:3000** 🚀

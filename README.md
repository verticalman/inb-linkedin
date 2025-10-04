# LinkedIn Automation CLI

Minimal, safe CLI wrapper for [inb](https://github.com/joshiayush/inb) — automate LinkedIn connection requests and messaging.

## 🎮 NEW: Simple App Interface

**No commands to remember! Launch the interactive app:**
```bash
python3 app.py
```

Features:
- 📋 Visual menu with CSV file browser
- 👁️ Preview mode before sending
- ⚠️ Safety confirmations for all actions
- 📊 Built-in log viewer
- ⚙️ Config editor

**→ See [START_HERE.md](START_HERE.md) for the app guide**

---

## Installation

```bash
# 1. Clone this wrapper repo (if not already done)
cd /path/to/this/repo

# 2. Clone the inb dependency
git clone https://github.com/joshiayush/inb.git

# 3. Install Python dependencies
pip3 install -r requirements.txt

# Install inb's dependencies (Chrome/Chromium required)
# Note: Some dependencies may have compatibility issues with newer Python versions
# If you encounter errors, you can still test with --dry-run mode
pip3 install -r inb/requirements.txt
```

## Configuration

```bash
# 1. Copy environment template
cp .env.example .env

# 2. Edit .env with your LinkedIn credentials
# OR leave empty to be prompted securely at runtime

# 3. (Optional) Customize config.yaml
# - Search keywords
# - Daily/hourly limits
# - Message templates
```

## Usage

### Send Connection Requests

**Option 1: Keyword Search**
```bash
# Use default keyword from config.yaml
python3 runner.py connect

# Custom keyword and limit
python3 runner.py connect --keyword "Product Manager" --limit 15

# Dry-run (preview without sending)
python3 runner.py connect --dry-run
```

**Option 2: Specific LinkedIn URLs from CSV** ⭐ NEW
```bash
# Send to specific profiles from CSV file
python3 runner.py connect-csv targets.csv

# CSV format: profile_url,first_name,company
# Example:
# https://linkedin.com/in/johndoe,John,ABC Corp

# Dry-run first
python3 runner.py connect-csv targets.csv --dry-run
```

### Send Direct Messages

```bash
# CSV format: profile_url,first_name,message
# OR: profile_url,message (uses template from config.yaml)
python3 runner.py message connections.csv

# Dry-run
python3 runner.py message connections.csv --dry-run
```

### Refresh Session Cookies

```bash
# Fix "session expired" errors
python3 runner.py refresh-cookies
```

## Safety Features

- **Throttling**: Random 25–65s delays between actions
- **Rate limits**: Max 5 invites/hour, 20 invites/day, 30 messages/day
- **Security detection**: Stops on LinkedIn challenge/verification prompts
- **Graceful shutdown**: Ctrl-C saves progress to logs
- **Logging**: All actions → `logs/actions.csv`, errors → `logs/errors.csv`

## Logs

```bash
# View activity log
cat logs/actions.csv

# View errors
cat logs/errors.csv
```

## Troubleshooting

**macOS Chrome automation issues?**  
If inb fails with Chrome errors, try running in Docker:
```bash
docker run -it --rm -v $(pwd):/app python:3.11 bash
# Then run commands inside container
```

**Session expired?**
```bash
python3 runner.py refresh-cookies
```

## Config Precedence

CLI flags > `config.yaml` > `.env` defaults

## Example CSV for Messages

```csv
profile_url,first_name,message
https://linkedin.com/in/johndoe,John,Hi John! Let's connect.
https://linkedin.com/in/janesmith,Jane,Great profile Jane!
```

---

**⚠️ Use Responsibly**: Respect LinkedIn's terms of service and rate limits. This tool is for personal productivity, not spam.

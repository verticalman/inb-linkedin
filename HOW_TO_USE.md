# How to Send Connection Requests to Specific LinkedIn URLs

## ✅ Fixed! New Command Added

You can now send connection requests to **specific LinkedIn profile URLs** using the new `connect-csv` command.

---

## 🎯 Two Ways to Connect

### Option 1: Keyword Search (Original)
Search LinkedIn by keyword and send requests to results:
```bash
python3 runner.py connect --keyword "Product Manager" --limit 10
```

### Option 2: **Specific URLs from CSV (NEW)**
Send requests to exact LinkedIn profiles from a CSV file:
```bash
python3 runner.py connect-csv connection_targets.csv
```

---

## 📝 How to Use connect-csv

### 1. Create Your CSV File

Create a CSV file (e.g., `my_targets.csv`) with your LinkedIn URLs:

**Minimum format (required):**
```csv
profile_url
https://linkedin.com/in/johndoe
https://linkedin.com/in/janesmith
https://linkedin.com/in/bobwilson
```

**Recommended format (with names and companies):**
```csv
profile_url,first_name,company
https://linkedin.com/in/johndoe,John,ABC Corporation
https://linkedin.com/in/janesmith,Jane,XYZ Properties
https://linkedin.com/in/bobwilson,Bob,CRE Leasing Group
```

**Column details:**
- **profile_url** (required) - Full LinkedIn profile URL
- **first_name** (optional) - For display purposes
- **company** (optional) - For display purposes

### 2. Test with Dry-Run

Always test first to preview what will happen:
```bash
python3 runner.py connect-csv my_targets.csv --dry-run
```

**Output:**
```
🔗 Sending connection requests to 3 profiles (dry-run: True)
[DRY-RUN] Would connect to: John (ABC Corporation) - https://linkedin.com/in/johndoe
[DRY-RUN] Would connect to: Jane (XYZ Properties) - https://linkedin.com/in/janesmith
[DRY-RUN] Would connect to: Bob (CRE Leasing Group) - https://linkedin.com/in/bobwilson

📊 Complete: 0 connection requests sent
```

### 3. Send for Real

Remove `--dry-run` to actually send connection requests:
```bash
python3 runner.py connect-csv my_targets.csv
```

**What happens:**
- ✅ Reads LinkedIn URLs from CSV
- ✅ Validates each URL
- ✅ Sends connection requests one by one
- ✅ Waits 30-65s between each request (from config.yaml)
- ✅ Respects hourly limit (5/hour) and daily limit (20/day)
- ✅ Logs all actions to `logs/actions.csv`
- ✅ Logs errors to `logs/errors.csv`

---

## 📋 Complete Example

### Step 1: Create your CSV
```bash
# Create a file called targets.csv with your URLs
nano targets.csv
```

Paste this content:
```csv
profile_url,first_name,company
https://linkedin.com/in/john-doe-cre,John,CRE Capital
https://linkedin.com/in/jane-smith-leasing,Jane,Metro Leasing
https://linkedin.com/in/bob-wilson-director,Bob,Commercial Props
```

### Step 2: Test it
```bash
python3 runner.py connect-csv targets.csv --dry-run
```

### Step 3: Run it
```bash
python3 runner.py connect-csv targets.csv
```

---

## ⚙️ Safety Features

All safety features apply to `connect-csv`:

- ✅ **Random delays**: 30-65s between requests (from your config.yaml)
- ✅ **Hourly limit**: Max 5 requests/hour
- ✅ **Daily limit**: Max 20 requests/day (configurable)
- ✅ **URL validation**: Skips invalid LinkedIn URLs
- ✅ **Progress tracking**: Shows X/Y completed
- ✅ **Ctrl-C safe**: Stop anytime, progress is saved
- ✅ **Logging**: All actions logged to CSV

---

## 🔍 Where to Get LinkedIn URLs?

### Manual Collection
1. Go to LinkedIn
2. Search for people
3. Copy profile URLs
4. Paste into CSV

### LinkedIn Export
1. Go to Settings & Privacy → Data privacy
2. Request your data export
3. Download connections list
4. Extract profile URLs

### Sales Navigator
1. Save leads to a list
2. Export list
3. Extract profile URLs from export

### Browser Extension
Use a LinkedIn scraper extension (be careful with LinkedIn ToS)

---

## 📊 Monitor Progress

```bash
# Watch live activity
tail -f logs/actions.csv

# View all actions
cat logs/actions.csv

# View only errors
cat logs/errors.csv
```

---

## 🆚 When to Use Each Command

### Use `connect` (keyword search):
- ✅ Exploring new connections
- ✅ Finding people by job title/industry
- ✅ Broad outreach campaigns
```bash
python3 runner.py connect --keyword "CRE Director" --limit 20
```

### Use `connect-csv` (specific URLs):
- ✅ You have a curated list of targets
- ✅ Following up from an event
- ✅ Connecting with specific companies
- ✅ More control over who you connect with
```bash
python3 runner.py connect-csv my_curated_list.csv
```

---

## 💡 Pro Tips

1. **Start small**: Test with 3-5 URLs first
2. **Use dry-run**: Always preview before sending
3. **Add context**: Include first_name and company for better tracking
4. **Batch processing**: Split large lists into multiple CSV files
5. **Schedule runs**: Space out campaigns over multiple days
6. **Personalize later**: Use the `message` command after connections accept

---

## 🚨 Common Issues

### "CSV must have 'profile_url' column"
- Make sure your CSV has a header row
- First column must be named exactly `profile_url`

### "Invalid URL"
- URLs must contain `linkedin.com/in/`
- Format: `https://linkedin.com/in/username`
- Also works: `linkedin.com/in/username` or `www.linkedin.com/in/username`

### "Hit daily limit"
- You've reached your configured daily limit (default: 20)
- Edit `config.yaml` to change `daily_invites: 20`
- Or wait until tomorrow

---

## 📝 Sample CSV File

A ready-to-use example is provided: `connection_targets.csv`

View it:
```bash
cat connection_targets.csv
```

Test with it:
```bash
python3 runner.py connect-csv connection_targets.csv --dry-run
```

---

## 🎉 You're Ready!

Create your CSV file and run:
```bash
python3 runner.py connect-csv YOUR_FILE.csv --dry-run
```

Then remove `--dry-run` to send for real! 🚀

# 🎯 Campaign Management System Guide

## ✨ New Features Added!

Your LinkedIn automation now includes **advanced campaign management** with:

1. **📊 Multi-step Campaigns** - Organize outreach in structured workflows
2. **👥 Contact Selection** - Choose exactly who to target (1, 2, or any number)
3. **🔍 Profile Scraping** - Auto-fetch profile pics, positions, companies
4. **📋 Visual Table** - See all contact details before sending
5. **✅ Selective Targeting** - Checkboxes to select specific contacts
6. **📈 Progress Tracking** - Monitor campaign steps and status

---

## 🚀 Quick Start

### Access Campaign Manager

**Option 1: Direct URL**
```
http://localhost:3000/campaigns.html
```

**Option 2: From Main App**
- Go to `http://localhost:3000`
- Look for "Campaign Manager" link (or navigate directly)

---

## 📊 Campaign Workflow

### Step 1: Create Campaign
1. Click **"➕ New Campaign"**
2. Enter campaign name (e.g., "CRE Directors Q1 2025")
3. Add description (optional)
4. Select CSV file to import contacts
5. Click **"Create Campaign"**

### Step 2: Review Contacts
- View all contacts in a table
- See profile pictures, names, positions, companies
- **Initially, no contacts are selected** (safety feature)

### Step 3: Scrape Profiles (Optional)
1. Click **"🔍 Scrape Profiles"**
2. Wait for scraping to complete
3. Table updates with:
   - Profile pictures
   - Current positions
   - Company names
   - Headlines
   - Locations

### Step 4: Select Targets
**Choose who to contact:**
- ✅ **Click checkboxes** next to specific people
- Or **"✅ Select All"** to target everyone
- Or **"❌ Deselect All"** to start fresh

**Your options:**
- Select just 1 person for testing
- Select 2-3 for small batch
- Select 20 for daily limit
- Select any custom number

### Step 5: Test with Dry Run
1. Click **"👁️ Dry Run (X)"** - X = number selected
2. Review output in console
3. Verify it targets the right people

### Step 6: Send Connection Requests
1. Click **"🚀 Send Requests (X)"**
2. Confirm alert
3. Watch progress in output
4. System respects daily limits (20/day)

### Step 7: Track Progress
- Dashboard shows sent, awaiting acceptance, etc.
- Table updates with status colors:
  - **Gray**: Pending (not sent)
  - **Yellow**: Awaiting acceptance
  - **Green**: Ready for message
  - **Purple**: Message sent

---

## 🎨 Visual Interface

### Campaign List View
```
┌──────────────────────────────────────────────┐
│  📊 Campaign Manager                         │
│                                    ➕ New    │
├──────────────────────────────────────────────┤
│  CRE Directors Q1 2025                       │
│  Target commercial real estate...            │
│  700 contacts • 20 selected • 15 sent       │
└──────────────────────────────────────────────┘
```

### Campaign Detail View
```
┌──────────────────────────────────────────────┐
│  ← Back                                      │
│  CRE Directors Q1 2025                       │
│  [700] Total  [20] Selected  [15] Sent      │
├──────────────────────────────────────────────┤
│  Actions:                                    │
│  [🔍 Scrape] [✅ All] [❌ None] [👁️ Dry] [🚀]│
├──────────────────────────────────────────────┤
│  ☐ 🖼️  John Doe                              │
│        VP of Leasing • ABC Properties        │
│  ☐ 🖼️  Jane Smith                            │
│        Director • XYZ Real Estate            │
│  ☑ 🖼️  Bob Wilson                            │
│        Leasing Manager • CRE Group           │
└──────────────────────────────────────────────┘
```

---

## 📋 Contact Table Columns

| Column | Description |
|--------|-------------|
| **☑** | Checkbox to select/deselect |
| **Profile** | Profile picture (auto-generated if not scraped) |
| **Name** | Full name + headline |
| **Position** | Current job title |
| **Company** | Current employer |
| **Location** | Geographic location |
| **Status** | Campaign step (pending/sent/accepted/etc.) |

---

## 🔍 Profile Scraping

### What Gets Scraped

**From LinkedIn profile:**
- Profile picture URL
- First name
- Last name
- Full name
- Headline (professional tagline)
- Current position
- Current company
- Location

### How It Works

1. **Click "🔍 Scrape Profiles"**
2. System uses LinkedIn API (via inb library)
3. **Progress bar** shows:
   - Current profile being scraped
   - X/Y completion
4. **Respects rate limits** automatically
5. **Updates table** with scraped data

### Fallback Behavior

If scraping fails (API unavailable, rate limit, etc.):
- Uses profile ID from URL as name
- Generates avatar from initials
- Marks as "N/A" for missing fields
- Still allows sending connection requests

---

## ✅ Selective Targeting Examples

### Example 1: Test with One Contact
```
1. Create campaign from CSV (700 contacts)
2. Don't scrape (optional)
3. Check ONE contact only
4. Click "👁️ Dry Run (1)"
5. Verify output
6. Click "🚀 Send Requests (1)"
```

### Example 2: Small Batch (5 contacts)
```
1. Scrape profiles (see their details)
2. Review table
3. Select 5 specific people you want to target
4. Dry run to verify
5. Send requests to those 5 only
```

### Example 3: Filter by Company
```
1. Scrape all profiles
2. Sort/filter table by company column
3. Select all from target companies
4. Send requests to selected
```

### Example 4: Daily Batch (20)
```
1. Select 20 contacts
2. Send today
3. Tomorrow: select next 20
4. Continue daily
```

---

## 📈 Campaign Steps & Status

### Connection Request Step
- **Status**: Pending
- **Action**: Send connection request
- **Next**: Awaiting acceptance

### Awaiting Acceptance Step
- **Status**: Awaiting acceptance
- **Action**: Wait (automatic)
- **Next**: Ready for message (when accepted)

### Ready for Message Step
- **Status**: Ready for message
- **Action**: Send follow-up message
- **Next**: Message sent

### Message Sent Step
- **Status**: Message sent
- **Action**: Track replies (future feature)
- **Next**: Campaign complete

---

## 🎯 Multi-Step Campaign Example

### Scenario: Target 100 CRE Directors

**Week 1: Setup**
1. Create campaign "CRE Directors Q1"
2. Import CSV with 100 contacts
3. Scrape all profiles
4. Review and verify targets

**Week 2-3: Connection Requests**
- Day 1: Select 20, send requests
- Day 2: Select next 20, send requests
- Day 3: Select next 20, send requests
- ...continue until all sent

**Week 4+: Follow-up Messages**
- Filter table for "Ready for message" status
- Select accepted connections
- Send personalized follow-up
- Track responses

---

## 🔄 Campaign Manager vs. Simple Mode

| Feature | Campaign Manager | Simple Mode (original) |
|---------|------------------|------------------------|
| **CSV Import** | ✅ Organized in campaigns | ✅ Direct from file |
| **Selection** | ✅ Individual checkboxes | ❌ All or limit number |
| **Profile Data** | ✅ Scraped details & pics | ❌ URL only |
| **Visual Table** | ✅ Rich contact list | ❌ CLI output only |
| **Progress Tracking** | ✅ Multi-step workflow | ✅ Logs only |
| **Dry Run** | ✅ Per-campaign | ✅ Per-run |
| **Best For** | Organized campaigns | Quick one-off sends |

**Use Campaign Manager when:**
- You have large lists (100+ contacts)
- You want to review profiles first
- You need multi-step workflows
- You want visual selection

**Use Simple Mode when:**
- Quick 10-20 contact batch
- No need for profile details
- One-step send and done
- Command-line preference

---

## 💾 Database & Storage

### What Gets Saved

**SQLite database** (`campaigns.db`) stores:
- Campaign details
- Contact information
- Selection status
- Workflow progress
- Activity logs

**Benefits:**
- Persistent across sessions
- No data loss on restart
- Historical tracking
- Resume campaigns anytime

### Accessing Data

**Via Web Interface:**
- Campaign Manager UI

**Via Python:**
```python
from campaigns import get_campaign_manager

cm = get_campaign_manager()
campaigns = cm.get_campaigns()
contacts = cm.get_campaign_contacts(campaign_id=1)
```

---

## 🔒 Safety Features

### Selection Safety
- **Default**: All contacts UN-selected on import
- **Prevents**: Accidental mass sending
- **Requires**: Explicit selection before sending

### Confirmation Dialogs
- Confirms before sending real requests
- Shows count: "Send to X contacts?"
- Must click OK to proceed

### Rate Limiting
- Respects 20/day limit (even if 100 selected)
- Stops automatically at limit
- Safe to select more than daily cap

### Dry Run Always Available
- Test before every send
- Shows exactly what will happen
- No LinkedIn API calls

---

## 📊 Statistics & Reporting

### Dashboard Metrics

**Campaign Level:**
- Total contacts
- Selected count
- Pending count
- Sent count
- Accepted count

**Contact Level:**
- Individual status per contact
- Timestamps for each step
- Success/failure tracking

### Activity Log

**Tracks every action:**
- Timestamp
- Campaign name
- Contact name
- Action type
- Result (success/failed)

**Access via:**
- API: `/api/campaigns/{id}/activity`
- View in UI (coming soon)

---

## 🛠️ API Endpoints

### Campaigns
```
GET    /api/campaigns                    # List all
POST   /api/campaigns                    # Create new
GET    /api/campaigns/{id}               # Get details
PUT    /api/campaigns/{id}               # Update
DELETE /api/campaigns/{id}               # Delete
```

### Contacts
```
GET    /api/campaigns/{id}/contacts                 # List contacts
POST   /api/campaigns/{id}/contacts/import-csv      # Import from CSV
PUT    /api/campaigns/{id}/contacts/selection       # Update selection
```

### Actions
```
POST   /api/campaigns/{id}/scrape          # Scrape profiles
GET    /api/campaigns/{id}/scrape/status   # Scraping progress
POST   /api/campaigns/{id}/run             # Execute campaign step
GET    /api/campaigns/{id}/activity        # Activity log
GET    /api/campaigns/{id}/stats           # Statistics
```

---

## 🎨 Customization

### Profile Pictures

**Auto-generated if not scraped:**
```
https://ui-avatars.com/api/?name=John+Doe&size=50&background=random
```

**Fallback on error:**
- Initials-based avatar
- Consistent colors per person
- Always displays something

### Status Colors

**Customizable in code:**
- Pending: Gray
- Sent: Yellow
- Accepted: Green
- Complete: Purple

---

## 🚀 Advanced Usage

### Bulk Operations

**Select all from specific company:**
1. Scrape profiles
2. Use browser search (Ctrl+F) for company name
3. Manually check those contacts
4. Send batch

**A/B Testing:**
1. Create two campaigns from same CSV
2. Campaign A: Select first 50
3. Campaign B: Select different 50
4. Compare acceptance rates

### Integration with CRM

**Export campaign data:**
```python
from campaigns import get_campaign_manager
import json

cm = get_campaign_manager()
contacts = cm.get_campaign_contacts(campaign_id=1)

with open('export.json', 'w') as f:
    json.dump(contacts, f, indent=2)
```

---

## 🆘 Troubleshooting

### Scraping Not Working
**Issue**: Profiles show "N/A"
**Fix:**
- Check LinkedIn credentials in `.env`
- Verify inb library installed
- Try manual scraper: `python3 scraper.py`

### Contacts Not Showing
**Issue**: Empty table after import
**Fix:**
- Check CSV has valid LinkedIn URLs
- Verify column name (linkedin, profile_url, url)
- Re-import with correct file

### Selection Not Saving
**Issue**: Checkboxes reset
**Fix:**
- Check database file permissions
- Verify `campaigns.db` exists
- Restart server

### Can't Send to Selected
**Issue**: Button disabled
**Fix:**
- Must have at least 1 contact selected
- Check that contacts are truly checked
- Refresh page and try again

---

## 📖 Example Workflows

### Workflow 1: Targeted Outreach
```
Goal: Connect with 10 specific CRE directors

1. Create campaign "Top 10 CRE Targets"
2. Import CSV with 10 carefully chosen profiles
3. Scrape all 10 profiles
4. Review their current roles
5. Select all 10 (or fewer if some aren't relevant)
6. Send connection requests
7. Monitor acceptance in dashboard
```

### Workflow 2: Large Scale Campaign
```
Goal: Process 700 contacts over 35 days

1. Create campaign from 700-contact CSV
2. Scrape all profiles (takes time)
3. Day 1: Select first 20, send
4. Day 2: Select next 20, send
5. Continue daily for 35 days
6. Track acceptance rate per batch
7. Send follow-up messages to accepted
```

### Workflow 3: Quality Over Quantity
```
Goal: Highly targeted outreach to perfect fits

1. Import 100 contacts
2. Scrape all profiles
3. Review each person's:
   - Current company
   - Position title
   - Location
4. Manually select only perfect matches (maybe 20)
5. Send high-quality, relevant requests
6. Higher acceptance rate expected
```

---

## 🎉 Summary

**You can now:**
- ✅ **Import** contacts from CSV into organized campaigns
- ✅ **Scrape** LinkedIn profiles for pictures and details
- ✅ **View** all contacts in a visual table
- ✅ **Select** exactly who to target (1, 2, or any number)
- ✅ **Test** with dry-run before sending
- ✅ **Send** connection requests to selected contacts only
- ✅ **Track** progress through multi-step workflow
- ✅ **Monitor** campaign statistics in real-time

**Access the Campaign Manager:**
```
http://localhost:3000/campaigns.html
```

**Happy automating!** 🚀

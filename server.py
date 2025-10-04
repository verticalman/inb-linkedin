#!/usr/bin/env python3
"""Flask web server for LinkedIn Automation interface."""

import csv
import os
import subprocess
import sys
from pathlib import Path
from glob import glob
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import yaml
from dotenv import load_dotenv
from campaigns import get_campaign_manager
from scraper import scrape_profile, scrape_from_csv, extract_profile_id
import threading

app = Flask(__name__, static_folder='web', static_url_path='')
CORS(app)

load_dotenv()

# Global scraping status
scraping_status = {"active": False, "progress": 0, "total": 0, "current_profile": ""}

@app.route('/')
def index():
    """Serve the React app."""
    return send_from_directory('web', 'csv.html')

@app.route('/api/status')
def get_status():
    """Get current status."""
    csv_files = [f for f in glob("*.csv") if os.path.isfile(f)]
    
    action_count = 0
    error_count = 0
    if os.path.exists("logs/actions.csv"):
        with open("logs/actions.csv") as f:
            action_count = sum(1 for _ in f) - 1
    if os.path.exists("logs/errors.csv"):
        with open("logs/errors.csv") as f:
            error_count = sum(1 for _ in f) - 1
    
    config = {}
    if os.path.exists("config.yaml"):
        with open("config.yaml") as f:
            config = yaml.safe_load(f)
    
    return jsonify({
        "csv_files": len(csv_files),
        "actions_logged": action_count,
        "errors_logged": error_count,
        "config": config,
        "credentials_set": bool(os.getenv("LINKEDIN_EMAIL"))
    })

@app.route('/api/csv-files')
def list_csv_files():
    """List all CSV files."""
    csv_files = []
    for f in glob("*.csv"):
        if os.path.isfile(f):
            size = os.path.getsize(f)
            with open(f) as file:
                try:
                    reader = csv.reader(file)
                    line_count = sum(1 for _ in reader) - 1
                except:
                    line_count = 0
            
            csv_files.append({
                "name": f,
                "size": size,
                "lines": line_count
            })
    
    return jsonify(csv_files)

@app.route('/api/csv-preview/<path:filename>')
def preview_csv(filename):
    """Preview CSV file."""
    try:
        with open(filename, 'r') as f:
            lines = [f.readline().strip() for _ in range(5)]
        return jsonify({"preview": lines})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/connect-csv', methods=['POST'])
def connect_csv():
    """Send connection requests from CSV."""
    try:
        data = request.json
        csv_file = data.get('csv_file')
        dry_run = data.get('dry_run', True)
        limit = data.get('limit')
        
        print(f"[connect-csv] Received request: csv_file={csv_file}, dry_run={dry_run}, limit={limit}")
        
        if not csv_file or not os.path.exists(csv_file):
            return jsonify({"error": f"CSV file not found: {csv_file}"}), 400
        
        cmd = [sys.executable, "runner.py", "connect-csv", csv_file]
        if isinstance(limit, int) and limit > 0:
            cmd.extend(["--limit", str(limit)])
        if dry_run:
            cmd.append("--dry-run")
        
        print(f"[connect-csv] Running command: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        print(f"[connect-csv] Command completed with exit code: {result.returncode}")
        
        # Truncate large outputs for web display
        output = result.stdout + result.stderr
        original_size = len(output)
        
        if len(output) > 10000:  # Limit to 10KB for web
            lines = output.split('\n')
            output = (
                f"✅ Command completed successfully!\n"
                f"📊 Processing {len(lines)} lines of output\n"
                f"📝 Showing first 50 and last 20 lines:\n\n"
                + '\n'.join(lines[:50]) 
                + f"\n\n... (truncated {len(lines) - 70} lines) ...\n\n" 
                + '\n'.join(lines[-20:])
            )
        
        return jsonify({
            "success": result.returncode == 0,
            "output": output,
            "exit_code": result.returncode,
            "truncated": original_size > 10000
        })
        
    except subprocess.TimeoutExpired:
        error_msg = "Command timed out after 2 minutes. Your CSV might be too large. Try using the CLI directly."
        print(f"[connect-csv] ERROR: {error_msg}")
        return jsonify({"error": error_msg}), 500
        
    except Exception as e:
        error_msg = f"Server error: {str(e)}"
        print(f"[connect-csv] ERROR: {error_msg}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": error_msg}), 500

@app.route('/api/connect-keyword', methods=['POST'])
def connect_keyword():
    """Send connection requests via keyword search."""
    data = request.json
    keyword = data.get('keyword')
    limit = data.get('limit', 20)
    dry_run = data.get('dry_run', True)
    
    cmd = [sys.executable, "runner.py", "connect"]
    if keyword:
        cmd.extend(["--keyword", keyword])
    if limit:
        cmd.extend(["--limit", str(limit)])
    if dry_run:
        cmd.append("--dry-run")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        return jsonify({
            "success": result.returncode == 0,
            "output": result.stdout + result.stderr,
            "exit_code": result.returncode
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/message', methods=['POST'])
def send_messages():
    """Send messages from CSV."""
    data = request.json
    csv_file = data.get('csv_file')
    dry_run = data.get('dry_run', True)
    
    if not csv_file or not os.path.exists(csv_file):
        return jsonify({"error": "CSV file not found"}), 400
    
    cmd = [sys.executable, "runner.py", "message", csv_file]
    if dry_run:
        cmd.append("--dry-run")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        return jsonify({
            "success": result.returncode == 0,
            "output": result.stdout + result.stderr,
            "exit_code": result.returncode
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/refresh-cookies', methods=['POST'])
def refresh_cookies():
    """Refresh LinkedIn cookies."""
    try:
        result = subprocess.run(
            [sys.executable, "runner.py", "refresh-cookies"],
            capture_output=True,
            text=True,
            timeout=300
        )
        return jsonify({
            "success": result.returncode == 0,
            "output": result.stdout + result.stderr
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/logs/actions')
def get_actions_log():
    """Get actions log."""
    if not os.path.exists("logs/actions.csv"):
        return jsonify([])
    
    logs = []
    with open("logs/actions.csv") as f:
        reader = csv.DictReader(f)
        for row in reader:
            logs.append(row)
    
    return jsonify(logs[-50:])  # Last 50 actions

@app.route('/api/logs/errors')
def get_errors_log():
    """Get errors log."""
    if not os.path.exists("logs/errors.csv"):
        return jsonify([])
    
    logs = []
    with open("logs/errors.csv") as f:
        reader = csv.DictReader(f)
        for row in reader:
            logs.append(row)
    
    return jsonify(logs[-50:])  # Last 50 errors

@app.route('/api/config', methods=['GET', 'POST'])
def handle_config():
    """Get or update configuration."""
    if request.method == 'GET':
        if os.path.exists("config.yaml"):
            with open("config.yaml") as f:
                config = yaml.safe_load(f)
            return jsonify(config)
        return jsonify({})
    
    else:  # POST
        data = request.json
        with open("config.yaml", 'w') as f:
            yaml.dump(data, f)
        return jsonify({"success": True})

# ===== CAMPAIGN MANAGEMENT ENDPOINTS =====

@app.route('/api/campaigns', methods=['GET', 'POST'])
def handle_campaigns():
    """Get all campaigns or create new."""
    cm = get_campaign_manager()
    
    if request.method == 'GET':
        campaigns = cm.get_campaigns()
        return jsonify(campaigns)
    
    else:  # POST
        data = request.json
        campaign_id = cm.create_campaign(
            name=data.get('name'),
            description=data.get('description', '')
        )
        return jsonify({"id": campaign_id, "success": True})

@app.route('/api/campaigns/<int:campaign_id>', methods=['GET', 'PUT', 'DELETE'])
def handle_campaign(campaign_id):
    """Get, update, or delete campaign."""
    cm = get_campaign_manager()
    
    if request.method == 'GET':
        campaign = cm.get_campaign(campaign_id)
        if not campaign:
            return jsonify({"error": "Campaign not found"}), 404
        
        # Get contacts and stats
        contacts = cm.get_campaign_contacts(campaign_id)
        stats = cm.get_campaign_stats(campaign_id)
        
        return jsonify({
            "campaign": campaign,
            "contacts": contacts,
            "stats": stats
        })
    
    elif request.method == 'PUT':
        data = request.json
        cm.update_campaign(campaign_id, **data)
        return jsonify({"success": True})
    
    else:  # DELETE
        cm.update_campaign(campaign_id, status='deleted')
        return jsonify({"success": True})

@app.route('/api/campaigns/<int:campaign_id>/contacts', methods=['GET', 'POST'])
def handle_campaign_contacts(campaign_id):
    """Get or add contacts to campaign."""
    cm = get_campaign_manager()
    
    if request.method == 'GET':
        selected_only = request.args.get('selected_only', 'false').lower() == 'true'
        contacts = cm.get_campaign_contacts(campaign_id, selected_only=selected_only)
        return jsonify(contacts)
    
    else:  # POST
        data = request.json
        contact_urls = data.get('contact_urls', [])
        
        added = 0
        for url in contact_urls:
            profile_id = extract_profile_id(url)
            contact_id = cm.add_or_get_contact(
                profile_url=url,
                profile_id=profile_id,
                full_name=profile_id.replace('-', ' ').title()
            )
            cm.add_contact_to_campaign(campaign_id, contact_id, selected=True)
            added += 1
        
        return jsonify({"added": added, "success": True})

@app.route('/api/campaigns/<int:campaign_id>/contacts/import-csv', methods=['POST'])
def import_csv_to_campaign(campaign_id):
    """Import contacts from CSV to campaign."""
    cm = get_campaign_manager()
    data = request.json
    csv_file = data.get('csv_file')
    
    if not csv_file or not os.path.exists(csv_file):
        return jsonify({"error": "CSV file not found"}), 400
    
    # Read CSV
    with open(csv_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    # Auto-detect URL column
    url_column = None
    for col in ['profile_url', 'linkedin', 'url', 'LinkedIn', 'Profile URL']:
        if col in rows[0]:
            url_column = col
            break
    
    if not url_column:
        return jsonify({"error": "No LinkedIn URL column found"}), 400
    
    # Add contacts
    added = 0
    for row in rows:
        url = row.get(url_column, '').strip()
        if not url:
            continue
        
        profile_id = extract_profile_id(url)
        contact_id = cm.add_or_get_contact(
            profile_url=url,
            profile_id=profile_id,
            first_name=row.get('first_name', ''),
            company=row.get('company', ''),
            full_name=row.get('name', profile_id.replace('-', ' ').title())
        )
        cm.add_contact_to_campaign(campaign_id, contact_id, selected=False)
        added += 1
    
    return jsonify({"added": added, "success": True})

@app.route('/api/campaigns/<int:campaign_id>/contacts/selection', methods=['PUT'])
def update_contact_selection(campaign_id):
    """Update contact selection."""
    cm = get_campaign_manager()
    data = request.json
    
    if 'contact_id' in data:
        # Single contact
        cm.update_contact_selection(
            campaign_id,
            data['contact_id'],
            data.get('selected', True)
        )
    elif 'contact_ids' in data:
        # Bulk update
        cm.bulk_update_selection(
            campaign_id,
            data['contact_ids'],
            data.get('selected', True)
        )
    
    return jsonify({"success": True})

@app.route('/api/campaigns/<int:campaign_id>/scrape', methods=['POST'])
def scrape_campaign_contacts(campaign_id):
    """Scrape LinkedIn profiles for campaign contacts."""
    global scraping_status
    
    if scraping_status["active"]:
        return jsonify({"error": "Scraping already in progress"}), 400
    
    cm = get_campaign_manager()
    contacts = cm.get_campaign_contacts(campaign_id)
    
    if not contacts:
        return jsonify({"error": "No contacts in campaign"}), 400
    
    email = os.getenv("LINKEDIN_EMAIL")
    password = os.getenv("LINKEDIN_PASSWORD")
    
    if not email or not password:
        return jsonify({"error": "LinkedIn credentials not set"}), 400
    
    # Start scraping in background thread
    def scrape_thread():
        global scraping_status
        scraping_status = {"active": True, "progress": 0, "total": len(contacts), "current_profile": ""}
        
        for i, contact in enumerate(contacts, 1):
            try:
                scraping_status["current_profile"] = contact['full_name'] or contact['profile_id']
                scraping_status["progress"] = i
                
                # Scrape profile
                profile_data = scrape_profile(contact['profile_url'], email, password)
                
                # Update contact in database
                cm.add_or_get_contact(
                    profile_url=contact['profile_url'],
                    profile_id=profile_data.get('profile_id'),
                    first_name=profile_data.get('first_name'),
                    last_name=profile_data.get('last_name'),
                    full_name=profile_data.get('full_name'),
                    headline=profile_data.get('headline'),
                    company=profile_data.get('company'),
                    position=profile_data.get('position'),
                    location=profile_data.get('location'),
                    profile_pic_url=profile_data.get('profile_pic_url'),
                    scraped_at=profile_data.get('scraped_at')
                )
                
            except Exception as e:
                print(f"Error scraping {contact['profile_url']}: {e}")
        
        scraping_status = {"active": False, "progress": len(contacts), "total": len(contacts), "current_profile": "Complete"}
    
    thread = threading.Thread(target=scrape_thread)
    thread.daemon = True
    thread.start()
    
    return jsonify({"success": True, "message": "Scraping started"})

@app.route('/api/campaigns/<int:campaign_id>/scrape/status')
def get_scrape_status(campaign_id):
    """Get scraping status."""
    return jsonify(scraping_status)

@app.route('/api/campaigns/<int:campaign_id>/run', methods=['POST'])
def run_campaign_step(campaign_id):
    """Execute campaign step for selected contacts."""
    cm = get_campaign_manager()
    data = request.json
    
    step = data.get('step', 'connection_request')
    dry_run = data.get('dry_run', True)
    
    # Get selected contacts
    contacts = cm.get_campaign_contacts(campaign_id, selected_only=True)
    
    if not contacts:
        return jsonify({"error": "No contacts selected"}), 400
    
    if step == 'connection_request':
        # Create temp CSV with selected contacts
        temp_csv = f"/tmp/campaign_{campaign_id}_contacts.csv"
        with open(temp_csv, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['profile_url', 'first_name', 'company'])
            for contact in contacts:
                writer.writerow([
                    contact['profile_url'],
                    contact.get('first_name', ''),
                    contact.get('company', '')
                ])
        
        # Run connection request
        cmd = [sys.executable, "runner.py", "connect-csv", temp_csv]
        if dry_run:
            cmd.append("--dry-run")
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            
            # Update contact statuses
            if not dry_run and result.returncode == 0:
                for contact in contacts:
                    cm.update_contact_step(campaign_id, contact['id'], 'connection_request', 'completed')
            
            return jsonify({
                "success": result.returncode == 0,
                "output": result.stdout + result.stderr
            })
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        finally:
            # Clean up temp file
            if os.path.exists(temp_csv):
                os.remove(temp_csv)
    
    return jsonify({"error": "Invalid step"}), 400

@app.route('/api/campaigns/<int:campaign_id>/activity')
def get_campaign_activity(campaign_id):
    """Get campaign activity log."""
    cm = get_campaign_manager()
    log = cm.get_activity_log(campaign_id=campaign_id, limit=100)
    return jsonify(log)

@app.route('/api/campaigns/<int:campaign_id>/stats')
def get_campaign_statistics(campaign_id):
    """Get campaign statistics."""
    cm = get_campaign_manager()
    stats = cm.get_campaign_stats(campaign_id)
    return jsonify(stats)

# ===== CSV BROWSER (SIMPLE UI) ENDPOINTS =====

@app.route('/api/csv-rows')
def csv_rows():
    """Return paginated rows from a CSV with detected LinkedIn URL column."""
    file = request.args.get('file')
    try:
        offset = int(request.args.get('offset', 0))
        limit = int(request.args.get('limit', 100))
    except ValueError:
        return jsonify({"error": "Invalid offset/limit"}), 400

    if not file or not os.path.exists(file):
        return jsonify({"error": "CSV file not found"}), 400

    with open(file) as f:
        reader = csv.DictReader(f)
        all_rows = list(reader)

    if not all_rows:
        return jsonify({"columns": [], "rows": [], "total": 0})

    # Detect URL column
    url_col = None
    for col in ['profile_url', 'linkedin', 'url', 'LinkedIn', 'Profile URL']:
        if col in all_rows[0]:
            url_col = col
            break
    if not url_col:
        return jsonify({"error": "No LinkedIn URL column found"}), 400

    total = len(all_rows)
    slice_rows = all_rows[offset: offset + limit]

    normalized = []
    for i, r in enumerate(slice_rows, start=offset + 1):
        url = (r.get(url_col) or '').strip()
        pid = extract_profile_id(url) or ''
        name = r.get('first_name') or (pid.replace('-', ' ').title() if pid else '')
        company = r.get('company', '')
        normalized.append({
            "index": i,
            "profile_url": url,
            "name": name,
            "company": company,
        })

    return jsonify({
        "columns": ["index", "profile_url", "name", "company"],
        "rows": normalized,
        "total": total
    })

@app.route('/api/connect-selected', methods=['POST'])
def connect_selected():
    """Send connection requests to selected profile URLs only."""
    data = request.json or {}
    urls = data.get('urls', [])
    dry_run = data.get('dry_run', True)

    if not urls:
        return jsonify({"error": "No URLs provided"}), 400

    # Write temp CSV with just the selected URLs
    tmp_path = '/tmp/selected_profiles.csv'
    try:
        with open(tmp_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['profile_url'])
            for u in urls:
                writer.writerow([u])

        cmd = [sys.executable, 'runner.py', 'connect-csv', tmp_path]
        if dry_run:
            cmd.append('--dry-run')

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        output = result.stdout + result.stderr
        return jsonify({
            "success": result.returncode == 0,
            "output": output
        })
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Command timed out"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass

if __name__ == '__main__':
    print("🚀 Starting LinkedIn Automation Web Interface...")
    print("📱 Open your browser to: http://localhost:3000")
    print("⚠️  Press Ctrl+C to stop the server")
    app.run(debug=False, host='0.0.0.0', port=3000)

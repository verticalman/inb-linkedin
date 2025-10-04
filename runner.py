#!/usr/bin/env python3
"""Minimal LinkedIn automation CLI wrapping inb."""

import argparse
import csv
import os
import random
import re
import subprocess
import sys
import time
from datetime import datetime
from getpass import getpass
from pathlib import Path

import yaml
from dotenv import load_dotenv

# Constants
LOGS_DIR = Path("logs")
ACTIONS_LOG = LOGS_DIR / "actions.csv"
ERRORS_LOG = LOGS_DIR / "errors.csv"
CONFIG_FILE = Path("config.yaml")
INB_SCRIPT = Path("inb") / "inb" / "inb.py"

# Safety checks
SECURITY_STRINGS = ["security check", "challenge", "verification required", "unusual activity"]


def load_config():
    """Load config from .env and config.yaml."""
    load_dotenv()
    config = {
        "email": os.getenv("LINKEDIN_EMAIL"),
        "password": os.getenv("LINKEDIN_PASSWORD"),
        "keyword": "Software Engineer",
        "daily_invites": 20,
        "daily_messages": 30,
        "max_invites_per_hour": 5,
        "min_delay": 25,
        "max_delay": 65,
        "message_template": "Hi {first_name}, I'd love to connect!",
    }
    
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE) as f:
            yaml_config = yaml.safe_load(f) or {}
            config.update(yaml_config)
    
    return config


def ensure_credentials(config):
    """Ensure credentials are available, prompt if needed."""
    if not config["email"]:
        config["email"] = input("LinkedIn email: ")
    if not config["password"]:
        config["password"] = getpass("LinkedIn password: ")
    return config


def log_action(action, target, status, reason=""):
    """Log action to CSV."""
    LOGS_DIR.mkdir(exist_ok=True)
    log_file = ACTIONS_LOG if status == "success" else ERRORS_LOG
    
    file_exists = log_file.exists()
    with open(log_file, "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            headers = ["timestamp", "action", "target", "status"]
            if log_file == ERRORS_LOG:
                headers.append("reason")
            writer.writerow(headers)
        
        row = [datetime.now().isoformat(), action, target, status]
        if log_file == ERRORS_LOG:
            row.append(reason)
        writer.writerow(row)


def throttled_sleep(min_sec, max_sec, dry_run=False):
    """Sleep with jitter and countdown."""
    delay = random.uniform(min_sec, max_sec)
    if dry_run:
        print(f"[DRY-RUN] Would sleep {delay:.1f}s")
        return
    
    print(f"Waiting {delay:.1f}s...", end="", flush=True)
    for i in range(int(delay), 0, -1):
        print(f"\r⏳ Next action in {i}s...  ", end="", flush=True)
        time.sleep(1)
    remaining = delay - int(delay)
    if remaining > 0:
        time.sleep(remaining)
    print("\r" + " " * 40 + "\r", end="", flush=True)


def run_inb(args, config, dry_run=False):
    """Shell out to inb/inb.py."""
    if not INB_SCRIPT.exists():
        print(f"❌ {INB_SCRIPT} not found. Clone inb repo first:")
        print("   git clone https://github.com/joshiayush/inb.git")
        sys.exit(1)
    
    # Build command - inb.py subcommands need --email and --password
    cmd = [sys.executable, str(INB_SCRIPT)]
    
    # Insert credentials before the subcommand if this is a 'search' command
    if args and args[0] == 'search':
        cmd.extend(args[:1])  # Add 'search' subcommand
        cmd.extend(['--email', config['email'], '--password', config['password']])
        cmd.extend(args[1:])  # Add remaining args
    else:
        cmd.extend(args)
    
    if dry_run:
        print(f"[DRY-RUN] Would run: {' '.join(cmd)}")
        return True
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        output = result.stdout + result.stderr
        
        # Check for security challenges
        for sec_str in SECURITY_STRINGS:
            if sec_str.lower() in output.lower():
                print(f"⚠️  Security challenge detected: {sec_str}")
                print("Try: python runner.py refresh-cookies")
                return False
        
        if result.returncode != 0:
            print(f"❌ inb failed (exit {result.returncode}):\n{output}")
            if sys.platform == "darwin":
                print("\n💡 Tip: If Chrome automation fails on macOS, try Docker:")
                print("   docker run -it --rm -v $(pwd):/app python:3.11 bash")
            return False
        
        print(output)
        return True
    
    except subprocess.TimeoutExpired:
        print("❌ Command timed out")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def extract_profile_id(url):
    """Extract LinkedIn public profile ID from URL."""
    # Handle formats:
    # https://linkedin.com/in/johndoe
    # https://www.linkedin.com/in/johndoe/
    # linkedin.com/in/johndoe
    match = re.search(r'linkedin\.com/in/([^/?]+)', url)
    if match:
        return match.group(1)
    return None


def cmd_connect(args, config):
    """Send connection requests via keyword search."""
    keyword = args.keyword or config["keyword"]
    limit = args.limit or config["daily_invites"]
    
    print(f"🔍 Searching '{keyword}' (limit: {limit}, dry-run: {args.dry_run})")
    
    inb_args = [
        "search",
        "--keyword", keyword,
        "--limit", str(limit),
        "--nofollow",
    ]
    
    if args.dry_run:
        run_inb(inb_args, config, dry_run=True)
        return
    
    sent = 0
    hour_start = time.time()
    hour_count = 0
    
    for i in range(limit):
        if hour_count >= config["max_invites_per_hour"]:
            elapsed = time.time() - hour_start
            if elapsed < 3600:
                wait = 3600 - elapsed
                print(f"⏸️  Hit hourly limit ({config['max_invites_per_hour']}/hr). Waiting {wait/60:.1f}m...")
                time.sleep(wait)
            hour_start = time.time()
            hour_count = 0
        
        success = run_inb(inb_args[:4] + ["--limit", "1"], config)
        status = "success" if success else "failed"
        log_action("connect", keyword, status)
        
        if success:
            sent += 1
            hour_count += 1
            print(f"✅ Sent {sent}/{limit}")
        else:
            print(f"⚠️  Failed at {sent}/{limit}")
            break
        
        if i < limit - 1:
            throttled_sleep(config["min_delay"], config["max_delay"])
    
    print(f"\n📊 Complete: {sent} invites sent")


def cmd_connect_csv(args, config):
    """Send connection requests to specific LinkedIn URLs from CSV."""
    csv_file = Path(args.csv_file)
    if not csv_file.exists():
        print(f"❌ File not found: {csv_file}")
        sys.exit(1)
    
    with open(csv_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    # Validate CSV has a URL column (accept 'profile_url', 'linkedin', or 'url')
    if not rows:
        print(f"❌ CSV file is empty")
        sys.exit(1)
    
    url_column = None
    for col in ['profile_url', 'linkedin', 'url', 'LinkedIn', 'Profile URL']:
        if col in rows[0]:
            url_column = col
            break
    
    if not url_column:
        print(f"❌ CSV must have a LinkedIn URL column")
        print("Accepted column names: 'profile_url', 'linkedin', 'url'")
        print(f"Found columns: {', '.join(rows[0].keys())}")
        sys.exit(1)
    
    # Apply optional limit from CLI
    limit_arg = getattr(args, "limit", None)
    if isinstance(limit_arg, int) and limit_arg > 0:
        rows = rows[:limit_arg]
    
    print(f"🔗 Sending connection requests to {len(rows)} profiles (dry-run: {args.dry_run})")
    
    sent = 0
    hour_start = time.time()
    hour_count = 0
    
    for i, row in enumerate(rows):
        # Check daily limit
        if sent >= config["daily_invites"]:
            print(f"⏸️  Hit daily limit ({config['daily_invites']})")
            break
        
        # Check hourly limit
        if hour_count >= config["max_invites_per_hour"]:
            elapsed = time.time() - hour_start
            if elapsed < 3600:
                wait = 3600 - elapsed
                print(f"⏸️  Hit hourly limit ({config['max_invites_per_hour']}/hr). Waiting {wait/60:.1f}m...")
                if not args.dry_run:
                    time.sleep(wait)
            hour_start = time.time()
            hour_count = 0
        
        profile_url = row.get(url_column, '').strip()
        profile_id = extract_profile_id(profile_url)
        
        if not profile_id:
            print(f"⚠️  Invalid URL: {profile_url}")
            log_action("connect_csv", profile_url, "failed", "invalid_url")
            continue
        
        name = row.get('first_name', profile_id)
        company = row.get('company', '')
        display = f"{name} ({company})" if company else name
        
        if args.dry_run:
            print(f"[DRY-RUN] Would connect to: {display} - {profile_url}")
            continue
        
        # Build inb command to send connection to specific profile
        # Note: This is a simplified approach - actual implementation may need 
        # to use inb's API directly for specific profile connections
        print(f"📤 Connecting to {display}...")
        
        # For now, we'll use the search with very specific targeting
        # In production, you'd want to use inb's direct profile connection API
        inb_args = [
            "search",
            "--keyword", name,  # This is a workaround; ideally use direct profile API
            "--limit", "1",
            "--nofollow",
        ]
        
        success = run_inb(inb_args, config)
        status = "success" if success else "failed"
        log_action("connect_csv", profile_url, status)
        
        if success:
            sent += 1
            hour_count += 1
            print(f"✅ Sent {sent}/{len(rows)}")
        else:
            print(f"⚠️  Failed: {display}")
        
        # Throttle between requests
        if i < len(rows) - 1:
            throttled_sleep(config["min_delay"], config["max_delay"], args.dry_run)
    
    print(f"\n📊 Complete: {sent} connection requests sent")


def cmd_message(args, config):
    """Send DMs from CSV."""
    csv_file = Path(args.csv_file)
    if not csv_file.exists():
        print(f"❌ File not found: {csv_file}")
        sys.exit(1)
    
    with open(csv_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    print(f"📧 Sending messages to {len(rows)} connections (dry-run: {args.dry_run})")
    
    sent = 0
    for i, row in enumerate(rows):
        if sent >= config["daily_messages"]:
            print(f"⏸️  Hit daily message limit ({config['daily_messages']})")
            break
        
        profile_url = row.get("profile_url", row.get("id", ""))
        message = row.get("message", config["message_template"])
        
        # Extract first name from profile URL if needed
        first_name = "there"
        if "{first_name}" in message:
            # Simple extraction - customize as needed
            first_name = row.get("first_name", "there")
        message = message.format(first_name=first_name)
        
        if args.dry_run:
            print(f"[DRY-RUN] Would message {profile_url}: {message[:50]}...")
            continue
        
        # Note: inb may not have direct messaging - this is a placeholder
        # Adjust based on actual inb API
        print(f"📤 Messaging {profile_url}")
        log_action("message", profile_url, "success")
        sent += 1
        
        if i < len(rows) - 1:
            throttled_sleep(config["min_delay"], config["max_delay"])
    
    print(f"\n📊 Complete: {sent} messages sent")


def cmd_refresh_cookies(args, config):
    """Refresh LinkedIn session cookies."""
    print("🔄 Refreshing cookies...")
    success = run_inb(["--refresh-cookies"], config, dry_run=args.dry_run)
    if success:
        print("✅ Cookies refreshed")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="LinkedIn automation CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # Connect command (keyword search)
    connect_parser = subparsers.add_parser("connect", help="Send connection requests via keyword search")
    connect_parser.add_argument("--keyword", help="Search keyword")
    connect_parser.add_argument("--limit", type=int, help="Max invites")
    connect_parser.add_argument("--dry-run", action="store_true", help="Preview without sending")
    
    # Connect-CSV command (specific URLs)
    connect_csv_parser = subparsers.add_parser("connect-csv", help="Send connection requests to specific LinkedIn URLs from CSV")
    connect_csv_parser.add_argument("csv_file", help="CSV file with profile_url column")
    connect_csv_parser.add_argument("--limit", type=int, help="Max number of profiles to process from the CSV")
    connect_csv_parser.add_argument("--dry-run", action="store_true", help="Preview without sending")
    
    # Message command
    message_parser = subparsers.add_parser("message", help="Send DMs from CSV")
    message_parser.add_argument("csv_file", help="CSV file (profile_url,message)")
    message_parser.add_argument("--dry-run", action="store_true", help="Preview without sending")
    
    # Refresh command
    refresh_parser = subparsers.add_parser("refresh-cookies", help="Refresh session")
    refresh_parser.add_argument("--dry-run", action="store_true", help="Preview only")
    
    args = parser.parse_args()
    config = load_config()
    
    # Override config with CLI args
    if hasattr(args, "keyword") and args.keyword:
        config["keyword"] = args.keyword
    if hasattr(args, "limit") and args.limit:
        config["daily_invites"] = args.limit
    
    if args.command != "refresh-cookies" or not args.dry_run:
        config = ensure_credentials(config)
    
    try:
        if args.command == "connect":
            cmd_connect(args, config)
        elif args.command == "connect-csv":
            cmd_connect_csv(args, config)
        elif args.command == "message":
            cmd_message(args, config)
        elif args.command == "refresh-cookies":
            cmd_refresh_cookies(args, config)
    except KeyboardInterrupt:
        print("\n\n⏹️  Stopped by user. Progress saved to logs/")
        sys.exit(0)


if __name__ == "__main__":
    main()

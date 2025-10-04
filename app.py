#!/usr/bin/env python3
"""Simple interactive interface for LinkedIn automation CLI."""

import os
import subprocess
import sys
from pathlib import Path
from glob import glob

# ANSI color codes
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def clear_screen():
    """Clear terminal screen."""
    os.system('clear' if os.name == 'posix' else 'cls')

def print_header():
    """Print app header."""
    clear_screen()
    print(f"{Colors.CYAN}{Colors.BOLD}")
    print("╔═══════════════════════════════════════════════════╗")
    print("║   LinkedIn Automation Controller                 ║")
    print("║   Safe • Throttled • Logged                      ║")
    print("╚═══════════════════════════════════════════════════╝")
    print(f"{Colors.END}\n")

def find_csv_files():
    """Find all CSV files in current directory."""
    return [f for f in glob("*.csv") if os.path.isfile(f)]

def show_csv_preview(filename, lines=5):
    """Show preview of CSV file."""
    try:
        with open(filename, 'r') as f:
            preview = [f.readline().strip() for _ in range(lines)]
        return '\n'.join(preview)
    except Exception as e:
        return f"Error reading file: {e}"

def run_command(cmd):
    """Run a command and display output."""
    print(f"\n{Colors.YELLOW}Running: {' '.join(cmd)}{Colors.END}\n")
    input(f"{Colors.CYAN}Press Enter to continue...{Colors.END}")
    
    try:
        result = subprocess.run(cmd, cwd=os.getcwd())
        return result.returncode == 0
    except Exception as e:
        print(f"\n{Colors.RED}Error: {e}{Colors.END}")
        return False

def connect_csv_menu():
    """Menu for connecting via CSV."""
    while True:
        print_header()
        print(f"{Colors.BOLD}📋 Connect from CSV File{Colors.END}\n")
        
        csv_files = find_csv_files()
        
        if not csv_files:
            print(f"{Colors.RED}No CSV files found in current directory{Colors.END}")
            input(f"\n{Colors.CYAN}Press Enter to go back...{Colors.END}")
            return
        
        print(f"{Colors.GREEN}Available CSV files:{Colors.END}\n")
        for i, f in enumerate(csv_files, 1):
            size = os.path.getsize(f)
            with open(f) as file:
                line_count = sum(1 for _ in file) - 1  # Exclude header
            print(f"  {Colors.BOLD}{i}.{Colors.END} {f} ({line_count} URLs, {size/1024:.1f}KB)")
        
        print(f"\n  {Colors.BOLD}0.{Colors.END} Back to main menu")
        
        choice = input(f"\n{Colors.CYAN}Select CSV file: {Colors.END}")
        
        if choice == '0':
            return
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(csv_files):
                csv_file = csv_files[idx]
                
                # Show preview
                print(f"\n{Colors.YELLOW}Preview of {csv_file}:{Colors.END}")
                print("-" * 60)
                print(show_csv_preview(csv_file, 3))
                print("-" * 60)
                
                print(f"\n{Colors.BOLD}Options:{Colors.END}")
                print(f"  1. Dry-run (preview only)")
                print(f"  2. Send connection requests")
                print(f"  0. Cancel")
                
                action = input(f"\n{Colors.CYAN}Choose action: {Colors.END}")
                
                if action == '1':
                    run_command([sys.executable, "runner.py", "connect-csv", csv_file, "--dry-run"])
                    input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
                elif action == '2':
                    print(f"\n{Colors.YELLOW}⚠️  This will send REAL connection requests!{Colors.END}")
                    confirm = input(f"{Colors.CYAN}Type 'yes' to confirm: {Colors.END}")
                    if confirm.lower() == 'yes':
                        run_command([sys.executable, "runner.py", "connect-csv", csv_file])
                        input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
                
        except (ValueError, IndexError):
            print(f"{Colors.RED}Invalid selection{Colors.END}")
            input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")

def connect_keyword_menu():
    """Menu for connecting via keyword search."""
    print_header()
    print(f"{Colors.BOLD}🔍 Connect via Keyword Search{Colors.END}\n")
    
    keyword = input(f"{Colors.CYAN}Enter search keyword (or press Enter for default): {Colors.END}")
    if not keyword:
        keyword = None
    
    limit = input(f"{Colors.CYAN}Enter max connections (or press Enter for default 20): {Colors.END}")
    if not limit:
        limit = None
    else:
        try:
            limit = int(limit)
        except ValueError:
            print(f"{Colors.RED}Invalid number, using default{Colors.END}")
            limit = None
    
    print(f"\n{Colors.BOLD}Options:{Colors.END}")
    print(f"  1. Dry-run (preview only)")
    print(f"  2. Send connection requests")
    print(f"  0. Cancel")
    
    action = input(f"\n{Colors.CYAN}Choose action: {Colors.END}")
    
    cmd = [sys.executable, "runner.py", "connect"]
    if keyword:
        cmd.extend(["--keyword", keyword])
    if limit:
        cmd.extend(["--limit", str(limit)])
    
    if action == '1':
        run_command(cmd + ["--dry-run"])
        input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
    elif action == '2':
        print(f"\n{Colors.YELLOW}⚠️  This will send REAL connection requests!{Colors.END}")
        confirm = input(f"{Colors.CYAN}Type 'yes' to confirm: {Colors.END}")
        if confirm.lower() == 'yes':
            run_command(cmd)
            input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")

def message_menu():
    """Menu for sending messages."""
    print_header()
    print(f"{Colors.BOLD}💬 Send Messages from CSV{Colors.END}\n")
    
    csv_files = find_csv_files()
    
    if not csv_files:
        print(f"{Colors.RED}No CSV files found{Colors.END}")
        input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
        return
    
    print(f"{Colors.GREEN}Available CSV files:{Colors.END}\n")
    for i, f in enumerate(csv_files, 1):
        print(f"  {Colors.BOLD}{i}.{Colors.END} {f}")
    
    print(f"\n  {Colors.BOLD}0.{Colors.END} Cancel")
    
    choice = input(f"\n{Colors.CYAN}Select CSV file: {Colors.END}")
    
    if choice == '0':
        return
    
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(csv_files):
            csv_file = csv_files[idx]
            
            print(f"\n{Colors.YELLOW}Preview:{Colors.END}")
            print("-" * 60)
            print(show_csv_preview(csv_file, 3))
            print("-" * 60)
            
            print(f"\n{Colors.BOLD}Options:{Colors.END}")
            print(f"  1. Dry-run (preview only)")
            print(f"  2. Send messages")
            print(f"  0. Cancel")
            
            action = input(f"\n{Colors.CYAN}Choose action: {Colors.END}")
            
            if action == '1':
                run_command([sys.executable, "runner.py", "message", csv_file, "--dry-run"])
                input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
            elif action == '2':
                print(f"\n{Colors.YELLOW}⚠️  This will send REAL messages!{Colors.END}")
                confirm = input(f"{Colors.CYAN}Type 'yes' to confirm: {Colors.END}")
                if confirm.lower() == 'yes':
                    run_command([sys.executable, "runner.py", "message", csv_file])
                    input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
    
    except (ValueError, IndexError):
        print(f"{Colors.RED}Invalid selection{Colors.END}")
        input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")

def view_logs_menu():
    """Menu for viewing logs."""
    print_header()
    print(f"{Colors.BOLD}📊 View Logs{Colors.END}\n")
    
    logs_dir = Path("logs")
    if not logs_dir.exists():
        print(f"{Colors.YELLOW}No logs found. Run some commands first!{Colors.END}")
        input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
        return
    
    print(f"{Colors.BOLD}Options:{Colors.END}")
    print(f"  1. View actions log (all activity)")
    print(f"  2. View errors log")
    print(f"  3. View last 20 actions")
    print(f"  4. View last 20 errors")
    print(f"  0. Back")
    
    choice = input(f"\n{Colors.CYAN}Choose option: {Colors.END}")
    
    if choice == '1':
        os.system("cat logs/actions.csv | less" if os.path.exists("logs/actions.csv") else "echo 'No actions yet'")
    elif choice == '2':
        os.system("cat logs/errors.csv | less" if os.path.exists("logs/errors.csv") else "echo 'No errors yet'")
    elif choice == '3':
        os.system("tail -20 logs/actions.csv" if os.path.exists("logs/actions.csv") else "echo 'No actions yet'")
    elif choice == '4':
        os.system("tail -20 logs/errors.csv" if os.path.exists("logs/errors.csv") else "echo 'No errors yet'")
    
    input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")

def config_menu():
    """Menu for viewing/editing configuration."""
    print_header()
    print(f"{Colors.BOLD}⚙️  Configuration{Colors.END}\n")
    
    # Show current config
    if os.path.exists("config.yaml"):
        print(f"{Colors.GREEN}Current config.yaml:{Colors.END}")
        print("-" * 60)
        with open("config.yaml") as f:
            print(f.read())
        print("-" * 60)
    
    print(f"\n{Colors.BOLD}Options:{Colors.END}")
    print(f"  1. Edit config.yaml")
    print(f"  2. Edit .env (credentials)")
    print(f"  3. View current settings")
    print(f"  0. Back")
    
    choice = input(f"\n{Colors.CYAN}Choose option: {Colors.END}")
    
    if choice == '1':
        editor = os.environ.get('EDITOR', 'nano')
        os.system(f"{editor} config.yaml")
    elif choice == '2':
        editor = os.environ.get('EDITOR', 'nano')
        os.system(f"{editor} .env")
    elif choice == '3':
        print(f"\n{Colors.GREEN}Config file:{Colors.END}")
        os.system("cat config.yaml")
        print(f"\n{Colors.GREEN}Environment (.env):{Colors.END}")
        os.system("cat .env | sed 's/PASSWORD=.*/PASSWORD=***hidden***/g'")
        input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")

def main_menu():
    """Main application menu."""
    while True:
        print_header()
        
        # Show quick stats
        csv_count = len(find_csv_files())
        log_count = 0
        if os.path.exists("logs/actions.csv"):
            with open("logs/actions.csv") as f:
                log_count = sum(1 for _ in f) - 1
        
        print(f"{Colors.GREEN}Status:{Colors.END} {csv_count} CSV files • {log_count} logged actions\n")
        
        print(f"{Colors.BOLD}Main Menu:{Colors.END}\n")
        print(f"  {Colors.BOLD}1.{Colors.END} 🔗 Send connection requests (from CSV)")
        print(f"  {Colors.BOLD}2.{Colors.END} 🔍 Send connection requests (keyword search)")
        print(f"  {Colors.BOLD}3.{Colors.END} 💬 Send messages (from CSV)")
        print(f"  {Colors.BOLD}4.{Colors.END} 🔄 Refresh cookies")
        print(f"  {Colors.BOLD}5.{Colors.END} 📊 View logs")
        print(f"  {Colors.BOLD}6.{Colors.END} ⚙️  Configuration")
        print(f"  {Colors.BOLD}0.{Colors.END} 🚪 Exit")
        
        choice = input(f"\n{Colors.CYAN}Select option: {Colors.END}")
        
        if choice == '1':
            connect_csv_menu()
        elif choice == '2':
            connect_keyword_menu()
        elif choice == '3':
            message_menu()
        elif choice == '4':
            print_header()
            print(f"{Colors.BOLD}🔄 Refresh Cookies{Colors.END}\n")
            confirm = input(f"{Colors.CYAN}Refresh LinkedIn session? (yes/no): {Colors.END}")
            if confirm.lower() == 'yes':
                run_command([sys.executable, "runner.py", "refresh-cookies"])
                input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
        elif choice == '5':
            view_logs_menu()
        elif choice == '6':
            config_menu()
        elif choice == '0':
            print(f"\n{Colors.GREEN}Goodbye! 👋{Colors.END}\n")
            sys.exit(0)
        else:
            print(f"\n{Colors.RED}Invalid option{Colors.END}")
            input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")

if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.GREEN}Goodbye! 👋{Colors.END}\n")
        sys.exit(0)

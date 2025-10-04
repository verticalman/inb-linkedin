#!/usr/bin/env python3
"""LinkedIn profile scraper using inb library."""

import re
import sys
import json
from pathlib import Path

# Add inb to path
sys.path.insert(0, str(Path("inb/inb")))

try:
    from api import linkedin_api
except ImportError:
    linkedin_api = None


def extract_profile_id(url: str) -> str:
    """Extract LinkedIn profile ID from URL."""
    match = re.search(r'linkedin\.com/in/([^/?]+)', url)
    if match:
        return match.group(1)
    return url


def scrape_profile(profile_url: str, email: str, password: str) -> dict:
    """
    Scrape LinkedIn profile information.
    
    Returns dict with:
    - profile_id
    - first_name
    - last_name
    - full_name
    - headline
    - company
    - position
    - location
    - profile_pic_url
    - experience (list)
    - education (list)
    """
    if not linkedin_api:
        # Fallback: Parse from URL
        profile_id = extract_profile_id(profile_url)
        return {
            "profile_id": profile_id,
            "profile_url": profile_url,
            "first_name": profile_id.split('-')[0].title() if '-' in profile_id else profile_id,
            "last_name": "",
            "full_name": profile_id.replace('-', ' ').title(),
            "headline": "N/A",
            "company": "N/A",
            "position": "N/A",
            "location": "N/A",
            "profile_pic_url": f"https://ui-avatars.com/api/?name={profile_id}&size=200",
            "scraped": False,
            "error": "LinkedIn API not available"
        }
    
    try:
        # Use inb LinkedIn API
        linkedin = linkedin_api.LinkedIn(email, password, authenticate=True, debug=False)
        profile_id = extract_profile_id(profile_url)
        
        # Get profile data
        profile_data = linkedin.get_profile(profile_id)
        
        # Extract relevant fields
        result = {
            "profile_id": profile_id,
            "profile_url": profile_url,
            "first_name": profile_data.get('firstName', ''),
            "last_name": profile_data.get('lastName', ''),
            "full_name": f"{profile_data.get('firstName', '')} {profile_data.get('lastName', '')}".strip(),
            "headline": profile_data.get('headline', 'N/A'),
            "location": profile_data.get('locationName', 'N/A'),
            "profile_pic_url": profile_data.get('displayPictureUrl', ''),
            "scraped": True
        }
        
        # Extract company and position from experience
        experience = profile_data.get('experience', [])
        if experience:
            current_job = experience[0]  # Assume first is current
            result["company"] = current_job.get('companyName', 'N/A')
            result["position"] = current_job.get('title', 'N/A')
        else:
            result["company"] = "N/A"
            result["position"] = "N/A"
        
        return result
        
    except Exception as e:
        # Fallback on error
        profile_id = extract_profile_id(profile_url)
        return {
            "profile_id": profile_id,
            "profile_url": profile_url,
            "first_name": profile_id.split('-')[0].title() if '-' in profile_id else profile_id,
            "last_name": "",
            "full_name": profile_id.replace('-', ' ').title(),
            "headline": "N/A",
            "company": "N/A",
            "position": "N/A",
            "location": "N/A",
            "profile_pic_url": f"https://ui-avatars.com/api/?name={profile_id.replace('-', '+')}&size=200&background=0D8ABC&color=fff",
            "scraped": False,
            "error": str(e)
        }


def scrape_profiles_bulk(profile_urls: list, email: str, password: str, progress_callback=None) -> list:
    """
    Scrape multiple profiles.
    
    Args:
        profile_urls: List of LinkedIn URLs
        email: LinkedIn email
        password: LinkedIn password
        progress_callback: Optional function(current, total, profile_data) called after each scrape
    
    Returns:
        List of profile dicts
    """
    results = []
    total = len(profile_urls)
    
    for i, url in enumerate(profile_urls, 1):
        try:
            profile = scrape_profile(url, email, password)
            results.append(profile)
            
            if progress_callback:
                progress_callback(i, total, profile)
                
        except Exception as e:
            # Add failed entry
            profile_id = extract_profile_id(url)
            results.append({
                "profile_id": profile_id,
                "profile_url": url,
                "full_name": profile_id.replace('-', ' ').title(),
                "error": str(e),
                "scraped": False
            })
    
    return results


def scrape_from_csv(csv_file: str, email: str, password: str, url_column: str = None) -> list:
    """
    Scrape profiles from CSV file.
    
    Args:
        csv_file: Path to CSV file
        email: LinkedIn email
        password: LinkedIn password
        url_column: Column name with URLs (auto-detected if None)
    
    Returns:
        List of profile dicts
    """
    import csv
    
    # Read CSV
    with open(csv_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    # Auto-detect URL column
    if not url_column:
        for col in ['profile_url', 'linkedin', 'url', 'LinkedIn', 'Profile URL']:
            if col in rows[0]:
                url_column = col
                break
    
    if not url_column:
        raise ValueError("Could not find LinkedIn URL column in CSV")
    
    # Extract URLs
    urls = [row[url_column] for row in rows if row.get(url_column)]
    
    # Scrape profiles
    print(f"Scraping {len(urls)} profiles from {csv_file}...")
    
    def progress(current, total, profile):
        print(f"[{current}/{total}] {profile.get('full_name', 'Unknown')}")
    
    return scrape_profiles_bulk(urls, email, password, progress_callback=progress)


if __name__ == "__main__":
    # CLI usage
    import argparse
    
    parser = argparse.ArgumentParser(description="Scrape LinkedIn profiles")
    parser.add_argument("csv_file", help="CSV file with LinkedIn URLs")
    parser.add_argument("--email", required=True, help="LinkedIn email")
    parser.add_argument("--password", required=True, help="LinkedIn password")
    parser.add_argument("--output", default="scraped_profiles.json", help="Output JSON file")
    
    args = parser.parse_args()
    
    profiles = scrape_from_csv(args.csv_file, args.email, args.password)
    
    with open(args.output, 'w') as f:
        json.dump(profiles, f, indent=2)
    
    print(f"\nScraped {len(profiles)} profiles → {args.output}")

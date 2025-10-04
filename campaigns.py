#!/usr/bin/env python3
"""Campaign management system for LinkedIn automation."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

DB_FILE = Path("campaigns.db")

class CampaignManager:
    """Manage multi-step LinkedIn campaigns."""
    
    def __init__(self):
        self.conn = sqlite3.connect(str(DB_FILE), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema."""
        cursor = self.conn.cursor()
        
        # Campaigns table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS campaigns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Contacts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_url TEXT UNIQUE NOT NULL,
                profile_id TEXT,
                first_name TEXT,
                last_name TEXT,
                full_name TEXT,
                headline TEXT,
                company TEXT,
                position TEXT,
                location TEXT,
                profile_pic_url TEXT,
                scraped_at TEXT,
                scraped_data TEXT
            )
        """)
        
        # Campaign contacts (many-to-many)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS campaign_contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaign_id INTEGER NOT NULL,
                contact_id INTEGER NOT NULL,
                status TEXT DEFAULT 'pending',
                step TEXT DEFAULT 'connection_request',
                selected BOOLEAN DEFAULT 1,
                connection_sent_at TEXT,
                connection_accepted_at TEXT,
                message_sent_at TEXT,
                message_replied_at TEXT,
                notes TEXT,
                FOREIGN KEY (campaign_id) REFERENCES campaigns(id),
                FOREIGN KEY (contact_id) REFERENCES contacts(id),
                UNIQUE(campaign_id, contact_id)
            )
        """)
        
        # Activity log
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaign_id INTEGER,
                contact_id INTEGER,
                action TEXT NOT NULL,
                status TEXT NOT NULL,
                details TEXT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (campaign_id) REFERENCES campaigns(id),
                FOREIGN KEY (contact_id) REFERENCES contacts(id)
            )
        """)
        
        self.conn.commit()
    
    def create_campaign(self, name: str, description: str = "") -> int:
        """Create a new campaign."""
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO campaigns (name, description) VALUES (?, ?)",
            (name, description)
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def get_campaigns(self) -> List[Dict]:
        """Get all campaigns."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT c.*,
                   COUNT(DISTINCT cc.contact_id) as total_contacts,
                   SUM(CASE WHEN cc.selected = 1 THEN 1 ELSE 0 END) as selected_contacts,
                   SUM(CASE WHEN cc.connection_sent_at IS NOT NULL THEN 1 ELSE 0 END) as connections_sent,
                   SUM(CASE WHEN cc.connection_accepted_at IS NOT NULL THEN 1 ELSE 0 END) as connections_accepted,
                   SUM(CASE WHEN cc.message_sent_at IS NOT NULL THEN 1 ELSE 0 END) as messages_sent
            FROM campaigns c
            LEFT JOIN campaign_contacts cc ON c.id = cc.campaign_id
            GROUP BY c.id
            ORDER BY c.created_at DESC
        """)
        return [dict(row) for row in cursor.fetchall()]
    
    def get_campaign(self, campaign_id: int) -> Optional[Dict]:
        """Get campaign details."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM campaigns WHERE id = ?", (campaign_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def update_campaign(self, campaign_id: int, **kwargs):
        """Update campaign fields."""
        updates = []
        values = []
        for key, value in kwargs.items():
            updates.append(f"{key} = ?")
            values.append(value)
        
        values.append(datetime.now().isoformat())
        values.append(campaign_id)
        
        cursor = self.conn.cursor()
        cursor.execute(
            f"UPDATE campaigns SET {', '.join(updates)}, updated_at = ? WHERE id = ?",
            values
        )
        self.conn.commit()
    
    def add_or_get_contact(self, profile_url: str, **data) -> int:
        """Add contact or get existing ID."""
        cursor = self.conn.cursor()
        
        # Try to get existing
        cursor.execute("SELECT id FROM contacts WHERE profile_url = ?", (profile_url,))
        row = cursor.fetchone()
        if row:
            # Update data if provided
            if data:
                updates = []
                values = []
                for key, value in data.items():
                    updates.append(f"{key} = ?")
                    values.append(value)
                values.append(profile_url)
                cursor.execute(
                    f"UPDATE contacts SET {', '.join(updates)} WHERE profile_url = ?",
                    values
                )
                self.conn.commit()
            return row[0]
        
        # Insert new
        fields = ["profile_url"] + list(data.keys())
        placeholders = ["?"] * len(fields)
        values = [profile_url] + list(data.values())
        
        cursor.execute(
            f"INSERT INTO contacts ({', '.join(fields)}) VALUES ({', '.join(placeholders)})",
            values
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def add_contact_to_campaign(self, campaign_id: int, contact_id: int, selected: bool = True):
        """Add contact to campaign."""
        cursor = self.conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO campaign_contacts (campaign_id, contact_id, selected) VALUES (?, ?, ?)",
                (campaign_id, contact_id, selected)
            )
            self.conn.commit()
        except sqlite3.IntegrityError:
            # Already exists, update selection
            cursor.execute(
                "UPDATE campaign_contacts SET selected = ? WHERE campaign_id = ? AND contact_id = ?",
                (selected, campaign_id, contact_id)
            )
            self.conn.commit()
    
    def get_campaign_contacts(self, campaign_id: int, selected_only: bool = False) -> List[Dict]:
        """Get contacts in a campaign."""
        cursor = self.conn.cursor()
        
        query = """
            SELECT c.*, cc.selected, cc.status, cc.step,
                   cc.connection_sent_at, cc.connection_accepted_at,
                   cc.message_sent_at, cc.notes
            FROM contacts c
            JOIN campaign_contacts cc ON c.id = cc.contact_id
            WHERE cc.campaign_id = ?
        """
        
        if selected_only:
            query += " AND cc.selected = 1"
        
        cursor.execute(query, (campaign_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    def update_contact_selection(self, campaign_id: int, contact_id: int, selected: bool):
        """Update contact selection status."""
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE campaign_contacts SET selected = ? WHERE campaign_id = ? AND contact_id = ?",
            (selected, campaign_id, contact_id)
        )
        self.conn.commit()
    
    def bulk_update_selection(self, campaign_id: int, contact_ids: List[int], selected: bool):
        """Update multiple contacts selection."""
        cursor = self.conn.cursor()
        placeholders = ','.join(['?'] * len(contact_ids))
        cursor.execute(
            f"UPDATE campaign_contacts SET selected = ? WHERE campaign_id = ? AND contact_id IN ({placeholders})",
            [selected, campaign_id] + contact_ids
        )
        self.conn.commit()
    
    def update_contact_step(self, campaign_id: int, contact_id: int, step: str, status: str = "completed"):
        """Update campaign step for contact."""
        cursor = self.conn.cursor()
        
        timestamp = datetime.now().isoformat()
        updates = {"status": status}
        
        if step == "connection_request":
            updates["connection_sent_at"] = timestamp
            updates["step"] = "awaiting_acceptance"
        elif step == "connection_accepted":
            updates["connection_accepted_at"] = timestamp
            updates["step"] = "ready_for_message"
        elif step == "message_sent":
            updates["message_sent_at"] = timestamp
            updates["step"] = "message_sent"
        
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [campaign_id, contact_id]
        
        cursor.execute(
            f"UPDATE campaign_contacts SET {set_clause} WHERE campaign_id = ? AND contact_id = ?",
            values
        )
        self.conn.commit()
        
        # Log activity
        self.log_activity(campaign_id, contact_id, step, status)
    
    def log_activity(self, campaign_id: int, contact_id: int, action: str, status: str, details: str = ""):
        """Log campaign activity."""
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO activity_log (campaign_id, contact_id, action, status, details) VALUES (?, ?, ?, ?, ?)",
            (campaign_id, contact_id, action, status, details)
        )
        self.conn.commit()
    
    def get_activity_log(self, campaign_id: Optional[int] = None, limit: int = 100) -> List[Dict]:
        """Get activity log."""
        cursor = self.conn.cursor()
        
        query = """
            SELECT a.*, c.full_name as contact_name, camp.name as campaign_name
            FROM activity_log a
            LEFT JOIN contacts c ON a.contact_id = c.id
            LEFT JOIN campaigns camp ON a.campaign_id = camp.id
        """
        
        if campaign_id:
            query += " WHERE a.campaign_id = ?"
            query += f" ORDER BY a.timestamp DESC LIMIT {limit}"
            cursor.execute(query, (campaign_id,))
        else:
            query += f" ORDER BY a.timestamp DESC LIMIT {limit}"
            cursor.execute(query)
        
        return [dict(row) for row in cursor.fetchall()]
    
    def get_campaign_stats(self, campaign_id: int) -> Dict:
        """Get detailed campaign statistics."""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_contacts,
                SUM(CASE WHEN selected = 1 THEN 1 ELSE 0 END) as selected,
                SUM(CASE WHEN step = 'pending' THEN 1 ELSE 0 END) as pending,
                SUM(CASE WHEN step = 'awaiting_acceptance' THEN 1 ELSE 0 END) as awaiting_acceptance,
                SUM(CASE WHEN step = 'ready_for_message' THEN 1 ELSE 0 END) as ready_for_message,
                SUM(CASE WHEN step = 'message_sent' THEN 1 ELSE 0 END) as message_sent,
                SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed
            FROM campaign_contacts
            WHERE campaign_id = ?
        """, (campaign_id,))
        
        return dict(cursor.fetchone())
    
    def close(self):
        """Close database connection."""
        self.conn.close()

# Singleton instance
_manager = None

def get_campaign_manager() -> CampaignManager:
    """Get or create campaign manager singleton."""
    global _manager
    if _manager is None:
        _manager = CampaignManager()
    return _manager

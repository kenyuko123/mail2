#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REG MAIL - Professional Email Management System
Version 4.0 Premium Edition - Vietnamese Support
Developed by SuperNinja AI
"""

import requests
import random
import string
import os
import json
import time
import re
import csv
import sys
import platform
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
from colorama import Fore, Style, init, Back
import threading
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

def kenyuko_security_lock():
    print("============================")
    print()
    print("           Kenyuko")
    print()
    print("============================")
    password = input("Vui lòng nhập mật khẩu: ")

    if password != "kenyuko":
        print("Sai mật khẩu!")
        sys.exit(0)
# Initialize colorama
init(autoreset=True)

# =========================================================
# CONFIGURATION & CONSTANTS
# =========================================================

VERSION = "4.0 PREMIUM EDITION - VIETNAMESE VERSION"
CONFIG_FILE = "mail_config.json"
LOG_FILE = "mail_operations.log"
STATS_FILE = "mail_statistics.json"
EMAIL_DB_FILE = "email_database.json"
BACKUP_DIR = "backups"
EXPORT_DIR = "exports"

# Create necessary directories
os.makedirs(BACKUP_DIR, exist_ok=True)
os.makedirs(EXPORT_DIR, exist_ok=True)

# Load or create configuration
def load_config():
    """Load configuration from file or create default"""
    default_config = {
        "default_threads": 20,
        "default_amount": 10,
        "auto_save": True,
        "export_format": "txt",
        "timeout": 15,
        "retry_attempts": 3,
        "language": "vi",
        "show_statistics": True,
        "confirm_deletions": True,
        "save_format": "easy_copy"  # New: easy_copy or standard
    }
    
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return {**default_config, **config}
        except Exception as e:
            print(f"{Fore.YELLOW}! Cảnh báo: Không thể tải cấu hình, dùng mặc định / Warning: Could not load config, using defaults")
            return default_config
    return default_config

def save_config(config):
    """Save configuration to file"""
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"{Fore.RED}X Lỗi lưu cấu hình / Error saving config: {e}")
        return False

CONFIG = load_config()

# Lock for thread-safe file operations
file_lock = threading.Lock()

# =========================================================
# ICONS - 10 Icons cho Tool
# =========================================================

ICONS = {
    "email": "📧",
    "create": "✨",
    "manage": "⚙️",
    "export": "💾",
    "stats": "📊",
    "config": "🔧",
    "search": "🔍",
    "delete": "🗑️",
    "success": "✅",
    "error": "❌",
    "info": "ℹ️",
    "warning": "⚠️",
    "star": "⭐",
    "rocket": "🚀",
    "database": "🗃️",
    "save": "💾",
    "provider": "🌐"
}

# =========================================================
# SCREEN MANAGEMENT
# =========================================================

def clear_screen():
    """Clear the terminal screen"""
    if platform.system() == "Windows":
        os.system('cls')
    else:
        os.system('clear')

def display_menu(title: str, options: List[Tuple[str, str]], subtitle: str = ""):
    """Display clean menu with icons"""
    clear_screen()
    
    # Header
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 80}")
    print(f"{title.center(80)}")
    if subtitle:
        print(f"{subtitle.center(80)}")
    print(f"{'=' * 80}\n")
    
    # Options
    for num, desc in options:
        print(f"  {Fore.GREEN}{num}.{Style.RESET_ALL} {Fore.WHITE}{desc}")
    
    print(f"\n{Fore.CYAN}{'-' * 80}")

# =========================================================
# EMAIL VALIDATION & UTILITY FUNCTIONS
# =========================================================

def is_valid_email(email: str) -> bool:
    """Validate email format"""
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def generate_random_string(length: int = 10) -> str:
    """Generate random string"""
    chars = string.ascii_lowercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def generate_random_password(length: int = 12) -> str:
    """Generate secure random password"""
    chars = string.ascii_letters + string.digits + "!@#$%"
    return ''.join(random.choice(chars) for _ in range(length))

# =========================================================
# EMAIL DATABASE & STORAGE
# =========================================================

class EmailDatabase:
    """Enhanced email database management with Vietnamese support"""
    
    def __init__(self):
        self.db_file = EMAIL_DB_FILE
        self.emails = self.load_database()
    
    def load_database(self) -> List[Dict]:
        """Load emails from database file"""
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"{Fore.YELLOW}! Cảnh báo: Không thể tải database / Warning: Could not load database")
                return []
        return []
    
    def save_database(self) -> bool:
        """Save emails to database file"""
        try:
            with file_lock:
                with open(self.db_file, 'w', encoding='utf-8') as f:
                    json.dump(self.emails, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"{Fore.RED}X Lỗi lưu database / Error saving database: {e}")
            return False
    
    def add_email(self, email_data: Dict) -> bool:
        """Add email to database"""
        try:
            email_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            email_data['id'] = len(self.emails) + 1
            email_data['status'] = 'active'
            email_data['notes'] = ''
            email_data['tags'] = []
            
            self.emails.append(email_data)
            return self.save_database()
        except Exception as e:
            print(f"{Fore.RED}X Lỗi thêm email / Error adding email: {e}")
            return False
    
    def get_emails_by_provider(self, provider: str) -> List[Dict]:
        """Get emails by provider"""
        return [e for e in self.emails if e.get('provider') == provider]
    
    def search_emails(self, query: str) -> List[Dict]:
        """Search emails by query"""
        query = query.lower()
        return [e for e in self.emails if query in e['email'].lower()]
    
    def delete_email(self, email: str) -> bool:
        """Delete email from database"""
        try:
            self.emails = [e for e in self.emails if e['email'] != email]
            return self.save_database()
        except Exception as e:
            print(f"{Fore.RED}X Lỗi xóa email / Error deleting email: {e}")
            return False
    
    def export_emails(self, format: str = 'txt', provider: str = None, 
                      filename: str = None) -> Optional[str]:
        """Export emails with easy copy format"""
        emails = self.get_emails_by_provider(provider) if provider else self.emails
        
        if not emails:
            print(f"{Fore.YELLOW}! Không có email để xuất / No emails to export")
            return None
        
        timestamp = int(time.time())
        
        try:
            if format == 'txt':
                if not filename:
                    filename = f"{EXPORT_DIR}/emails_export_{provider or 'all'}_{timestamp}.txt"
                with open(filename, 'w', encoding='utf-8') as f:
                    # Easy copy format
                    f.write(f"{ICONS['database']} EMAIL ACCOUNTS - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"{ICONS['success']} {'=' * 70}\n\n")
                    for i, email in enumerate(emails, 1):
                        pw_display = email['password'] if email.get('password') else "NO PASSWORD / KHÔNG CẦN MK"
                        f.write(f"{ICONS['email']} [{i}] {email['email']}\n")
                        f.write(f"{ICONS['key']} Password: {pw_display}\n")
                        f.write(f"{ICONS['provider']} Provider: {email['provider']}\n")
                        f.write(f"{ICONS['info']} Format copy: {email['email']}|{email.get('password', '')}\n")
                        f.write(f"{'-' * 70}\n\n")
            
            elif format == 'csv':
                if not filename:
                    filename = f"{EXPORT_DIR}/emails_export_{provider or 'all'}_{timestamp}.csv"
                with open(filename, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Email', 'Password', 'Provider', 'Created At', 'Status'])
                    for email in emails:
                        pw = email.get('password', 'NO PASSWORD')
                        writer.writerow([email['email'], pw, email['provider'], 
                                       email['created_at'], email['status']])
            
            elif format == 'json':
                if not filename:
                    filename = f"{EXPORT_DIR}/emails_export_{provider or 'all'}_{timestamp}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(emails, f, indent=2, ensure_ascii=False)
            
            return filename
            
        except Exception as e:
            print(f"{Fore.RED}X Lỗi xuất email / Error exporting emails: {e}")
            return None

# Add key icon
ICONS['key'] = "🔑"

# Initialize database
EMAIL_DB = EmailDatabase()

# =========================================================
# STATISTICS MANAGEMENT
# =========================================================

class Statistics:
    """Enhanced statistics tracking with Vietnamese"""
    
    def __init__(self):
        self.stats_file = STATS_FILE
        self.stats = self.load_stats()
    
    def load_stats(self) -> Dict:
        """Load statistics from file"""
        if os.path.exists(self.stats_file):
            try:
                with open(self.stats_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {
            "total_emails_created": 0,
            "emails_by_provider": {},
            "successful_operations": 0,
            "failed_operations": 0,
            "total_exports": 0,
            "total_imports": 0,
            "total_deletions": 0,
            "last_updated": None
        }
    
    def save_stats(self) -> bool:
        """Save statistics to file"""
        try:
            self.stats["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                json.dump(self.stats, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"{Fore.RED}X Lỗi lưu thống kê / Error saving statistics: {e}")
            return False
    
    def increment_email_count(self, provider: str) -> None:
        """Increment email creation count"""
        self.stats["total_emails_created"] += 1
        
        if provider not in self.stats["emails_by_provider"]:
            self.stats["emails_by_provider"][provider] = 0
        self.stats["emails_by_provider"][provider] += 1
        
        self.stats["successful_operations"] += 1
        self.save_stats()
    
    def increment_failed(self) -> None:
        """Increment failed operations count"""
        self.stats["failed_operations"] += 1
        self.save_stats()
    
    def increment_exports(self) -> None:
        """Increment export count"""
        self.stats["total_exports"] += 1
        self.save_stats()
    
    def increment_deletions(self) -> None:
        """Increment deletion count"""
        self.stats["total_deletions"] += 1
        self.save_stats()
    
    def get_success_rate(self) -> float:
        """Calculate success rate"""
        total = self.stats["successful_operations"] + self.stats["failed_operations"]
        if total == 0:
            return 0.0
        return (self.stats["successful_operations"] / total) * 100
    
    def display_stats(self) -> None:
        """Display comprehensive statistics with Vietnamese"""
        success_rate = self.get_success_rate()
        
        print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 80}")
        print(f"{'THỐNG KÊ TOÀN DIỆN - COMPREHENSIVE STATISTICS'.center(80)}")
        print(f"{'=' * 80}")
        
        # Main stats
        print(f"\n{Fore.CYAN}📧 Tổng Email / Total Emails: {Fore.WHITE}{str(self.stats['total_emails_created']).rjust(20)}")
        print(f"{Fore.GREEN}✅ Thành công / Successful: {Fore.WHITE}{str(self.stats['successful_operations']).rjust(18)}")
        print(f"{Fore.RED}❌ Thất bại / Failed: {Fore.WHITE}{str(self.stats['failed_operations']).rjust(23)}")
        print(f"{Fore.CYAN}📊 Tỷ lệ thành công / Success Rate: {Fore.WHITE}{f'{success_rate:.1f}%'.rjust(19)}")
        
        # Export/Import stats
        print(f"\n{Fore.CYAN}💾 Tổng xuất / Total Exports: {Fore.WHITE}{str(self.stats['total_exports']).rjust(25)}")
        print(f"{Fore.CYAN}🗑️ Tổng xóa / Total Deletions: {Fore.WHITE}{str(self.stats['total_deletions']).rjust(23)}")
        
        # By provider
        print(f"\n{Fore.YELLOW}🌐 Theo nhà cung cấp / By Provider:")
        if self.stats['emails_by_provider']:
            for provider, count in sorted(self.stats['emails_by_provider'].items(), 
                                       key=lambda x: x[1], reverse=True)[:10]:
                print(f"  {Fore.CYAN}* {provider}: {Fore.WHITE}{count}")
        else:
            print(f"  {Fore.WHITE}(Không có dữ liệu / No data)")
        
        print(f"\n{Fore.CYAN}{'=' * 80}")
        print(f"Cập nhật lần cuối / Last Updated: {self.stats.get('last_updated', 'Never')}")
        print(f"{'=' * 80}\n")

# Initialize statistics
STATS = Statistics()

# =========================================================
# API PROVIDERS - Updated with Vietnamese
# =========================================================

# API 1: mail.tm
def get_mailtm_domains():
    """Get available domains from mail.tm"""
    try:
        r = requests.get("https://api.mail.tm/domains", timeout=CONFIG['timeout'])
        r.raise_for_status()
        return [d["domain"] for d in r.json().get("hydra:member", [])]
    except Exception as e:
        return []

def create_mailtm():
    """Create email using mail.tm API"""
    domains = get_mailtm_domains()
    if not domains:
        raise RuntimeError("mail.tm không lấy được domain! / Cannot get domains!")
    
    email = f"{generate_random_string()}@{random.choice(domains)}"
    pw = generate_random_password()
    
    for attempt in range(CONFIG['retry_attempts']):
        try:
            r = requests.post("https://api.mail.tm/accounts", json={
                "address": email,
                "password": pw
            }, timeout=CONFIG['timeout'])
            
            if r.status_code in (200, 201):
                email_data = {
                    'email': email,
                    'password': pw,
                    'provider': 'mail.tm',
                    'token': r.json().get('id', '')
                }
                return email_data
        except Exception as e:
            if attempt == CONFIG['retry_attempts'] - 1:
                raise RuntimeError(f"mail.tm error: {str(e)}")
            time.sleep(1)

# API 2: tempmail.plus
PLUS_DOMAINS = [
    "mailto.plus",
    "fexpost.com",
    "fexbox.org",
    "mailbox.in.ua",
    "rover.info",
    "chitthi.in",
    "fextemp.com",
    "any.pink",
    "merepost.com",
]

def create_tempmail_plus():
    """Create email using tempmail.plus API - KHÔNG CẦN PASSWORD / NO PASSWORD"""
    local = generate_random_string()
    domain = random.choice(PLUS_DOMAINS)
    email = f"{local}@{domain}"
    
    for attempt in range(CONFIG['retry_attempts']):
        try:
            payload = {
                "email": email,
                "mailbox_ttl": 7
            }
            
            r = requests.post("https://tempmail.plus/api/mails", json=payload, 
                            timeout=CONFIG['timeout'])
            
            if r.status_code in (200, 201):
                email_data = {
                    'email': email,
                    'password': '',  # Không cần mật khẩu
                    'provider': 'tempmail.plus',
                    'domain': domain
                }
                return email_data
        except Exception as e:
            if attempt == CONFIG['retry_attempts'] - 1:
                raise RuntimeError(f"tempmail.plus error: {str(e)}")
            time.sleep(1)

# API 3: tempmail.lol - KHÔNG CẦN PASSWORD
def create_tempmail_lol():
    """Create email using tempmail.lol API - KHÔNG CẦN PASSWORD / NO PASSWORD"""
    try:
        r = requests.get("https://api.tempmail.lol/generate", timeout=CONFIG['timeout'])
        if r.status_code == 200:
            j = r.json()
            email_data = {
                'email': j["address"],
                'password': '',  # Không cần mật khẩu
                'provider': 'tempmail.lol',
                'token': j["token"]
            }
            return email_data
        raise RuntimeError("tempmail.lol lỗi! / error!")
    except Exception as e:
        raise RuntimeError(f"tempmail.lol error: {str(e)}")

# API 4: maildrop.cc - KHÔNG CẦN PASSWORD
def create_maildrop():
    """Create email using maildrop.cc - KHÔNG CẦN PASSWORD / NO PASSWORD"""
    email = f"{generate_random_string()}@maildrop.cc"
    email_data = {
        'email': email,
        'password': '',  # Không cần mật khẩu
        'provider': 'maildrop.cc'
    }
    return email_data

# API 5: guerrillamail.com
def create_guerrillamail():
    """Create email using guerrillamail.com API - KHÔNG CẦN PASSWORD / NO PASSWORD"""
    try:
        r = requests.get("https://api.guerrillamail.com/ajax.php?f=get_email_address",
                        timeout=CONFIG['timeout'])
        if r.status_code == 200:
            data = r.json()
            email_data = {
                'email': data['email_addr'],
                'password': '',  # Không cần mật khẩu
                'provider': 'guerrillamail',
                'sid_token': data.get('sid_token', '')
            }
            return email_data
        raise RuntimeError("guerrillamail error")
    except Exception as e:
        raise RuntimeError(f"guerrillamail error: {str(e)}")

# API 6: 10minutemail.com - KHÔNG CẦN PASSWORD
def create_10minutemail():
    """Create email using 10minutemail.com API - KHÔNG CẦN PASSWORD / NO PASSWORD"""
    try:
        r = requests.get("https://10minutemail.com/address.sock.php",
                        timeout=CONFIG['timeout'])
        if r.status_code == 200:
            data = r.json()
            email_data = {
                'email': data.get('address', ''),
                'password': '',  # Không cần mật khẩu
                'provider': '10minutemail',
                'expires': data.get('expiresIn', 600)
            }
            return email_data
        raise RuntimeError("10minutemail error")
    except Exception as e:
        raise RuntimeError(f"10minutemail error: {str(e)}")

# API 7: temp-mail.org - KHÔNG CẦN PASSWORD
TEMP_MAIL_DOMAINS = ["temp-mail.org", "1secmail.com", "1secmail.org", "1secmail.net"]

def create_temp_mail_org():
    """Create email using temp-mail.org API - KHÔNG CẦN PASSWORD / NO PASSWORD"""
    domain = random.choice(TEMP_MAIL_DOMAINS)
    email = f"{generate_random_string()}@{domain}"
    
    email_data = {
        'email': email,
        'password': '',  # Không cần mật khẩu
        'provider': 'temp-mail.org',
        'domain': domain
    }
    return email_data

# API 8: throwaway.email - KHÔNG CẦN PASSWORD
def create_throwaway_email():
    """Create email using throwaway.email API - KHÔNG CẦN PASSWORD / NO PASSWORD"""
    try:
        r = requests.get("https://throwaway.email/api/generate", timeout=CONFIG['timeout'])
        if r.status_code == 200:
            data = r.json()
            email_data = {
                'email': data.get('email', ''),
                'password': '',  # Không cần mật khẩu
                'provider': 'throwaway.email'
            }
            return email_data
        raise RuntimeError("throwaway.email error")
    except Exception as e:
        raise RuntimeError(f"throwaway.email error: {str(e)}")

# API 9: mail.gw
def create_mail_gw():
    """Create email using mail.gw API"""
    try:
        r = requests.get("https://api.mail.gw/accounts", timeout=CONFIG['timeout'])
        if r.status_code != 200:
            # Fallback: create manually
            domains = ["@mail.gw"]
            email = f"{generate_random_string()}{random.choice(domains)}"
            pw = generate_random_password()
            
            r2 = requests.post("https://api.mail.gw/accounts", json={
                "address": email,
                "password": pw
            }, timeout=CONFIG['timeout'])
            
            if r2.status_code in (200, 201):
                email_data = {
                    'email': email,
                    'password': pw,
                    'provider': 'mail.gw',
                    'id': r2.json().get('id', '')
                }
                return email_data
        raise RuntimeError("mail.gw error")
    except Exception as e:
        raise RuntimeError(f"mail.gw error: {str(e)}")

# API 10: emailfake.com - KHÔNG CẦN PASSWORD
EMAILFAKE_DOMAINS = ["gmailfake.com", "yopmailfake.com", "emailfake.com", "sharklasers.com"]

def create_emailfake():
    """Create email using emailfake.com - KHÔNG CẦN PASSWORD / NO PASSWORD"""
    domain = random.choice(EMAILFAKE_DOMAINS)
    email = f"{generate_random_string()}@{domain}"
    
    email_data = {
        'email': email,
        'password': '',  # Không cần mật khẩu
        'provider': 'emailfake.com',
        'domain': domain
    }
    return email_data

# API Map with icons and Vietnamese
API_MAP = {
    "1": ("📧 mail.tm (có MK)", create_mailtm, "mailtm_generated.txt"),
    "2": ("✉️ tempmail.plus (9 domains, KHÔNG CẦN MK)", create_tempmail_plus, "tempmail_plus_generated.txt"),
    "3": ("🌟 tempmail.lol (KHÔNG CẦN MK)", create_tempmail_lol, "tempmail_lol_generated.txt"),
    "4": ("📮 maildrop.cc (KHÔNG CẦN MK)", create_maildrop, "maildrop_generated.txt"),
    "5": ("⚡ guerrillamail.com (KHÔNG CẦN MK)", create_guerrillamail, "guerrillamail_generated.txt"),
    "6": ("⏰ 10minutemail.com (KHÔNG CẦN MK)", create_10minutemail, "10minutemail_generated.txt"),
    "7": ("📫 temp-mail.org (4 domains, KHÔNG CẦN MK)", create_temp_mail_org, "temp_mail_org_generated.txt"),
    "8": ("🎯 throwaway.email (KHÔNG CẦN MK)", create_throwaway_email, "throwaway_generated.txt"),
    "9": ("💼 mail.gw (có MK)", create_mail_gw, "mail_gw_generated.txt"),
    "10": ("🎪 emailfake.com (4 domains, KHÔNG CẦN MK)", create_emailfake, "emailfake_generated.txt"),
}

# =========================================================
# WORKER FUNCTION
# =========================================================

def worker(api_func, provider_name, index):
    """Worker function for creating emails"""
    try:
        result = api_func()
        
        if isinstance(result, dict):
            email = result['email']
            pw = result.get('password', '')
            
            # Save to database
            EMAIL_DB.add_email(result)
            
            # Update statistics
            STATS.increment_email_count(provider_name)
            
            pw_display = pw if pw else "NO PASSWORD / KHÔNG CẦN MK"
            msg = f"[{index}] ✅ {email} | 🔑 {pw_display}"
            return True, msg
        
    except Exception as e:
        STATS.increment_failed()
        return False, f"[{index}] ❌ Lỗi / Error: {e}"

# =========================================================
# BATCH EMAIL CREATION
# =========================================================

def batch_create_emails(api_choice: str, amount: int, threads: int) -> Tuple[int, int]:
    """Create emails in batch with threading"""
    name, api_func, out_file = API_MAP.get(api_choice, (None, None, None))
    if not api_func:
        return 0, 0
    
    # Display header
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 80}")
    print(f"{'ĐANG TẠO EMAIL - CREATING EMAILS'.center(80)}")
    print(f"{'=' * 80}")
    print(f"\n{Fore.CYAN}🌐 Nhà cung cấp / Provider: {Fore.WHITE}{name}")
    print(f"{Fore.CYAN}📊 Số lượng / Amount: {Fore.WHITE}{amount}")
    print(f"{Fore.CYAN}⚡ Luồng / Threads: {Fore.WHITE}{threads}")
    
    # Progress tracking
    total = 0
    failed = 0
    
    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = {executor.submit(worker, api_func, name, i+1): i+1 
                  for i in range(amount)}
        
        for future in as_completed(futures):
            ok, msg = future.result()
            
            if ok:
                total += 1
                print(f"{Fore.GREEN}{msg}")
            else:
                failed += 1
                print(f"{Fore.RED}{msg}")
    
    # Final results
    print(f"\n{Fore.GREEN}{Style.BRIGHT}{'=' * 80}")
    print(f"{'HOÀN THÀNH! - COMPLETED!'.center(80)}")
    print(f"{'=' * 80}")
    print(f"{Fore.GREEN}✅ Thành công / Successful: {Fore.WHITE}{total}")
    print(f"{Fore.RED}❌ Thất bại / Failed: {Fore.WHITE}{failed}")
    print(f"{'=' * 80}\n")
    
    return total, failed

# =========================================================
# MENU DISPLAY FUNCTIONS
# =========================================================

def display_banner():
    """Display REG MAIL banner with icons"""
    banner_text = """
{Fore.CYAN}{Style.BRIGHT}{'=' * 80}
{'                                                                              '}
{'  🚀 REG MAIL - HỆ THỐNG QUẢN LÝ EMAIL CHUYÊN NGHIỆP v4.0                     '}
{'     PROFESSIONAL EMAIL MANAGEMENT SYSTEM                                     '}
{'                                                                              '}
{'  ==================== FEATURES - TÍNH NĂNG ====================            '}
{'   🌐 Multiple Email Providers    ⚙️ Advanced Management   💾 Export/Import     '}
{'   📊 Real-time Statistics        🗃️ Secure Storage       ✨ Fast Creation      '}
{'   🔍 Search & Filter           💾 Easy Copy Format      🔧 Configuration       '}
{'                                                                              '}
{'=' * 80}
"""
    print(banner_text)

def display_main_menu():
    """Display enhanced main menu with Vietnamese"""
    options = [
        ("1", f"{ICONS['create']} Tạo Email Nhanh / Quick Create"),
        ("2", f"{ICONS['create']} Tạo Email Tùy Chỉnh / Custom Create"),
        ("3", f"{ICONS['manage']} Quản Lý Email / Manage Emails"),
        ("4", f"{ICONS['export']} Xuất Email / Export Emails"),
        ("5", f"{ICONS['stats']} Xem Thống Kê / View Statistics"),
        ("6", f"{ICONS['config']} Cấu Hình Hệ Thống / System Config"),
        ("7", f"{ICONS['search']} Tìm Kiếm Nâng Cao / Advanced Search"),
        ("8", f"{ICONS['database']} Backup & Phục Hồi / Backup & Restore"),
        ("9", f"{ICONS['info']} Giới Thiệu / About"),
        ("0", f"{ICONS['error']} Thoát / Exit")
    ]
    
    display_menu(
        "🚀 REG MAIL - HỆ THỐNG QUẢN LÝ EMAIL CHUYÊN NGHIỆP",
        options,
        "Chọn tùy chọn để bắt đầu / Choose an option to get started"
    )

def display_provider_menu(title: str = "CHỌN NHÀ CUNG CẤP / SELECT EMAIL PROVIDER"):
    """Display provider selection menu"""
    options = []
    
    for num, (name, _, _) in API_MAP.items():
        options.append((num, name))
    
    options.append(("A", f"{ICONS['rocket']} Tạo từ tất cả providers (10 APIs)"))
    options.append(("0", f"{ICONS['error']} Quay lại / Back"))
    
    display_menu(title, options)

def display_export_menu():
    """Display export format menu"""
    options = [
        ("1", f"{ICONS['export']} TXT Format (Dễ sao chép / Easy copy)"),
        ("2", f"{ICONS['export']} CSV Format (Excel compatible)"),
        ("3", f"{ICONS['export']} JSON Format (Full data)"),
        ("0", f"{ICONS['error']} Quay lại / Back")
    ]
    
    display_menu("💾 XUẤT EMAIL / EXPORT EMAILS", options)

def display_manage_menu():
    """Display email management menu"""
    options = [
        ("1", f"{ICONS['database']} Xem Tất Cả Email / View All Emails"),
        ("2", f"{ICONS['search']} Tìm Kiếm Email / Search Emails"),
        ("3", f"{ICONS['provider']} Xem Theo Provider / View by Provider"),
        ("4", f"{ICONS['delete']} Xóa Email / Delete Email"),
        ("5", f"{ICONS['export']} Xuất Nhanh / Quick Export"),
        ("0", f"{ICONS['error']} Quay lại / Back")
    ]
    
    display_menu("⚙️ QUẢN LÝ EMAIL / MANAGE EMAILS", options)

def display_config_menu():
    """Display configuration menu"""
    options = [
        ("1", f"⚡ Luồng mặc định / Default Threads: {CONFIG['default_threads']}"),
        ("2", f"📊 Số lượng mặc định / Default Amount: {CONFIG['default_amount']}"),
        ("3", f"⏱️ Timeout: {CONFIG['timeout']}s"),
        ("4", f"🔄 Thử lại / Retry Attempts: {CONFIG['retry_attempts']}"),
        ("5", f"💾 Tự động lưu / Auto Save: {'Bật / ON' if CONFIG['auto_save'] else 'Tắt / OFF'}"),
        ("6", f"📋 Định dạng xuất / Export Format: {CONFIG['export_format'].upper()}"),
        ("0", f"{ICONS['error']} Quay lại / Back")
    ]
    
    display_menu("🔧 CẤU HÌNH HỆ THỐNG / SYSTEM CONFIGURATION", options)

# =========================================================
# MAIN MENU FUNCTIONS
# =========================================================

def create_emails_menu():
    """Quick email creation menu"""
    display_provider_menu("📧 TẠO EMAIL Nhanh / QUICK CREATE")
    api_choice = input(f"{Fore.GREEN}Chọn provider (1-10, A, 0) / Choose provider: ").strip().upper() or "1"
    
    if api_choice == '0':
        return
    
    if api_choice == 'A':
        create_from_all_providers()
        return
    
    if api_choice not in API_MAP:
        print(f"{Fore.RED}❌ Invalid provider / Nhà cung cấp không hợp lệ!")
        input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")
        return
    
    name, api_func, out_file = API_MAP[api_choice]
    
    # Get inputs
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 80}")
    print(f"{'CẤU HÌNH - CONFIGURATION'.center(80)}")
    print(f"{'=' * 80}")
    
    amount_input = input(f"{Fore.YELLOW}Số lượng / Amount (1-1000): ").strip() or str(CONFIG['default_amount'])
    try:
        amount = max(1, min(int(amount_input), 1000))
    except:
        amount = CONFIG['default_amount']
    
    threads_input = input(f"{Fore.YELLOW}Luồng / Threads (1-30): ").strip() or str(CONFIG['default_threads'])
    try:
        threads = max(1, min(int(threads_input), 30))
    except:
        threads = CONFIG['default_threads']
    
    # Create emails
    total, failed = batch_create_emails(api_choice, amount, threads)
    
    # Save to file
    if CONFIG['auto_save'] and total > 0:
        filename = EMAIL_DB.export_emails(format='txt', provider=name)
        if filename:
            print(f"{Fore.GREEN}✅ Đã lưu / Saved {total} emails to {filename}")
    
    input(f"{Fore.CYAN}\nNhấn Enter để tiếp tục... / Press Enter to continue... ")

def create_from_all_providers():
    """Create one email from each provider"""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 80}")
    print(f"{'ĐANG TẠO TỪ TẤT CẢ PROVIDERS - CREATING FROM ALL PROVIDERS'.center(80)}")
    print(f"{'=' * 80}\n")
    
    total = 0
    failed = 0
    
    for num, (name, api_func, _) in API_MAP.items():
        print(f"{Fore.CYAN}[{num}/10] {Fore.WHITE}Đang tạo từ / Creating from {name}...", end="", flush=True)
        
        try:
            result = api_func()
            if isinstance(result, dict):
                email = result['email']
                EMAIL_DB.add_email(result)
            
            print(f" {Fore.GREEN}✅ OK {email}")
            total += 1
        except Exception as e:
            print(f" {Fore.RED}❌ Lỗi / Error: {e}")
            failed += 1
    
    print(f"\n{Fore.GREEN}{Style.BRIGHT}{'=' * 80}")
    print(f"{'HOÀN THÀNH! - COMPLETED!'.center(80)}")
    print(f"{'=' * 80}")
    print(f"{Fore.CYAN}Tổng / Total: {Fore.WHITE}{total + failed}/10 | {Fore.GREEN}✅:{total} {Fore.WHITE}| {Fore.RED}❌:{failed}")
    print(f"{'=' * 80}\n")
    
    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

def create_custom_emails_menu():
    """Custom email creation menu"""
    display_provider_menu("✨ TẠO EMAIL TÙY CHỈNH / CUSTOM CREATE")
    api_choice = input(f"{Fore.GREEN}Chọn provider (1-10, 0) / Choose provider: ").strip().upper() or "1"
    
    if api_choice == '0':
        return
    
    if api_choice not in API_MAP:
        print(f"{Fore.RED}❌ Invalid choice / Lựa chọn không hợp lệ!")
        input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")
        return
    
    name, api_func, _ = API_MAP[api_choice]
    
    # Custom settings
    prefix = input(f"{Fore.YELLOW}Nhập tiền tố / Enter prefix (e.g., user123): ").strip()
    amount_input = input(f"{Fore.YELLOW}Số lượng / Amount: ").strip() or "10"
    
    try:
        amount = max(1, min(int(amount_input), 100))
    except:
        amount = 10
    
    print(f"\n{Fore.CYAN}Đang tạo / Creating {amount} emails với prefix '{prefix}'...\n")
    
    total = 0
    for i in range(amount):
        try:
            email_data = api_func()
            email = email_data['email'] if isinstance(email_data, dict) else email_data[0]
            
            EMAIL_DB.add_email(email_data)
            
            pw = email_data.get('password', '')
            pw_display = pw if pw else "NO PASSWORD / KHÔNG CẦN MK"
            print(f"{Fore.GREEN}✅ OK [{i+1}] {email_data['email']} | 🔑 {pw_display}")
            total += 1
        except Exception as e:
            print(f"{Fore.RED}❌ Lỗi / Error [{i+1}]: {e}")
    
    print(f"\n{Fore.GREEN}✅ Hoàn thành / Completed: {total}/{amount} emails\n")
    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

def manage_emails_menu():
    """Email management menu"""
    while True:
        display_manage_menu()
        choice = input(f"{Fore.GREEN}Chọn / Choose (0-5): ").strip().upper()
        
        if choice == "0":
            break
        elif choice == "1":
            view_all_emails()
        elif choice == "2":
            search_emails()
        elif choice == "3":
            view_by_provider()
        elif choice == "4":
            delete_email()
        elif choice == "5":
            export_emails_menu()

def view_all_emails():
    """View all emails in database"""
    if not EMAIL_DB.emails:
        print(f"\n{Fore.YELLOW}! Không có email trong database! / No emails in database!")
        input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")
        return
    
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 80}")
    print(f"{'TẤT CẢ EMAIL - ALL EMAILS'.center(80)}")
    print(f"{'=' * 80}")
    print(f"\n{Fore.CYAN}Tổng / Total: {Fore.WHITE}{len(EMAIL_DB.emails)} emails\n")
    
    # Display first 20 emails with easy copy format
    for i, email in enumerate(EMAIL_DB.emails[:20], 1):
        pw = email.get('password', '')
        pw_display = pw if pw else "KHÔNG CẦN MK / NO PASSWORD"
        
        print(f"  {Fore.CYAN}{i}. {Fore.WHITE}{email['email']}")
        print(f"     🔑 Password: {pw_display}")
        print(f"     🌐 Provider: {email['provider']} | 📅 Created: {email['created_at']}")
        print(f"     📋 Format copy: {email['email']}|{pw}")
        print()
    
    if len(EMAIL_DB.emails) > 20:
        print(f"  {Fore.YELLOW}... và {len(EMAIL_DB.emails) - 20} email khác / more emails\n")
    
    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

def search_emails():
    """Search emails"""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 80}")
    print(f"{'TÌM KIẾM EMAIL - SEARCH EMAILS'.center(80)}")
    print(f"{'=' * 80}")
    
    query = input(f"{Fore.YELLOW}Nhập từ khóa / Enter search query: ").strip()
    
    if not query:
        print(f"{Fore.YELLOW}! Vui lòng nhập từ khóa! / Please enter a search query!")
        input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")
        return
    
    results = EMAIL_DB.search_emails(query)
    
    if not results:
        print(f"\n{Fore.YELLOW}! Không tìm thấy kết quả! / No results found!")
    else:
        print(f"\n{Fore.GREEN}✅ Tìm thấy / Found {len(results)} kết quả / results:\n")
        for i, email in enumerate(results[:20], 1):
            pw = email.get('password', '')
            pw_display = pw if pw else "KHÔNG CẦN MK"
            print(f"  {Fore.CYAN}{i}. {Fore.WHITE}{email['email']} | 🔑 {pw_display}")
            print(f"     Provider: {email['provider']}\n")
    
    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

def view_by_provider():
    """View emails by provider"""
    display_provider_menu("🌐 CHỌN PROVIDER ĐỂ XEM / SELECT PROVIDER TO VIEW")
    provider_choice = input(f"{Fore.GREEN}Chọn / Choose (1-10, 0): ").strip().upper()
    
    if provider_choice == '0':
        return
    
    if provider_choice not in API_MAP:
        print(f"{Fore.RED}❌ Invalid choice / Lựa chọn không hợp lệ!")
        input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")
        return
    
    name, _, _ = API_MAP[provider_choice]
    emails = EMAIL_DB.get_emails_by_provider(name)
    
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 80}")
    print(f"{f'EMAIL TỪ / EMAILS FROM {name.upper()}'.center(80)}")
    print(f"{'=' * 80}")
    print(f"\n{Fore.CYAN}Tổng / Total: {Fore.WHITE}{len(emails)} emails\n")
    
    if not emails:
        print(f"{Fore.YELLOW}! Không có email từ provider này! / No emails from this provider!\n")
    else:
        for i, email in enumerate(emails, 1):
            pw = email.get('password', '')
            pw_display = pw if pw else "KHÔNG CẦN MK"
            print(f"  {Fore.CYAN}{i}. {Fore.WHITE}{email['email']} | 🔑 {pw_display}")
            print(f"     📅 Created: {email['created_at']}\n")
    
    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

def delete_email():
    """Delete email"""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 80}")
    print(f"{'XÓA EMAIL - DELETE EMAIL'.center(80)}")
    print(f"{'=' * 80}")
    
    email_to_delete = input(f"{Fore.YELLOW}Nhập email để xóa / Enter email to delete: ").strip()
    
    if not email_to_delete:
        print(f"{Fore.YELLOW}! Vui lòng nhập email! / Please enter an email!")
        input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")
        return
    
    if not is_valid_email(email_to_delete):
        print(f"{Fore.RED}❌ Định dạng email không hợp lệ! / Invalid email format!")
        input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")
        return
    
    # Confirm
    if CONFIG['confirm_deletions']:
        confirm = input(f"{Fore.YELLOW}Nhập 'YES' để xác nhận / Type 'YES' to confirm: ").strip().upper()
        if confirm != 'YES':
            print(f"{Fore.YELLOW}! Đã hủy xóa! / Deletion cancelled!")
            input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")
            return
    
    # Delete
    if EMAIL_DB.delete_email(email_to_delete):
        STATS.increment_deletions()
        print(f"{Fore.GREEN}✅ Đã xóa email thành công! / Email deleted successfully!")
    else:
        print(f"{Fore.RED}❌ Không tìm thấy email! / Email not found!")
    
    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

# =========================================================
# OTHER MENU FUNCTIONS
# =========================================================

def export_emails_menu():
    """Export emails menu"""
    display_export_menu()
    format_choice = input(f"{Fore.GREEN}Chọn định dạng / Choose format (1-3, 0): ").strip().upper()
    
    if format_choice == '0':
        return
    
    format_map = {"1": "txt", "2": "csv", "3": "json"}
    export_format = format_map.get(format_choice, "txt")
    
    # Choose provider
    display_provider_menu()
    provider_choice = input(f"{Fore.GREEN}Chọn provider / Choose provider (1-10, A, 0): ").strip().upper()
    
    if provider_choice == '0':
        return
    
    provider = None
    if provider_choice in API_MAP:
        provider = API_MAP[provider_choice][0]
    
    # Export
    try:
        filename = EMAIL_DB.export_emails(format=export_format, provider=provider)
        if filename:
            STATS.increment_exports()
            print(f"{Fore.GREEN}✅ Xuất thành công! / Exported successfully!")
            print(f"{Fore.CYAN}📁 File: {os.path.abspath(filename)}")
        else:
            print(f"{Fore.RED}❌ Xuất thất bại! / Export failed!")
    except Exception as e:
        print(f"{Fore.RED}❌ Lỗi xuất / Error exporting: {e}")
    
    input(f"{Fore.CYAN}\nNhấn Enter để tiếp tục... / Press Enter to continue... ")

def configure_system_menu():
    """System configuration menu"""
    while True:
        display_config_menu()
        choice = input(f"{Fore.GREEN}Chọn / Choose (0-6): ").strip().upper()
        
        if choice == "0":
            break
        elif choice == "1":
            value = int(input(f"{Fore.YELLOW}Luồng mới / New threads (1-30): ").strip())
            CONFIG['default_threads'] = max(1, min(value, 30))
            print(f"{Fore.GREEN}✅ Đã cập nhật! / Updated!")
        elif choice == "2":
            value = int(input(f"{Fore.YELLOW}Số lượng mới / New amount: ").strip())
            CONFIG['default_amount'] = value
            print(f"{Fore.GREEN}✅ Đã cập nhật! / Updated!")
        elif choice == "3":
            value = int(input(f"{Fore.YELLOW}Timeout mới (giây / seconds): ").strip())
            CONFIG['timeout'] = value
            print(f"{Fore.GREEN}✅ Đã cập nhật! / Updated!")
        elif choice == "4":
            value = int(input(f"{Fore.YELLOW}Số lần thử lại / Retry attempts (1-10): ").strip())
            CONFIG['retry_attempts'] = max(1, min(value, 10))
            print(f"{Fore.GREEN}✅ Đã cập nhật! / Updated!")
        elif choice == "5":
            value = input(f"{Fore.YELLOW}Tự động lưu / Auto save (Y/N): ").strip().upper()
            CONFIG['auto_save'] = value == 'Y'
            print(f"{Fore.GREEN}✅ Đã cập nhật! / Updated!")
        elif choice == "6":
            value = input(f"{Fore.YELLOW}Định dạng / Format (txt/csv/json): ").strip().lower()
            if value in ['txt', 'csv', 'json']:
                CONFIG['export_format'] = value
                print(f"{Fore.GREEN}✅ Đã cập nhật! / Updated!")
            else:
                print(f"{Fore.RED}❌ Định dạng không hợp lệ! / Invalid format!")
        
        save_config(CONFIG)
        input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

def advanced_search_menu():
    """Advanced search menu"""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 80}")
    print(f"{'TÌM KIẾM NÂNG CAO - ADVANCED SEARCH'.center(80)}")
    print(f"{'=' * 80}")
    
    query = input(f"{Fore.YELLOW}Từ khóa tìm kiếm / Search query: ").strip()
    provider = input(f"{Fore.CYAN}Provider (Enter cho tất cả / for all): ").strip()
    
    if not query:
        print(f"{Fore.YELLOW}! Vui lòng nhập từ khóa! / Please enter a search query!")
        input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")
        return
    
    results = EMAIL_DB.search_emails(query)
    
    # Apply filters
    if provider:
        results = [e for e in results if e.get('provider') == provider]
    
    if not results:
        print(f"\n{Fore.YELLOW}! Không tìm thấy kết quả! / No results found!")
    else:
        print(f"\n{Fore.GREEN}✅ Tìm thấy / Found {len(results)} kết quả / results:\n")
        for i, email in enumerate(results[:20], 1):
            pw = email.get('password', '')
            pw_display = pw if pw else "KHÔNG CẦN MK"
            print(f"  {Fore.CYAN}{i}. {Fore.WHITE}{email['email']} | 🔑 {pw_display}")
            print(f"     Provider: {email['provider']} | Created: {email['created_at']}\n")
    
    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

def backup_restore_menu():
    """Backup and restore menu"""
    options = [
        ("1", "💾 Tạo Backup / Create Backup"),
        ("2", "🔄 Phục Hồi Backup / Restore Backup"),
        ("3", "📂 Xem Backup / View Backups"),
        ("0", "❌ Quay lại / Back")
    ]
    
    display_menu("🗃️ BACKUP & PHỤC HỒI / BACKUP & RESTORE", options)
    choice = input(f"{Fore.GREEN}Chọn / Choose (0-3): ").strip().upper()
    
    if choice == "1":
        create_backup()
    elif choice == "2":
        restore_backup()
    elif choice == "3":
        view_backups()

def create_backup():
    """Create backup of database"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = f"{BACKUP_DIR}/email_database_backup_{timestamp}.json"
    
    try:
        shutil.copy(EMAIL_DB_FILE, backup_file)
        print(f"{Fore.GREEN}✅ Đã tạo backup / Backup created: {backup_file}")
    except Exception as e:
        print(f"{Fore.RED}❌ Lỗi tạo backup / Error creating backup: {e}")
    
    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

def restore_backup():
    """Restore database from backup"""
    backups = [f for f in os.listdir(BACKUP_DIR) if f.endswith('.json')]
    
    if not backups:
        print(f"{Fore.YELLOW}! Không tìm thấy backup! / No backups found!")
        input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")
        return
    
    print(f"\n{Fore.CYAN}Danh sách backup / Available backups:")
    for i, backup in enumerate(backups, 1):
        print(f"  {Fore.CYAN}{i}. {backup}")
    
    choice = input(f"\n{Fore.YELLOW}Chọn số backup / Choose backup number: ").strip()
    
    try:
        choice_num = int(choice) - 1
        if 0 <= choice_num < len(backups):
            backup_file = os.path.join(BACKUP_DIR, backups[choice_num])
            shutil.copy(backup_file, EMAIL_DB_FILE)
            EMAIL_DB.emails = EMAIL_DB.load_database()
            print(f"{Fore.GREEN}✅ Đã phục hồi từ / Restored from {backups[choice_num]}!")
        else:
            print(f"{Fore.RED}❌ Lựa chọn không hợp lệ! / Invalid choice!")
    except Exception as e:
        print(f"{Fore.RED}❌ Lỗi phục hồi / Error restoring: {e}")
    
    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

def view_backups():
    """View available backups"""
    backups = [f for f in os.listdir(BACKUP_DIR) if f.endswith('.json')]
    
    if not backups:
        print(f"\n{Fore.YELLOW}! Không tìm thấy backup! / No backups found!")
    else:
        print(f"\n{Fore.CYAN}Danh sách backup / Available backups:")
        for backup in backups:
            backup_path = os.path.join(BACKUP_DIR, backup)
            size = os.path.getsize(backup_path)
            print(f"  {Fore.CYAN}* {backup} ({size} bytes)")
    
    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

def display_about_menu():
    """Display about information"""
    about_text = f"""
{Fore.CYAN}{Style.BRIGHT}{'=' * 80}
{'GIỚI THIỆU - ABOUT REG MAIL'.center(80)}
{'=' * 80}

{Fore.CYAN}Phiên bản / Version: {Fore.WHITE}{VERSION}
{Fore.CYAN}Phát triển bởi / Developer: {Fore.WHITE}SuperNinja AI

{Fore.YELLOW}{'=' * 80}

{Fore.GREEN}Tính năng chính / Key Features:
{Fore.WHITE}  {ICONS['create']} Tạo email từ 10 nhà cung cấp khác nhau
{Fore.WHITE}  {ICONS['manage']} Quản lý email nâng cao
{Fore.WHITE}  {ICONS['stats']} Thống kê thời gian thực
{Fore.WHITE}  {ICONS['export']} Xuất nhiều định dạng (TXT, CSV, JSON)
{Fore.WHITE}  {ICONS['database']} Backup và phục hồi dữ liệu
{Fore.WHITE}  {ICONS['search']} Tìm kiếm và lọc nâng cao
{Fore.WHITE}  {ICONS['config']} Cấu hình hệ thống linh hoạt
{Fore.WHITE}  {ICONS['save']} Định dạng dễ sao chép

{Fore.YELLOW}{'=' * 80}

{Fore.GREEN}Nhà cung cấp hỗ trợ / Supported Providers:
{Fore.WHITE}  1. 📧 mail.tm - Email tạm thời có mật khẩu
{Fore.WHITE}  2. ✉️ tempmail.plus - 9 domains, KHÔNG CẦN MK
{Fore.WHITE}  3. 🌟 tempmail.lol - Nhanh, KHÔNG CẦN MK
{Fore.WHITE}  4. 📮 maildrop.cc - Đơn giản, KHÔNG CẦN MK
{Fore.WHITE}  5. ⚡ guerrillamail.com - Chuyên nghiệp, KHÔNG CẦN MK
{Fore.WHITE}  6. ⏰ 10minutemail.com - 10 phút, KHÔNG CẦN MK
{Fore.WHITE}  7. 📫 temp-mail.org - 4 domains, KHÔNG CẦN MK
{Fore.WHITE}  8. 🎯 throwaway.email - Một lần, KHÔNG CẦN MK
{Fore.WHITE}  9. 💼 mail.gw - Đầy đủ tính năng, có MK
{Fore.WHITE}  10. 🎪 emailfake.com - 4 domains, KHÔNG CẦN MK

{Fore.YELLOW}{'=' * 80}

{Fore.GREEN}Lưu ý quan trọng / Important Notes:
{Fore.WHITE}  • Email tạm thời có thể hết hạn sau một thời gian
{Fore.WHITE}  • Một số providers không cần mật khẩu (đã đánh dấu)
{Fore.WHITE}  • Sử dụng email có trách nhiệm và hợp pháp
{Fore.WHITE}  • Không dùng cho các hoạt động bất hợp pháp
{Fore.WHITE}  • Sao lưu dữ liệu thường xuyên

{Fore.CYAN}{'=' * 80}
"""
    print(about_text)
    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")

# =========================================================
# MAIN PROGRAM
# =========================================================

def main():
    """Main program loop"""
    try:
        # Display banner
        clear_screen()
        display_banner()
        
        print(f"{Fore.GREEN}✅ Chào mừng đến với REG MAIL - Hệ thống quản lý email chuyên nghiệp!")
        print(f"{Fore.CYAN}✅ Welcome to REG MAIL - Professional Email Management System!")
        
        # Quick stats
        if CONFIG['show_statistics']:
            print(f"\n{Fore.CYAN}Thống kê nhanh / Quick Stats:")
            print(f"  {ICONS['database']} Tổng Email / Total: {Fore.WHITE}{len(EMAIL_DB.emails)}")
            print(f"  {ICONS['stats']} Tỷ lệ thành công / Success Rate: {Fore.WHITE}{STATS.get_success_rate():.1f}%")
        
        # Main loop
        while True:
            try:
                display_main_menu()
                choice = input(f"{Fore.GREEN}Chọn / Choose (0-9): ").strip().upper()
                
                if choice == "0":
                    # Exit
                    clear_screen()
                    print(f"\n{Fore.GREEN}{Style.BRIGHT}{'=' * 80}")
                    print(f"{'CẢM ƠN ĐÃ SỬ DỤNG REG MAIL! - THANK YOU FOR USING REG MAIL!'.center(80)}")
                    print(f"{'=' * 80}")
                    print(f"{Fore.CYAN}Phiên bản / Version {VERSION}")
                    print(f"{Fore.WHITE}Tạm biệt! / Goodbye!")
                    print(f"{'=' * 80}\n")
                    break
                
                elif choice == "1":
                    create_emails_menu()
                elif choice == "2":
                    create_custom_emails_menu()
                elif choice == "3":
                    manage_emails_menu()
                elif choice == "4":
                    export_emails_menu()
                elif choice == "5":
                    STATS.display_stats()
                    input(f"{Fore.CYAN}Nhấn Enter để tiếp tục... / Press Enter to continue... ")
                elif choice == "6":
                    configure_system_menu()
                elif choice == "7":
                    advanced_search_menu()
                elif choice == "8":
                    backup_restore_menu()
                elif choice == "9":
                    display_about_menu()
                else:
                    print(f"{Fore.RED}❌ Lựa chọn không hợp lệ! / Invalid choice!")
                    time.sleep(1)
                    continue
            
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}! Đã hủy thao tác! / Operation cancelled!")
                time.sleep(1)
                continue
            except Exception as e:
                print(f"{Fore.RED}❌ Lỗi / Error: {e}")
                time.sleep(2)
                continue
    
    except Exception as e:
        print(f"{Fore.RED}❌ Lỗi nghiêm trọng / Fatal error: {e}")
        sys.exit(1)


# =========================================================
# SECURITY LOCK - KENYUKO
# =========================================================
def kenyuko_security_lock():
    clear_screen()
    print("=" * 28)
    print("\n           Kenyuko\n")
    print("=" * 28)
    password = input("Vui lòng nhập mật khẩu: ")
    if password != "kenyuko":
        print("Sai mật khẩu!")
        sys.exit(0)


if __name__ == "__main__":
    kenyuko_security_lock()
    main()
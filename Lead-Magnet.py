import re
import sys
import time
import os
import requests
from bs4 import BeautifulSoup
from googlesearch import search
from colorama import Fore, Style, init
from playwright.sync_api import sync_playwright

# ---------------------------------------------------------
# Tool Name: Lead-Magnet v8.0 (THE MASTERPIECE) 👑
# Author: Cyber Man
# Features: Dual Engine (Requests + Playwright) | Auto Google Search
# ---------------------------------------------------------

init(autoreset=True)

def banner():
    print(Fore.MAGENTA + Style.BRIGHT + r"""
    _______________________________________________________________
    |                                                               |
    |   LEAD-MAGNET v8.0 (THE MASTERPIECE) 👑                       |
    |   [Engine 1] Fast Requests   ->   [Engine 2] Deep Browser     |
    |_______________________________________________________________|
    """ + Style.RESET_ALL)

# --- [Universal Extraction Logic] ---
def extract_from_text(text):
    found_emails = set()
    found_phones = set()

    # 1. صيد الإيميلات
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    found_emails.update(re.findall(email_pattern, text))

    # 2. صيد التليفونات (النمط المرن)
    phone_pattern = r'[\+\(]?[0-9][0-9 .\-\(\)]{8,}[0-9]'
    raw_matches = re.findall(phone_pattern, text)
    
    for match in raw_matches:
        # تنظيف عشان نتأكد إنه مش تاريخ أو رقم عشوائي
        clean_digits = re.sub(r'[^0-9]', '', match)
        if 7 <= len(clean_digits) <= 15:
            found_phones.add(match.strip())

    return found_emails, found_phones

# --- [Engine 1: The Fast Scout (Requests)] ---
def scan_with_requests(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        response = requests.get(url, headers=headers, timeout=15)
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        text_emails, text_phones = extract_from_text(soup.get_text())
        
        link_emails = set()
        for a in soup.find_all('a', href=True):
            if 'mailto:' in a['href']:
                clean = a['href'].replace('mailto:', '').split('?')[0]
                link_emails.add(clean)
        
        final_emails = text_emails.union(link_emails)
        return final_emails, text_phones, soup

    except Exception as e:
        return set(), set(), None

# --- [The Master Engine Controller] ---
def scan_site(url, browser=None):
    print(Fore.CYAN + f"\n[*] Targeting: {url}")
    print(Fore.YELLOW + "    [1] Trying Engine 1 (Fast Requests)...")
    
    # المحاولة الأولى: Requests
    emails, phones, soup = scan_with_requests(url)
    
    if emails or phones:
        print(Fore.GREEN + f"    [+] Engine 1 Success!")
    else:
        # لو فشل، شغل المحرك التقيل
        print(Fore.RED + "    [!] Engine 1 failed/blocked. Switching to Engine 2 (Playwright)...")
        if browser:
            try:
                page = browser.new_page()
                page.goto(url, timeout=60000)
                content = page.content()
                soup = BeautifulSoup(content, 'html.parser')
                emails, phones = extract_from_text(soup.get_text())
                page.close()
            except: pass

    # البحث العنكبوتي (Spider) لو لسه مفيش داتا
    if not emails and not phones and soup:
        print(Fore.YELLOW + "    [🕷️] Hunting internal links...")
        keywords = ["contact", "about", "team", "staff", "connect", "اتصل"]
        target_links = set()
        for a in soup.find_all('a', href=True):
            href = a['href']
            if href.startswith('/'): href = url.rstrip('/') + href
            if any(k in href.lower() for k in keywords) and "http" in href:
                target_links.add(href)
        
        for link in list(target_links)[:2]:
            print(Fore.BLUE + f"        -> Crawling: {link}")
            e_sub, p_sub, _ = scan_with_requests(link)
            emails.update(e_sub)
            phones.update(p_sub)

    # عرض وحفظ النتائج
    if emails:
        print(Fore.GREEN + f"    [📧] Emails: {len(emails)}")
        for m in emails: print(f"      - {m}")
    else: print(Fore.YELLOW + "    [!] No Emails.")

    if phones:
        print(Fore.GREEN + f"    [📞] Phones: {len(phones)}")
        for n in phones: print(f"      - {n}")
    else: print(Fore.YELLOW + "    [!] No Phones.")
    
    save_results(url, emails, phones)

def save_results(url, emails, phones):
    filename = "masterpiece_loot.txt"
    full_path = os.path.abspath(filename)
    if not emails and not phones: return

    try:
        with open(full_path, "a", encoding="utf-8") as f:
            f.write(f"\n--- Target: {url} ---\n")
            for e in emails: f.write(f"Email: {e}\n")
            for p in phones: f.write(f"Phone: {p}\n")
        print(Fore.WHITE + f"\n[✓] Data SAVED to: {Fore.MAGENTA}{full_path}")
    except: pass

def start_engine():
    banner()
    print("1. Single Target")
    print("2. Bulk Scan")
    print("3. Google Hunter")
    choice = input("\n[?] Enter Mode: ")
    
    # تجهيز المتصفح احتياطي
    p = sync_playwright().start()
    browser = p.chromium.launch(headless=True)

    if choice == "1":
        url = input("URL: ")
        if not url.startswith("http"): url = "https://" + url
        scan_site(url, browser)
    elif choice == "2":
        path = input("File name: ")
        if os.path.exists(path):
            with open(path) as f:
                for line in f: 
                    if line.strip(): scan_site(line.strip(), browser)
    elif choice == "3":
        q = input("Query: ")
        # هنا بنستخدم مكتبة جوجل الأوتوماتيك
        try:
            for url in search(q, num_results=5):
                 scan_site(url, browser)
        except Exception as e:
            print(Fore.RED + f"[!] Google Error: {e}")

    browser.close()
    p.stop()
    print(Fore.GREEN + "\n[✓] Done.")

if __name__ == "__main__":
    start_engine()
#!/usr/bin/env python3
\"\"\"Termux OSINT Toolkit - 25-feature menu (single-file)
Lightweight skeleton for Termux. Many features are placeholders and print
instructions for further integration (APIs, scraping, etc.).
Use responsibly and legally.

Usage:
  python3 termux_osint_tool.py          # interactive menu
  python3 termux_osint_tool.py <cmd> ...# run specific command non-interactively

Commands (examples):
  whois <domain>
  dns <domain>
  subdomains <domain>
  robots <domain>
  ssl <domain>
  headers <url>
  geoip <ip>
  asn <ip_or_domain>
  revdns <ip>
  mx <domain>
  breach <email>
  usersearch <username>
  dork <query>
  wayback <url>
  screenshot <url>
  exif <image_path>
  pdfmeta <pdf_path>
  stripexif <in> <out>
  links <url>
  cipher <domain>
  snippet <url>
  phone <number>
  paste <query>
  export <json_path>

Note: Install required packages on Termux as needed, e.g.:
  pkg install python git
  pip install requests dnspython Pillow PyPDF2 phonenumbers
\"\"\"

import sys
import os
import subprocess
import json
from datetime import datetime

try:
    import requests
except Exception:
    requests = None

# Simple utilities
def check_requests():
    if requests is None:
        print(\"[!] Missing 'requests' package. Install with: pip install requests\")
        sys.exit(1)

def run_cmd(cmd):
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, text=True)
        print(out)
    except FileNotFoundError:
        print(f\"[!] Command not found: {cmd[0]}\")
    except subprocess.CalledProcessError as e:
        print(e.output or f\"[!] Command failed: {e}\")

# -- Feature implementations (lightweight / placeholders) --

def f_whois(domain):
    print(f\"WHOIS lookup for {domain}\") 
    run_cmd([\"whois\", domain])

def f_dns(domain):
    print(f\"DNS records for {domain}\") 
    try:
        import dns.resolver
    except Exception:
        print(\"[!] Install dnspython: pip install dnspython\"); return
    types = [\"A\",\"AAAA\",\"MX\",\"NS\",\"TXT\",\"CNAME\",\"SOA\"]
    for t in types:
        try:
            ans = dns.resolver.resolve(domain, t, lifetime=5)
            print(t+\":\", \",[\".join(str(x).strip() for x in ans)])
        except Exception:
            pass

def f_subdomains(domain):
    check_requests()
    print(f\"Passive subdomains via crt.sh for {domain}\") 
    url = f\"https://crt.sh/?q=%25.{domain}&output=json\"
    try:
        r = requests.get(url, headers={\"User-Agent\":\"Termux-OSINT-Tool/1.0\"}, timeout=10)
        j = r.json()
        subs = set()
        for e in j:
            nv = e.get('name_value','')
            for s in nv.split('\\n'):
                if s.endswith(domain):
                    subs.add(s.strip())
        for s in sorted(subs):
            print(s)
    except Exception as e:
        print(\"[!] crt.sh lookup failed:\", e)

def f_robots(domain):
    check_requests()
    if not domain.startswith('http'):
        domain = 'https://' + domain
    try:
        r = requests.get(domain + '/robots.txt', timeout=8)
        print(f\"Status {r.status_code}\\n{r.text[:2000]}\") 
    except Exception as e:
        print(\"[!] robots fetch failed:\", e)

def f_ssl(domain):
    import ssl, socket
    try:
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(), server_hostname=domain) as s:
            s.settimeout(5)
            s.connect((domain, 443))
            cert = s.getpeercert()
            print(json.dumps(cert, indent=2))
    except Exception as e:
        print(\"[!] SSL lookup failed:\", e)

def f_headers(url):
    check_requests()
    if not url.startswith('http'):
        url = 'http://' + url
    try:
        r = requests.get(url, timeout=8)
        print('Status:', r.status_code)
        for k,v in r.headers.items():
            print(f\"{k}: {v}\")
    except Exception as e:
        print('[!] HTTP error:', e)

def f_geoip(ip):
    check_requests()
    try:
        r = requests.get(f\"https://ipinfo.io/{ip}/json\", timeout=8)
        print(json.dumps(r.json(), indent=2))
    except Exception as e:
        print('[!] GeoIP error:', e)

def f_asn(x):
    check_requests()
    try:
        r = requests.get(f\"https://ipinfo.io/{x}/json\", timeout=8)
        j = r.json()
        print(j.get('org'))
    except Exception as e:
        print('[!] ASN error:', e)

def f_revdns(ip):
    import socket
    try:
        name = socket.gethostbyaddr(ip)[0]
        print(name)
    except Exception as e:
        print('[!] Reverse DNS error:', e)

def f_mx(domain):
    try:
        import dns.resolver
    except Exception:
        print(\"[!] Install dnspython\"); return
    try:
        ans = dns.resolver.resolve(domain, 'MX')
        for r in ans:
            print(str(r.exchange).rstrip('.'))
    except Exception as e:
        print('[!] MX lookup failed:', e)

def f_breach(email):
    check_requests()
    print('[i] HIBP check - configure an API key for reliable results')
    try:
        r = requests.get(f\"https://haveibeenpwned.com/api/v3/breachedaccount/{email}\", headers={\"User-Agent\":\"Termux-OSINT-Tool/1.0\"}, timeout=10)
        if r.status_code == 200:
            print(json.dumps(r.json(), indent=2))
        elif r.status_code == 404:
            print('No breaches found')
        else:
            print('Status:', r.status_code)
    except Exception as e:
        print('[!] HIBP request failed:', e)

COMMON_SITES = [
    \"github.com/{u}\", \"twitter.com/{u}\", \"instagram.com/{u}\", \"facebook.com/{u}\",
    \"linkedin.com/in/{u}\", \"pastebin.com/u/{u}\", \"reddit.com/user/{u}\"
]

def f_usersearch(u):
    check_requests()
    found = []
    for p in COMMON_SITES:
        url = 'https://' + p.format(u=u)
        try:
            r = requests.head(url, allow_redirects=True, timeout=6)
            if r.status_code in (200,301,302):
                print('Found:', url, 'status', r.status_code)
                found.append(url)
        except Exception:
            pass
    if not found:
        print('No public profiles found on common sites.')

def f_dork(q):
    print('Google dork suggestions:')
    templates = ['site:{} {}','site:{} intitle:\"index of\" {}','site:{} inurl:admin {}','site:{} filetype:pdf {}']
    for t in templates:
        print(t.format('example.com', q))

def f_wayback(url):
    check_requests()
    try:
        r = requests.get(f\"http://web.archive.org/cdx/search/cdx?url={url}&output=json&limit=10\", timeout=8)
        print(json.dumps(r.json(), indent=2)[:4000])
    except Exception as e:
        print('[!] Wayback error:', e)

def f_screenshot(url):
    print('[i] Screenshot feature is a placeholder. Integrate a screenshot API or headless browser.')

def f_exif(path):
    try:
        from PIL import Image, ExifTags
    except Exception:
        print('[!] Install pillow: pip install Pillow'); return
    try:
        img = Image.open(path)
        info = img._getexif() or {}
        out = {}
        for k,v in info.items():
            out[ExifTags.TAGS.get(k, k)] = v
        print(json.dumps(out, indent=2))
    except Exception as e:
        print('[!] EXIF error:', e)

def f_pdfmeta(path):
    try:
        import PyPDF2
    except Exception:
        print('[!] Install PyPDF2'); return
    try:
        with open(path,'rb') as f:
            r = PyPDF2.PdfReader(f)
            print(json.dumps(r.metadata, indent=2, default=str))
    except Exception as e:
        print('[!] PDF meta error:', e)

def f_stripexif(inp, outp):
    try:
        from PIL import Image
    except Exception:
        print('[!] Install Pillow'); return
    try:
        img = Image.open(inp)
        data = list(img.getdata())
        clean = Image.new(img.mode, img.size)
        clean.putdata(data)
        clean.save(outp)
        print('Saved stripped image to', outp)
    except Exception as e:
        print('[!] Strip EXIF error:', e)

def f_links(url):
    check_requests()
    try:
        r = requests.get(url, timeout=8)
        from html.parser import HTMLParser
        class LP(HTMLParser):
            def __init__(self):
                super().__init__(); self.links = []
            def handle_starttag(self, tag, attrs):
                if tag == 'a':
                    href = dict(attrs).get('href'); 
                    if href: self.links.append(href)
        p = LP(); p.feed(r.text)
        print('Found', len(p.links), 'links')
        for l in p.links[:200]: print(l)
    except Exception as e:
        print('[!] Link extraction failed:', e)

def f_cipher(domain):
    print('[i] Cipher scan uses openssl s_client - ensure openssl is installed')
    run_cmd(['openssl','s_client','-connect', f\"{domain}:443\", '-servername', domain])

def f_snippet(url):
    check_requests()
    try:
        r = requests.get(url, timeout=8)
        import re
        m = re.search(r'<title>(.*?)</title>', r.text, re.I|re.S)
        title = m.group(1).strip() if m else 'N/A'
        print('Title:', title); print('---'); print(r.text[:1000])
    except Exception as e:
        print('[!] Snippet error:', e)

def f_phone(num):
    try:
        import phonenumbers
    except Exception:
        print('[!] Install phonenumbers'); print('Raw input:', num); return
    try:
        p = phonenumbers.parse(num, None)
        from phonenumbers import PhoneNumberFormat
        print('Valid:', phonenumbers.is_valid_number(p))
        print('International:', phonenumbers.format_number(p, PhoneNumberFormat.INTERNATIONAL))
    except Exception as e:
        print('[!] Phone parse error:', e)

def f_paste(q):
    print('[i] Paste search placeholder. Use site:pastebin.com \"query\" in a search engine.')

SESSION = {'created': str(datetime.utcnow()), 'results': []}
def f_export(path):
    with open(path, 'w') as f:
        json.dump(SESSION, f, indent=2)
    print('Exported session to', path)

# -- Menu and CLI --
CMDS = {
    'whois': (f_whois, 1),
    'dns': (f_dns, 1),
    'subdomains': (f_subdomains, 1),
    'robots': (f_robots, 1),
    'ssl': (f_ssl, 1),
    'headers': (f_headers, 1),
    'geoip': (f_geoip, 1),
    'asn': (f_asn, 1),
    'revdns': (f_revdns, 1),
    'mx': (f_mx, 1),
    'breach': (f_breach, 1),
    'usersearch': (f_usersearch, 1),
    'dork': (f_dork, 1),
    'wayback': (f_wayback, 1),
    'screenshot': (f_screenshot, 1),
    'exif': (f_exif, 1),
    'pdfmeta': (f_pdfmeta, 1),
    'stripexif': (f_stripexif, 2),
    'links': (f_links, 1),
    'cipher': (f_cipher, 1),
    'snippet': (f_snippet, 1),
    'phone': (f_phone, 1),
    'paste': (f_paste, 1),
    'export': (f_export, 1),
}

def print_menu():
    print('\\nTermux OSINT Toolkit - Menu (25 features)')
    for i,(k) in enumerate(CMDS.keys(), start=1):
        print(f\"{i}. {k}\")
    print(\"0. exit\\n\")

def interactive():
    while True:
        print_menu()
        c = input('Pilih fitur (nama/nomor): ').strip()
        if not c: continue
        if c == '0' or c.lower() in ('exit','quit'): break
        # allow number or name
        if c.isdigit():
            idx = int(c)
            if idx == 0: break
            if 1 <= idx <= len(CMDS):
                name = list(CMDS.keys())[idx-1]
            else:
                print('Pilihan tidak valid'); continue
        else:
            name = c
        if name not in CMDS:
            print('Perintah tidak dikenali'); continue
        func, need = CMDS[name]
        args = []
        if need == 1:
            a = input('Arg: ').strip(); args = [a]
        elif need == 2:
            a = input('Arg1: ').strip(); b = input('Arg2: ').strip(); args = [a,b]
        try:
            res = func(*args)
            SESSION['results'].append({'cmd': name, 'args': args, 'time': str(datetime.utcnow())})
        except Exception as e:
            print('[!] Error saat menjalankan fitur:', e)

def main():
    if len(sys.argv) == 1:
        interactive()
        return
    cmd = sys.argv[1]
    if cmd not in CMDS:
        print('Unknown command. Run without args to use the interactive menu.'); sys.exit(1)
    func, need = CMDS[cmd]
    params = sys.argv[2:2+need]
    if len(params) < need:
        print('Not enough parameters for', cmd); sys.exit(1)
    func(*params)

if __name__ == '__main__':
    main()

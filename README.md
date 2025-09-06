# Termux OSINT Toolkit (25 features)

This repository contains a lightweight Termux-friendly OSINT toolkit skeleton
implemented as a single Python file. It provides 25 menu-driven utilities (many
are placeholders or light implementations) to quickly perform common OSINT
checks in a Termux environment.

## Disclaimer / Legal
Use this toolkit **only** for legal, ethical OSINT. Do not use it to stalk,
doxx, harass, or gain unauthorized access to systems or data. Always obtain
permission before investigating private systems or personal data.

## Files
- `termux_osint_tool.py` - main script (single-file toolkit)

## How to use in Termux
1. Install Termux packages and Python (example):

```bash
pkg update && pkg upgrade -y
pkg install python git -y
pip install requests dnspython Pillow PyPDF2 phonenumbers
```

2. Make script executable and run:

```bash
chmod +x termux_osint_tool.py
python3 termux_osint_tool.py
# or run commands directly:
python3 termux_osint_tool.py whois example.com
```

## Features (25)
1. whois
2. dns
3. subdomains (passive via crt.sh)
4. robots
5. ssl
6. headers
7. geoip
8. asn
9. revdns
10. mx
11. breach (HaveIBeenPwned placeholder)
12. usersearch (common sites)
13. dork
14. wayback
15. screenshot (placeholder)
16. exif
17. pdfmeta
18. stripexif
19. links (link extraction)
20. cipher (openssl s_client)
21. snippet (page title/snippet)
22. phone (phonenumbers)
23. paste (placeholder)
24. export (session JSON)
25. (menu lists 25 items total)

## Customization
- Add API keys and integrations for HIBP, Shodan, Hunter, etc.
- Add advanced scraping, Tor integration, or headless browser screenshots.

## Contributing
Feel free to fork and add improvements. When uploading to GitHub, include a
`.gitignore` and consider splitting this monolith into modular files.

## License
MIT

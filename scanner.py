import os
import re
import sys
import argparse
import json
from datetime import datetime
from pathlib import Path

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    class Fore:
        RED = GREEN = YELLOW = CYAN = ""
    class Style:
        RESET_ALL = BRIGHT = ""

class VulnerabilityScanner:
    def __init__(self):
        self.findings = []
        
        self.patterns = {
            "Hardcoded API Key": [
                (r'api[_-]?key["\s:=]+["\']?([a-zA-Z0-9]{20,})', "API Key found"),
                (r'secret[_-]?key["\s:=]+["\']?([a-zA-Z0-9]{20,})', "Secret Key found"),
                (r'password["\s:=]+["\']?([^"\'\s]{8,})', "Password found"),
            ],
            "SQL Injection": [
                (r'(SELECT|INSERT|UPDATE|DELETE|DROP).*\+.*\+', "SQL Injection risk"),
                (r'execute\s*\(\s*["\'].*%s', "SQL injection possible"),
                (r'"\s*\+\s*request\.', "SQL injection possible"),
            ],
            "XSS Vulnerability": [
                (r'innerHTML\s*=\s*', "XSS: innerHTML usage"),
                (r'document\.write\s*\(', "XSS: document.write usage"),
                (r'<script>', "XSS: script tag detected"),
            ],
            "Insecure Deserialization": [
                (r'pickle\.loads?', "Insecure: pickle deserialization"),
                (r'yaml\.load\s*\(', "Insecure: yaml.load (use safe_load)"),
                (r'marshal\.loads?', "Insecure: marshal deserialization"),
            ],
            "Hardcoded IP": [
                (r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b', "Hardcoded IP address"),
            ],
            "Weak Crypto": [
                (r'md5\s*\(', "Weak: MD5 hashing"),
                (r'sha1\s*\(', "Weak: SHA1 hashing"),
                (r'DES\.new\(', "Weak: DES encryption"),
            ],
            "Sensitive Data Exposure": [
                (r'Authorization:\s*Bearer', "Bearer token exposure"),
                (r'aws[_-]?access', "AWS credentials"),
                (r'private[_-]?key', "Private key exposure"),
            ]
        }
        
        self.ignore_extensions = {'.pyc', '.pyo', '.pyd', '.so', '.exe', '.dll', '.zip', '.tar', '.gz'}
        self.ignore_dirs = {'__pycache__', '.git', '.venv', 'node_modules', 'venv', 'env'}

    def should_scan(self, file_path):
        ext = Path(file_path).suffix.lower()
        return ext not in self.ignore_extensions

    def scan_file(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        except:
            return

        for category, patterns in self.patterns.items():
            for pattern, description in patterns:
                for line_num, line in enumerate(lines, 1):
                    if re.search(pattern, line, re.IGNORECASE):
                        self.findings.append({
                            "file": file_path,
                            "line": line_num,
                            "category": category,
                            "description": description,
                            "code": line.strip()[:80]
                        })

    def scan_directory(self, directory):
        print(f"{Fore.CYAN}🔍 Scanning: {directory}{Style.RESET_ALL}")
        
        for root, dirs, files in os.walk(directory):
            dirs[:] = [d for d in dirs if d not in self.ignore_dirs]
            
            for file in files:
                file_path = os.path.join(root, file)
                if self.should_scan(file_path):
                    self.scan_file(file_path)
        
        print(f"{Fore.GREEN}✅ Scan complete!{Style.RESET_ALL}")

    def print_report(self):
        if not self.findings:
            print(f"\n{Fore.GREEN}✓ No vulnerabilities found!{Style.RESET_ALL}")
            return

        print(f"\n{Fore.RED}⚠️  Found {len(self.findings)} potential vulnerabilities:{Style.RESET_ALL}\n")
        
        for f in self.findings:
            print(f"{Fore.YELLOW}[{f['category']}]{Style.RESET_ALL} {f['file']}:{f['line']}")
            print(f"  {Fore.CYAN}→{Style.RESET_ALL} {f['description']}")
            print(f"  {Fore.RED}code:{Style.RESET_ALL} {f['code']}\n")

    def save_json(self, output_file):
        report = {
            "scan_date": datetime.now().isoformat(),
            "total_findings": len(self.findings),
            "findings": self.findings
        }
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        print(f"{Fore.GREEN}✓ JSON report saved: {output_file}{Style.RESET_ALL}")

    def save_html(self, output_file):
        html = f"""<!DOCTYPE html>
<html><head><title>Vulnerability Scan Report</title>
<style>
body {{ font-family: Arial; padding: 20px; background: #1a1a2e; color: #eee; }}
.card {{ background: #16213e; padding: 15px; margin: 10px 0; border-radius: 8px; border-left: 4px solid #e94560; }}
.file {{ color: #4cc9f0; font-weight: bold; }}
.category {{ background: #e94560; padding: 2px 8px; border-radius: 4px; font-size: 12px; }}
code {{ background: #0f3460; padding: 2px 6px; border-radius: 4px; }}
</style></head>
<body><h1>🔍 Vulnerability Scan Report</h1>
<p>Scan Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
<p>Total Findings: {len(self.findings)}</p>"""
        
        for f in self.findings:
            html += f"""<div class="card">
<div class="category">{f['category']}</div>
<div class="file">{f['file']}:{f['line']}</div>
<div>→ {f['description']}</div>
<code>{f['code']}</code></div>"""
        
        html += "</body></html>"
        
        with open(output_file, 'w') as f:
            f.write(html)
        print(f"{Fore.GREEN}✓ HTML report saved: {output_file}{Style.RESET_ALL}")

def main():
    parser = argparse.ArgumentParser(description="Vulnerability Scanner")
    parser.add_argument("directory", help="Directory to scan")
    parser.add_argument("-o", "--output", help="Output file (json/html)")
    args = parser.parse_args()

    scanner = VulnerabilityScanner()
    scanner.scan_directory(args.directory)
    scanner.print_report()

    if args.output:
        if args.output.endswith('.html'):
            scanner.save_html(args.output)
        else:
            scanner.save_json(args.output)

if __name__ == "__main__":
    main()
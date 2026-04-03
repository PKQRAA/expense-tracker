# Vulnerability Scanner 🔍

A Python tool to scan files and directories for common security vulnerabilities.

## Features
- Detect hardcoded secrets (API keys, passwords, tokens)
- Find SQL injection vulnerabilities
- Detect XSS vulnerabilities in HTML/JS files
- Scan for insecure file permissions
- Check for deprecated crypto functions
- Generate detailed HTML report

## Installation
```bash
pip install colorama
```

## Usage
```bash
python scanner.py /path/to/scan
python scanner.py /path/to/scan -o report.html
```

## Supported Checks
- Hardcoded credentials detection
- SQL injection patterns
- XSS vulnerability patterns
- Insecure deserialization
- Hardcoded IP addresses
- Weak cryptographic algorithms
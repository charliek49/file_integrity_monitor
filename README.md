# File Integrity Monitor

This intermediate cybersecurity project creates a file hash baseline for a directory and later compares the current state against that baseline to detect added, changed, or deleted files.

## Why this is a cybersecurity project

File integrity monitoring is a standard defensive control. It helps detect tampering, malware persistence, unauthorized changes, and accidental modifications on sensitive systems.

## Project Structure

```text
cybersec/
└── mid/
    └── file_integrity_monitor/
        ├── file_integrity_monitor.py
        └── README.md
```

## How to run

Create a baseline:

```bash
cd /home/whitedevil/cybersec/mid/file_integrity_monitor
python3 file_integrity_monitor.py baseline /path/to/monitor --output baseline.json
```

Verify the same directory later:

```bash
python3 file_integrity_monitor.py verify /path/to/monitor --baseline baseline.json
```

## What it detects

- new files
- deleted files
- modified files based on SHA-256 hashes

## Skill level

Mid level

"""Shortcut for: python tools/build_report.py --template 1 [--html-only] [--browser-channel chrome]"""
from build_report import main

if __name__ == '__main__':
    main(default_template=1)

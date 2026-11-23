"""Shortcut for: python tools/render_report.py --template 1 [--logo path/to/logo.png] [--browser-channel chrome]"""
from render_report import main

if __name__ == '__main__':
    main(default_template=1)

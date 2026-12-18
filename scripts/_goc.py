"""Cho phép chạy các script trong scripts/ từ thư mục gốc dự án: python scripts/<ten>.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
for _s in (sys.stdout, sys.stderr):          # in tiếng Việt được cả trên console Windows (cp1252)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8")

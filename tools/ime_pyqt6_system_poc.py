#!/usr/bin/env python3
"""
System PyQt6/QtWebEngine IME proof of concept.

This script is intended to be run with the distro Python, not uv's PyQt5 wheel:
  /usr/bin/python tools/ime_pyqt6_system_poc.py
"""

import os
import sys


def append_env_flags(name, *flags):
    current_flags = os.environ.get(name, "").split()
    for flag in flags:
        if flag not in current_flags:
            current_flags.append(flag)
    os.environ[name] = " ".join(current_flags)


def log(message=""):
    print(message, flush=True)


HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    body { font-family: system-ui, sans-serif; margin: 18px; background: #fafafa; }
    label { display: block; font-weight: 600; margin: 14px 0 6px; }
    input, textarea, [contenteditable] {
      box-sizing: border-box;
      width: 100%;
      font: 16px system-ui, sans-serif;
      padding: 8px;
      border: 1px solid #aaa;
      border-radius: 4px;
      background: white;
    }
    textarea { min-height: 80px; }
    [contenteditable] { min-height: 42px; }
  </style>
</head>
<body>
  <h2>System PyQt6 QtWebEngine HTML inputs</h2>
  <label>HTML input</label>
  <input autofocus placeholder="Try Chinese IME here">
  <label>HTML textarea</label>
  <textarea placeholder="Try Chinese IME here"></textarea>
  <label>contenteditable</label>
  <div contenteditable="true">Try Chinese IME here</div>
</body>
</html>
"""


def main():
    append_env_flags("QTWEBENGINE_CHROMIUM_FLAGS", "--no-sandbox")

    from PyQt6 import QtCore
    from PyQt6.QtCore import Qt
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    from PyQt6.QtWidgets import (
        QApplication,
        QLabel,
        QLineEdit,
        QMainWindow,
        QSplitter,
        QTextEdit,
        QVBoxLayout,
        QWidget,
    )

    log("=== Environment ===")
    for name in (
        "XDG_SESSION_TYPE",
        "WAYLAND_DISPLAY",
        "DISPLAY",
        "QT_QPA_PLATFORM",
        "QT_IM_MODULE",
        "XMODIFIERS",
        "QTWEBENGINE_CHROMIUM_FLAGS",
    ):
        log(f"{name}={os.environ.get(name)}")

    log("\n=== Qt ===")
    log(f"Python: {sys.executable}")
    log(f"Qt version: {QtCore.QT_VERSION_STR}")
    log(f"PyQt version: {QtCore.PYQT_VERSION_STR}")
    log(f"Qt plugin path: {QtCore.QLibraryInfo.path(QtCore.QLibraryInfo.LibraryPath.PluginsPath)}")

    app = QApplication(sys.argv)
    log("\n=== Runtime ===")
    log(f"Qt platform: {app.platformName()}")
    log(f"QInputMethod object: {app.inputMethod()!r}")

    native = QWidget()
    native_layout = QVBoxLayout(native)
    native_layout.addWidget(QLabel("Native Qt QLineEdit"))
    native_layout.addWidget(QLineEdit(placeholderText="Try Chinese IME here"))
    native_layout.addWidget(QLabel("Native Qt QTextEdit"))
    native_layout.addWidget(QTextEdit(placeholderText="Try Chinese IME here"))

    web = QWebEngineView()
    web.setAttribute(Qt.WidgetAttribute.WA_InputMethodEnabled, True)
    web.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    web.setHtml(HTML)

    splitter = QSplitter()
    splitter.addWidget(native)
    splitter.addWidget(web)
    splitter.setSizes([360, 640])

    window = QMainWindow()
    window.setWindowTitle("System PyQt6 QtWebEngine IME POC")
    window.resize(1000, 650)
    window.setCentralWidget(splitter)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

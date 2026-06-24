#!/usr/bin/env python3
"""
Minimal PyQt5/QtWebEngine IME proof of concept.

Run examples:
  uv run python tools/ime_qt5_poc.py
  QT_QPA_PLATFORM=wayland QT_IM_MODULE=fcitx uv run python tools/ime_qt5_poc.py
  QT_QPA_PLATFORM=wayland QT_IM_MODULE=ibus uv run python tools/ime_qt5_poc.py
  QT_QPA_PLATFORM=xcb QT_IM_MODULE=xim XMODIFIERS=@im=fcitx uv run python tools/ime_qt5_poc.py

Expected interpretation:
  - If Qt native inputs work but the HTML inputs do not, the failure is in
    QtWebEngine/Chromium integration rather than this app's frontend.
  - If neither native nor HTML inputs work, the Qt input context is not working.
"""

import os
import sys
from pathlib import Path


def log(message=""):
    print(message, flush=True)


def append_env_flags(name, *flags):
    current_flags = os.environ.get(name, "").split()
    for flag in flags:
        if flag not in current_flags:
            current_flags.append(flag)
    os.environ[name] = " ".join(current_flags)


def print_environment():
    log("=== Environment ===")
    for name in (
        "XDG_SESSION_TYPE",
        "WAYLAND_DISPLAY",
        "DISPLAY",
        "QT_QPA_PLATFORM",
        "QT_IM_MODULE",
        "XMODIFIERS",
        "GTK_IM_MODULE",
        "QTWEBENGINE_CHROMIUM_FLAGS",
        "QT_DEBUG_PLUGINS",
    ):
        log(f"{name}={os.environ.get(name)}")


def print_qt_info():
    from PyQt5 import QtCore
    import PyQt5

    plugin_root = Path(PyQt5.__file__).resolve().parent / "Qt5" / "plugins"
    input_contexts = plugin_root / "platforminputcontexts"

    log("\n=== Qt ===")
    log(f"Python: {sys.executable}")
    log(f"Qt version: {QtCore.QT_VERSION_STR}")
    log(f"PyQt version: {QtCore.PYQT_VERSION_STR}")
    log(f"Qt plugin path: {QtCore.QLibraryInfo.location(QtCore.QLibraryInfo.PluginsPath)}")
    log(f"PyQt plugin path: {plugin_root}")
    log("Input context plugins:")
    if input_contexts.is_dir():
        for plugin in sorted(input_contexts.iterdir()):
            log(f"  {plugin.name}")
    else:
        log("  <missing>")

    has_fcitx = input_contexts.is_dir() and any(
        "fcitx" in plugin.name.lower() for plugin in input_contexts.iterdir()
    )
    if not has_fcitx and os.environ.get("QT_IM_MODULE", "").lower().startswith("fcitx"):
        log("\nWARNING: QT_IM_MODULE asks for fcitx, but PyQt's bundled Qt has no fcitx input context plugin.")
        log("Native Qt inputs are expected to fail in this environment.")


HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    body {
      font-family: system-ui, sans-serif;
      margin: 18px;
      color: #222;
      background: #fafafa;
    }
    label {
      display: block;
      font-weight: 600;
      margin: 14px 0 6px;
    }
    input, textarea, [contenteditable] {
      box-sizing: border-box;
      width: 100%;
      font: 16px system-ui, sans-serif;
      padding: 8px;
      border: 1px solid #aaa;
      border-radius: 4px;
      background: white;
    }
    textarea {
      min-height: 80px;
    }
    [contenteditable] {
      min-height: 42px;
    }
  </style>
</head>
<body>
  <h2>QtWebEngine HTML inputs</h2>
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
    print_environment()
    print_qt_info()

    from PyQt5.QtCore import Qt
    from PyQt5.QtWebEngineWidgets import QWebEngineView
    from PyQt5.QtWidgets import (
        QApplication,
        QLabel,
        QLineEdit,
        QMainWindow,
        QSplitter,
        QTextEdit,
        QVBoxLayout,
        QWidget,
    )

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
    web.setAttribute(Qt.WA_InputMethodEnabled, True)
    web.setFocusPolicy(Qt.StrongFocus)
    web.setHtml(HTML)

    splitter = QSplitter()
    splitter.addWidget(native)
    splitter.addWidget(web)
    splitter.setSizes([360, 640])

    window = QMainWindow()
    window.setWindowTitle("PyQt5 QtWebEngine IME POC")
    window.resize(1000, 650)
    window.setCentralWidget(splitter)
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

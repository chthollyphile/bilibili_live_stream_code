import site
import sys

for path in ("/usr/lib/python3.14/site-packages",):
    if path not in sys.path:
        sys.path.append(path)

for path in site.getsitepackages():
    if path.startswith("/usr/lib/") and path not in sys.path:
        sys.path.append(path)

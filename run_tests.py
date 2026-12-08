"""Run the full automated test suite:  python run_tests.py

Requires pytest (python -m pip install pytest). The optional scikit-learn cross-check of the
metrics runs only when scikit-learn is installed; the optional GUI test runs only when
streamlit is installed. Skipped tests are reported by pytest with their reason (-rs).
"""
import importlib.util
import subprocess
import sys

if not importlib.util.find_spec("pytest"):
    print("pytest is not installed, so the test suite cannot run.\n"
          "Install it with:  python -m pip install pytest\n"
          "and run this script again.")
    sys.exit(2)

sys.exit(subprocess.call([sys.executable, "-m", "pytest", "tests", "-v", "-rs"]))

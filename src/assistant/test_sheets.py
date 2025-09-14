import os
import sys
from pathlib import Path

# Get the absolute path to src directory
src_path = str(Path(__file__).resolve().parent.parent)
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from dotenv import load_dotenv
from utils import registrar_google_sheets

def test_sheets():
    print("Testing Google Sheets registration...")
    result = registrar_google_sheets(
        nombre="Test User",
        correo="test@example.com",
        programa="Test Mortgage Product"
    )
    print(f"Result: {'✅ Success' if result else '❌ Failed'}")
    return result

if __name__ == "__main__":
    load_dotenv()
    test_sheets()

# How to run this test from Visual Studio Code:
# 1. Open a new terminal in VS Code
# 2. Navigate to the assistant directory:
#    cd src\assistant
# 3. Run the test:
#    python test_sheets.py

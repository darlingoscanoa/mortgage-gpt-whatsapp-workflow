import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Add parent directory to Python path

from dotenv import load_dotenv
from utils import enviar_whatsapp

def test_whatsapp():
    print("Testing WhatsApp notification...")
    result = enviar_whatsapp(
        numero_whatsapp_asesor=os.getenv("MORTGAGE_OFFICER_PHONE"),
        mensaje_asesor="This is a test message from the mortgage assistant"
    )
    print(f"Result: {'✅ Success' if result else '❌ Failed'}")
    return result

if __name__ == "__main__":
    load_dotenv()
    test_whatsapp()

# How to run this test from Visual Studio Code:
# 1. Open a new terminal in VS Code
# 2. Navigate to the assistant directory:
#    cd src\assistant
# 3. Run the test:
#    python test_whatsapp.py

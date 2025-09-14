import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dotenv import load_dotenv
from utils import enviar_correo

def test_email():
    print("Testing email sending...")
    result = enviar_correo(
        nombre_lead="Test User",
        correo_lead=os.getenv("EMAIL_REMITENTE"),  # Send to ourselves
        mensaje_para_lead="This is a test email from the mortgage assistant"
    )
    print(f"Result: {'✅ Success' if result else '❌ Failed'}")
    return result

if __name__ == "__main__":
    load_dotenv()
    test_email()

# How to run this test from Visual Studio Code:
# 1. Open a new terminal in VS Code
# 2. Navigate to the assistant directory:
#    cd src\assistant
# 3. Run the test:
#    python test_email.py

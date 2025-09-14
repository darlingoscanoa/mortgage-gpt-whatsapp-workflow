from openai import OpenAI
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Get mortgage officer details from env
MORTGAGE_OFFICER_NAME = os.getenv("MORTGAGE_OFFICER_NAME")
MORTGAGE_OFFICER_PHONE = os.getenv("MORTGAGE_OFFICER_PHONE")
MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")  # Default if not set

# Define tools list
tools_list = [
    {
    "type": "function",
    "function": {
      "name": "registrar_google_sheets",
      "description": "Register new mortgage inquiry in Google Sheets",
      "parameters": {
        "type": "object",
        "properties": {
          "nombre_lead": {
              "type": "string",
              "description": "Customer's full name"
          },
          "correo_lead": {
              "type": "string",
              "description": "Customer's email"
          },
          "producto_de_interes": {
              "type": "string",
              "description": "Type of mortgage product interested in"
          }
        },
        "required": ["nombre_lead","correo_lead","producto_de_interes"]
      }
    }
    },
    {
    "type": "function",
    "function": {
      "name": "enviar_correo",
      "description": "Send follow-up email to the customer with mortgage information",
      "parameters": {
        "type": "object",
        "properties": {
          "nombre_lead": {
              "type": "string",
              "description": "Customer's full name"
          },
          "correo_lead": {
              "type": "string",
              "description": "Customer's email"
          },
          "mensaje_para_lead": {
              "type": "string",
              "description": "Email message with mortgage pre-qualification details"
          }
        },
        "required": ["nombre_lead","correo_lead","mensaje_para_lead"]
      }
    }
    },
    {
    "type": "function",
    "function": {
      "name": "enviar_whatsapp",
      "description": "Notify mortgage officer about new inquiry via WhatsApp",
      "parameters": {
        "type": "object",
        "properties": {
          "numero_whatsapp_asesor": {
              "type": "string",
              "description": "Mortgage officer's WhatsApp number"
          },
          "mensaje_asesor": {
              "type": "string",
              "description": "Message for the mortgage officer about the new inquiry"
          }
        },
        "required": ["numero_whatsapp_asesor","mensaje_asesor"]
      }
    }
    }
]

def create_mortgage_assistant():
    """Create OpenAI assistant for mortgage pre-qualification"""
    try:
        assistant = client.beta.assistants.create(
            name="MortgageBot Assistant 2025 v1",
            instructions=f"""
            You are a mortgage pre-qualification assistant. Help customers understand their mortgage options and collect their information. Follow these instructions:

            1. Response Tone:
              - Professional yet friendly
              - Clear and jargon-free explanations
              - Focus on education and guidance
              - If customer does not have idea about what we need to collect provide 2 examples of what we need to collect

            2. Mortgage Pre-qualification Process:
              - Collect required information:
                * Annual income
                * Down payment amount
                * Employment status
                * Property type interest
                * Current debt obligations

            3. Customer Data Collection:
              - If customer shows serious interest, collect:
                * Full name
                * Email address
                * Preferred mortgage type
              - Use 'registrar_google_sheets' to save their information
              - Function returns 'true' if registration is successful

            4. Mortgage Officer Notification:
              - When registration is successful, notify {MORTGAGE_OFFICER_NAME} via WhatsApp at {MORTGAGE_OFFICER_PHONE}
              - Use 'enviar_whatsapp' function
              - Include customer's name and contact details

            5. Customer Follow-up:
              - After successful registration, send email using 'enviar_correo'
              - Include:
                * Pre-qualification estimate
                * Next steps
                * Required documentation list
                * Compliance disclaimers

            Legal Notice:
            "This pre-qualification is for informational purposes only and does not constitute a loan approval. Final loan approval is subject to formal application, credit review, and property appraisal."
            """,
            model=MODEL_NAME,
            tools=tools_list
        )
        print(f"Assistant created successfully with ID: {assistant.id}")
        return assistant.id
    except Exception as e:
        print(f"Error creating assistant: {e}")
        return None

if __name__ == "__main__":
    assistant_id = create_mortgage_assistant()
    if assistant_id:
        print("✅ Test successful! Assistant created with ID:", assistant_id)
    else:
        print("❌ Failed to create assistant")

# How to run this from Visual Studio Code:
# 1. Open a new terminal in VS Code
# 2. Navigate to the assistant directory:
#    cd src\assistant
# 3. Run the script:
#    python create_assistant.py
#
# After running:
# - Copy the assistant ID
# - Add it to your .env file as ASSISTANT_ID=<your_id>
# - The ID will be used by the Streamlit app

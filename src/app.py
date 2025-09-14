import streamlit as st
from PIL import Image  # For image handling
import time
from dotenv import load_dotenv
import os
from pathlib import Path
from utils import run_excecuter
from openai import OpenAI


# Load environment variables first
load_dotenv()

# Required environment variables
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable not set")

ASSISTANT_ID = os.getenv("ASSISTANT_ID")
if not ASSISTANT_ID:
    raise ValueError("ASSISTANT_ID environment variable not set")

# Create OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

# UI Configuration
APP_TITLE = os.getenv("APP_TITLE", "L4BT Bank Mortgage Assistant")
BANK_LOGO = os.getenv("BANK_LOGO", "lb4t_bank-logo.png")

# Load bank logo
image_path = os.path.join(Path(__file__).parent, 'images', BANK_LOGO)
if not os.path.exists(image_path):
    raise ValueError(f"Bank logo not found: {image_path}")
image = Image.open(image_path)
st.image(image, use_container_width=True)

# Set the Streamlit application title
st.title(APP_TITLE)

# Initialize chat history if it doesn't exist in session state
if "thread_id" not in st.session_state:
    st.session_state.thread_id = client.beta.threads.create().id
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display message history in the application
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Function to display text with typewriter effect
def typewriter(text: str, speed: int):
    tokens = text.split()
    container = st.empty()
    for index in range(len(tokens) + 1):
        curr_full_text = " ".join(tokens[:index])
        container.markdown(curr_full_text)
        time.sleep(1 / speed)

# Accept user input
if prompt := st.chat_input("Type your message..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display assistant response in chat container
    with st.chat_message("assistant"):
        # Generate text from assistant
        message_box = client.beta.threads.messages.create(thread_id=st.session_state.thread_id, role="user", content=prompt)
       
        # Execute the run
        run = client.beta.threads.runs.create(
            thread_id = st.session_state.thread_id,
            assistant_id = ASSISTANT_ID
        )
        # Show spinner and temporary message while assistant responds
        with st.spinner('Assistant is typing...'):
            st.toast('Thank you for reaching out!', icon='🎉')
            run_excecuter(run)
            message_assistant = client.beta.threads.messages.list(thread_id=st.session_state.thread_id).data[0].content[0].text.value
        # Display assistant response with typewriter effect
        typewriter(message_assistant, 50)

    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": message_assistant})

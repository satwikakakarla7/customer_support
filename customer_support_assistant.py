import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# Load API key from the .env file
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

# Configure the Streamlit page
st.set_page_config(
    page_title="Customer Support Assistant",
    page_icon="🎧",
    layout="centered"
)

# Add a simple background and chatbot styling
st.markdown("""
<style>
.stApp {
    background-color: #edf4ff;
}
.block-container {
    max-width: 900px;
    padding-top: 2rem;
}
.hero {
    background:
    linear-gradient(rgba(0,0,0,0.48), rgba(0,0,0,0.48)),
    url("https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=1400");
    background-size: cover;
    background-position: center;
    padding: 55px 30px;
    border-radius: 18px;
    margin-bottom: 25px;
    text-align: center;
}
.hero h1 {
    color: white;
    font-size: 38px;
}
.hero p {
    color: white;
    font-size: 16px;
}
div[data-testid="stChatMessage"] {
    background-color: white;
    border-radius: 12px;
    padding: 12px;
    border: 1px solid #e0e8e4;
}
div[data-testid="stChatInput"] {
    border-radius: 14px;
    border: 1px solid #2456a6;
}
div.stButton > button {
    border-radius: 10px;
    border: 1px solid #2456a6;
    color: #2456a6;
}
</style>
""", unsafe_allow_html=True)

# Display the chatbot heading
st.markdown("""
<div class="hero">
    <h1>🎧 Customer Support Assistant</h1>
    <p>We're here to help with your shopping questions.</p>
</div>
""", unsafe_allow_html=True)

# Check whether the API key is available
if not api_key:
    st.error("Groq API key not found. Check your .env file.")
    st.stop()

# Connect to Groq
client = Groq(api_key=api_key)

# Select the LLM model
model_choice = st.selectbox(
    "Choose your LLM model",
    [
        "openai/gpt-oss-120b",
        "llama-3.1-8b-instant"
    ]
)

# Give instructions to the chatbot
SYSTEM_PROMPT = """You are an Online Shopping Customer Support Assistant.

Rules:
1. Answer only online shopping and customer-support questions.
2. Explain orders, delivery, returns, refunds and payments in general.
3. Do not invent order details or refund status.
4. Do not claim to access accounts or perform actions.
5. Never ask for passwords, OTPs or full card numbers.
6. Suggest contacting the seller or official support when needed.
7. Politely decline unrelated questions.
8. Be polite, simple and concise."""

# Create chat memory
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Get the user's question
user_input = st.chat_input("Type your question here...")

if user_input:
    # Save and display the user's question
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    # Prepare system prompt and conversation history
    conversation = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]
    conversation.extend(st.session_state.messages)

    # Send the conversation to Groq
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                response = client.chat.completions.create(
                    model=model_choice,
                    messages=conversation,
                    temperature=0.3,
                    max_tokens=250
                )

            # Get and display the model's answer
            answer = response.choices[0].message.content
            if not answer:
                answer = "Sorry, I couldn't generate a response."

            st.markdown(answer)

            # Save the assistant's answer
            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

        except Exception as e:
            st.error(f"Unable to get a response: {e}")

# Clear the conversation
if st.button("Clear chat"):
    st.session_state.messages = []
    st.rerun()

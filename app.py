import os
import streamlit as st
from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage, AssistantMessage
from azure.core.credentials import AzureKeyCredential
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure GitHub Models endpoint and token
endpoint = "https://models.github.ai/inference"
model_name = "gpt-4o"
token = os.environ.get("GITHUB_TOKEN")

st.set_page_config(page_title="GitHub Chatbot", page_icon="🤖")

# Custom CSS for a smooth, premium aesthetic
css = """
<style>
    /* Main background gradient */
    .stApp {
        background-image: radial-gradient(circle at 50% 0%, #171717 0%, #000000 100%);
    }
    
    /* Header styling */
    h1 {
        color: #f97316 !important;
        text-align: center;
        font-weight: 500 !important;
        letter-spacing: -0.5px;
        padding-bottom: 1rem;
    }
    
    /* Chat message containers - Glassmorphism */
    [data-testid="stChatMessage"] {
        background-color: rgba(23, 23, 23, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 28px;
        padding: 1.2rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.2), 0 4px 6px -2px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        animation: fadein 0.5s ease-out;
    }
    
    /* Smooth hover effect */
    [data-testid="stChatMessage"]:hover {
        transform: translateY(-3px) scale(1.01);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3), 0 10px 10px -5px rgba(0, 0, 0, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.15);
    }
    
    /* User message specific styling */
    [data-testid="stChatMessage"][data-baseweb="block"]:has([data-testid="stIconMaterial"][title="user"]) {
        background-color: rgba(249, 115, 22, 0.15);
        border: 1px solid rgba(249, 115, 22, 0.3);
        margin-left: 2rem;
    }
    
    /* Assistant message styling */
    [data-testid="stChatMessage"]:not(:has([data-testid="stIconMaterial"][title="user"])) {
        margin-right: 2rem;
    }
    
    /* Input box styling */
    .stChatInput {
        background-color: rgba(23, 23, 23, 0.9) !important;
        border: 1px solid rgba(249, 115, 22, 0.5) !important;
        border-radius: 30px !important;
        transition: all 0.3s ease;
    }
    
    .stChatInput:focus-within {
        border: 1px solid rgba(249, 115, 22, 1) !important;
    }

    /* Keyframe animation for smooth entry */
    @keyframes fadein {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
</style>
"""
st.markdown(css, unsafe_allow_html=True)

st.title("🤖 GitHub Chatbot")
st.markdown("Powered by **GPT-4o** via GitHub Inference API")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("What is up?"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call Azure AI Inference
    if not token:
        st.error("GITHUB_TOKEN is not set in the environment variables.")
    else:
        try:
            client = ChatCompletionsClient(
                endpoint=endpoint,
                credential=AzureKeyCredential(token),
            )
            
            # Convert Streamlit history to Azure AI Inference message format
            azure_messages = [SystemMessage("You are a helpful assistant.")]
            for msg in st.session_state.messages:
                if msg["role"] == "user":
                    azure_messages.append(UserMessage(msg["content"]))
                elif msg["role"] == "assistant":
                    azure_messages.append(AssistantMessage(msg["content"]))

            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                
                # Fetch response
                response = client.complete(
                    messages=azure_messages,
                    model=model_name
                )
                
                full_response = response.choices[0].message.content
                message_placeholder.markdown(full_response)
                
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            st.error(f"Error: {e}")

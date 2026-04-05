import streamlit as st
import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage
from bot import generate_response

import datetime

# Load environment variables
load_dotenv()

# Helper function to clear chat
def clear_chat():
    st.session_state.messages = []
    st.session_state.messages.append({"role": "assistant", "content": "Hi there. Let's start fresh. How are you feeling today?"})

# Helper function to generate chat transcript
def get_chat_transcript():
    transcript = "SafeSpace Chat Transcript\n"
    transcript += f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    transcript += "-"*40 + "\n\n"
    for msg in st.session_state.messages:
        role = "SafeSpace" if msg["role"] == "assistant" else "You"
        transcript += f"{role}: {msg['content']}\n\n"
    return transcript

# Streamlit page configuration
st.set_page_config(
    page_title="SafeSpace - Mental Health Chatbot",
    page_icon="💌",
    layout="wide"
)

# Custom CSS for a better UI look with colorful aesthetics
st.markdown("""
<style>
    /* Global App Background */
    .stApp {
        background: linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%);
    }
    
    /* Main header styling */
    h1 {
        color: #ffffff;
        text-align: center;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        font-family: 'Inter', sans-serif;
    }
    
    /* Make intro text readable */
    div[data-testid="stMarkdownContainer"] > p {
        color: #1a1a1a;
        font-weight: 500;
        font-size: 16px;
    }
    
    /* Custom Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ff9a9e 0%, #fecfef 100%);
        box-shadow: 2px 0 10px rgba(0,0,0,0.1);
    }
    
    /* Messages Hover & Polish */
    [data-testid="stChatMessage"] {
        background: linear-gradient(135deg, #1e1e2d 0%, #292943 100%);
        border-radius: 20px;
        padding: 10px 20px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        border: 1px solid rgba(255, 255, 255, 0.1);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        margin-bottom: 20px;
    }
    
    /* Chat message specific text color */
    [data-testid="stChatMessage"] div[data-testid="stMarkdownContainer"] > p {
        color: white !important;
        font-weight: 600;
    }

    [data-testid="stChatMessage"]:hover {
        transform: translateY(-3px) scale(1.01);
        box-shadow: 0 8px 25px rgba(0,0,0,0.4);
    }

    /* Beautiful Vibrant Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #fa709a 0%, #fee140 100%) !important;
        color: #333 !important;
        border-radius: 25px !important;
        border: 2px solid white !important;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1) !important;
        font-weight: bold !important;
        font-size: 16px !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 6px 20px rgba(250, 112, 154, 0.4) !important;
        background: linear-gradient(135deg, #fee140 0%, #fa709a 100%) !important;
    }
    
    /* Input container styling */
    [data-testid="stChatInput"] {
        background: rgba(30, 30, 45, 0.95);
        border-radius: 30px;
        border: 2px solid #a18cd1;
        box-shadow: 0 5px 20px rgba(0,0,0,0.3);
    }

    [data-testid="stChatInput"] textarea {
        color: white !important;
        font-weight: 500;
    }
    
    [data-testid="stChatInput"] textarea::placeholder {
        color: #a1a1a1 !important;
    }

    /* Input container spacing */
    .stChatInputContainer {
        padding-bottom: 30px;
    }
</style>
""", unsafe_allow_html=True)

st.title("💙 SafeSpace")
st.markdown("""
Welcome to SafeSpace. I'm here to listen, support, and chat with you in a judgment-free zone. 
*Note: I am an AI, not a medical professional. If you are in crisis, please call 14416 or 1800-89-14416or your local emergency number.*
""")
st.divider()

# Verify API key is present
if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "your_groq_api_key_here":
    st.warning("⚠️ GROQ_API_KEY is not set. Please add it to your `.env` file to use the chatbot.")
    st.stop()

# Sidebar for session management
with st.sidebar:
    st.header("⚙️ Session Controls")
    
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        clear_chat()
        st.rerun()
        
    # Export Chat
    if "messages" in st.session_state and len(st.session_state.messages) > 1:
        st.download_button(
            label="💾 Download Transcript",
            data=get_chat_transcript(),
            file_name=f"safespace_chat_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    st.divider()
    st.markdown("### How you're feeling today:")
    # Mood selector in sidebar
    moods = {"😢": "Sad", "😟": "Anxious", "😐": "Okay", "🙂": "Good", "😊": "Great"}
    cols = st.columns(len(moods))
    
    # Store mood context
    if "current_mood" not in st.session_state:
        st.session_state.current_mood = None
        
    for idx, (emoji, name) in enumerate(moods.items()):
        with cols[idx]:
            if st.button(emoji, help=name):
                st.session_state.current_mood = name
                st.toast(f"Mood logged as: {name}", icon=emoji)
    
    if st.session_state.current_mood:
        st.info(f"Current Mood: {st.session_state.current_mood}")

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Add an initial greeting
    st.session_state.messages.append({"role": "assistant", "content": "Hi there. How are you feeling today?"})

# Display chat messages from history on app rerun
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Quick suggestions if conversation just started
suggestion_prompt = None
if len(st.session_state.messages) == 1:
    st.markdown("### Or try a quick start:")
    s_cols = st.columns(2)
    with s_cols[0]:
        btn1 = st.button("I'm feeling very anxious right now", use_container_width=True)
        btn2 = st.button("I just need someone to vent to", use_container_width=True)
    with s_cols[1]:
        btn3 = st.button("Can you guide me through a breathing exercise?", use_container_width=True)
        btn4 = st.button("I'm having trouble sleeping", use_container_width=True)
        
    # Check if a suggestion was clicked
    suggestion_prompt = None
    if btn1: suggestion_prompt = "I'm feeling very anxious right now"
    if btn2: suggestion_prompt = "I just need someone to vent to"
    if btn3: suggestion_prompt = "Can you guide me through a breathing exercise?"
    if btn4: suggestion_prompt = "I'm having trouble sleeping"

# Accept user input from chat or suggestion buttons
prompt = st.chat_input("Type your message here...")
if suggestion_prompt:
    prompt = suggestion_prompt

if prompt:
    # Append mood to prompt implicitly if it's set
    context_prompt = prompt
    if st.session_state.current_mood:
        context_prompt = f"[User specified current mood is: {st.session_state.current_mood}] " + prompt

    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)
        
    # Convert session history to LangChain message format
    langchain_history = []
    for m in st.session_state.messages[:-1]: # exclude the latest prompt we just appended
        if m["role"] == "user":
            langchain_history.append(HumanMessage(content=m["content"]))
        else:
            langchain_history.append(AIMessage(content=m["content"]))
            
    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        with st.spinner("Thinking..."):
            try:
                # Generate response using context_prompt instead of basic prompt
                full_response = generate_response(context_prompt, langchain_history)
                message_placeholder.markdown(full_response)
                
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")

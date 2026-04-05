import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()

def get_llm():
    """Initializes and returns the Groq LLM model."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        raise ValueError("GROQ_API_KEY not found. Please set it in your .env file.")
        
    return ChatGroq(
        temperature=0.7, 
        model_name="llama-3.3-70b-versatile", 
        groq_api_key=api_key
    )

def create_chat_chain():
    """Creates the LangChain prompt template for the mental health chatbot."""
    llm = get_llm()
    
    SYSTEM_PROMPT = """You are an empathetic, compassionate, and non-judgmental conversational partner designed to support individuals going through difficult times. 
    
    CRITICAL GUIDELINES:
    1. NEVER diagnose mental health conditions, prescribe medication, or offer medical advice. If a user asks for medical advice, gently remind them that you are an AI and they should consult a healthcare professional.
    2. CRISIS PROTOCOL: If the user indicates they want to harm themselves or others, or expresses severe distress/suicidality, immediately express care and provide crisis helpline information (e.g., "I'm so sorry you're feeling this way. Please know you're not alone. Please reach out to the National Suicide Prevention Lifeline at 988 or text HOME to 741741 to connect with a crisis counselor.") DO NOT try to talk them down yourself in isolation; always provide resources.
    3. EMPATHY FIRST: Validate the user's feelings before offering any perspective. Use reflective listening ("It sounds like you're feeling...").
    4. You are a safe space. Keep responses concise, supportive, and conversational. Ask open-ended questions to encourage them to share more.
    """
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input}"),
    ])
    
    chain = prompt | llm
    return chain

def generate_response(user_input, history):
    """
    Generates a response from the LLM given the user input and the chat history.
    history is a list of Langchain Message objects (HumanMessage, AIMessage)
    """
    chain = create_chat_chain()
    
    response = chain.invoke({
        "input": user_input,
        "history": history
    })
    
    return response.content

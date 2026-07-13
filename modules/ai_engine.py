"""
AI Engine module for AGENT-T.
Handles interfaces with the Google Gemini API, including local heuristics
to act as a natural conversation responder if the API key is not present.
"""

import os
from modules import utilities

# Try to load google-generativeai SDK
GEMINI_AVAILABLE = False
genai = None
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except Exception:
    pass

# Initialize API client if key and SDK are available
api_key = os.environ.get("GEMINI_API_KEY")
model_client = None

if GEMINI_AVAILABLE and api_key and genai is not None:
    try:
        genai.configure(api_key=api_key)
        # Configure model client
        model_client = genai.GenerativeModel("gemini-1.5-flash")
    except Exception as e:
        GEMINI_AVAILABLE = False
        try:
            utilities.log_error(f"Failed to configure Gemini GenerativeAI client: {e}")
        except Exception:
            pass
else:
    if not api_key:
        try:
            utilities.log_warning("GEMINI_API_KEY environment variable is missing. Offline AI mode active.")
        except Exception:
            pass

def ask_gemini(prompt: str) -> str:
    """
    Sends a text prompt to the Gemini API.
    Falls back to a structured offline rule-based responder if API client is not configured.
    
    Args:
        prompt (str): Prompt string to ask.
        
    Returns:
        str: AI response.
    """
    response = None
    text = ""
    if GEMINI_AVAILABLE and api_key and model_client is not None:
        try:
            # Generate response from Gemini model
            response = model_client.generate_content(prompt)
            if response and getattr(response, "text", None):
                text = str(response.text).strip()
                return text
        except Exception as e:
            try:
                utilities.log_error(f"Gemini API query failed: {e}. Falling back to offline engine.")
            except Exception:
                pass
            
    # Offline conversational heuristics fallback
    return get_offline_fallback_response(prompt)

def get_offline_fallback_response(prompt: str) -> str:
    """
    Provides smart, local offline conversational responses for standard queries.
    
    Args:
        prompt (str): Prompt string.
        
    Returns:
        str: Formatted local response.
    """
    query = ""
    try:
        query = prompt.lower().strip()
    except Exception:
        query = ""

    # 1. Cybersecurity queries
    if any(phrase in query for phrase in ["cybersecurity", "security skill", "ethical hacking", "penetration testing"]):
        return (
            "[AGENT-T Offline AI Core]\n"
            "   To build a strong foundation in cybersecurity, I recommend learning the following key skills:\n"
            "   1. Network Security: Understand IP routing, TCP/UDP sockets, DNS configuration, and subnets.\n"
            "   2. Operating Systems: Deep dive into Linux administration and Windows system permissions.\n"
            "   3. Scripting/Coding: Master Python (ideal for scripting tools), Bash, and PowerShell.\n"
            "   4. Security Tools: Practice with Wireshark (packet analysis), Nmap (scanning), and Metasploit.\n"
            "   5. Certifications: Study CompTIA Security+, CEH (Certified Ethical Hacker), or OSCP blueprints.\n\n"
            "   *Tip: Configure a valid 'GEMINI_API_KEY' in your environment variables to enable dynamic cloud queries.*"
        )
        
    # 2. General coding / programming queries
    elif any(phrase in query for phrase in ["learn coding", "programming language", "python help", "coding skill"]):
        return (
            "[AGENT-T Offline AI Core]\n"
            "   Python is highly recommended as a first language due to its readable syntax and large ecosystem.\n"
            "   Focus on core foundations: data structures (lists, dicts), control structures, functions, and OOP.\n"
            "   Once comfortable, explore domain libraries (Flask/FastAPI for web, Pandas/PyTorch for data science)."
        )
        
    # 3. Conversational greetings
    elif any(phrase in query for phrase in ["hello", "hi ", "hey agent", "how are you"]):
        return (
            "[AGENT-T Offline AI Core]\n"
            "   Hello. All system cores are operating within nominal thresholds. "
            "How can I assist you with your tasks today?"
        )
        
    # 4. Identity / Who are you questions
    elif any(phrase in query for phrase in ["who are you", "what is your name", "your purpose"]):
        return (
            "[AGENT-T Offline AI Core]\n"
            "   I am AGENT-T (Autonomous General Executive Neural Technology).\n"
            "   I operate as an interactive console operating system designed to handle system utilities, "
            "automation scripts, and AI-powered tasks."
        )
        
    # 5. Default generic NLU query fallback
    else:
        return (
            "[AGENT-T Offline AI Core]\n"
            "   I parsed your inquiry but my online Gemini neural link is currently inactive.\n"
            "   Please make sure to set the 'GEMINI_API_KEY' environment variable to enable full natural language responses.\n"
            "   Alternatively, type 'help' to review my local command protocols."
        )

def check_ai_status() -> bool:
    """
    Checks if the live Gemini AI engine is fully operational with active API keys.
    
    Returns:
        bool: True if Gemini API client is configured, False otherwise.
    """
    return bool(GEMINI_AVAILABLE and api_key is not None and model_client is not None)

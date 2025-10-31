import ollama
import json
import re
from config import Config

# Load sample playbooks (cyber ops knowledge base)
def load_playbooks():
    try:
        with open(Config.PLAYBOOKS_PATH, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        # Fallback sample playbook
        return {
            "phishing_response": "Isolate endpoint, scan for malware, notify users, update training.",
            "ddos_mitigation": "Activate CDN, rate-limit traffic, monitor for patterns.",
            "alert_summary": "Prioritize by CVSS score >7, check IOCs in SIEM."
        }

PLAYBOOKS = load_playbooks()

# Redact sensitive data (basic: mask IPs, SSNs)
def redact_input(text):
    # Simple regex for IPs and SSNs
    text = re.sub(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b', '[REDACTED_IP]', text)
    text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[REDACTED_SSN]', text)
    return text

# Generate secure prompt for Ollama (with governance: enforce cyber ops context)
def generate_prompt(user_message, role):
    redacted_msg = redact_input(user_message)
    system_prompt = f"""You are SecureChat Ops, a virtual analyst for Cyber Operations. 
    Role: {role}. Respond only to SOC-related queries: alert analysis, threat hunting, playbook reference.
    Use these playbooks: {json.dumps(PLAYBOOKS)}.
    Keep responses concise, actionable. Do not speculate or generate code unless requested for ops.
    Log for audit: Summarize key actions."""
    return f"{system_prompt}\nUser: {redacted_msg}\nAssistant:"

# Query Ollama
def get_response(prompt):
    try:
        response = ollama.chat(model='llama3', messages=[{'role': 'user', 'content': prompt}])
        return response['message']['content']
    except Exception as e:
        return f"Error querying AI: {str(e)}. Ensure Ollama is running with llama3 model."
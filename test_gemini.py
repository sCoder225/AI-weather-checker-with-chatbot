import google.generativeai as genai
from dotenv import load_dotenv
import os

# Load from .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("❌ GEMINI_API_KEY not found in .env file")
    exit()

print(f"✅ Loaded API key: {api_key[:8]}...")

genai.configure(api_key=api_key)

# List available models
print("\nAvailable models:")
for m in genai.list_models():
    print("-", m.name)

# Test generation
try:
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content("Explain DBMS in simple terms")
    print("\nResponse:\n", response.text)
except Exception as e:
    print("Error:", e)

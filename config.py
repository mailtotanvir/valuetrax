import os

class Config:
    APP_NAME = "valuetrax"
    VERSION = "1.0.0"
    HOST = "0.0.0.0"
    PORT = 8003
    
    # Database
    DB_PATH = os.path.join(os.path.dirname(__file__), "valuetrax.db")
    
    # FinOps Token Economics Pricing (Cost per 1,000,000 tokens)
    MODEL_PRICING = {
        "gpt-4o": {
            "name": "OpenAI GPT-4o",
            "input_rate": 2.50,
            "output_rate": 10.00,
            "accuracy": "95%",
            "latency": "1.1s"
        },
        "claude-3-5-sonnet": {
            "name": "Anthropic Claude 3.5 Sonnet",
            "input_rate": 3.00,
            "output_rate": 15.00,
            "accuracy": "97%",
            "latency": "1.4s"
        },
        "gemini-1-5-flash": {
            "name": "Google Gemini 1.5 Flash",
            "input_rate": 0.075,
            "output_rate": 0.30,
            "accuracy": "85%",
            "latency": "0.6s"
        },
        "llama-3-local": {
            "name": "Ollama Llama 3 (Local)",
            "input_rate": 0.00,
            "output_rate": 0.00,
            "accuracy": "78%",
            "latency": "2.5s"
        }
    }
    
    # FinOps Workflow Budget Envelope
    DEFAULT_BUDGET_ENVELOPE = 1.50 # Max $1.50 per agentic workflow

config = Config()

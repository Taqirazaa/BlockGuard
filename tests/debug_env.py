from dotenv import load_dotenv, dotenv_values
import os

print("--- ENV VAR CHECK ---")
# Load values directly from file to verify file content vs process env
config = dotenv_values(".env")
print(f"Keys in .env file: {list(config.keys())}")

load_dotenv()
print(f"INFURA_API_KEY in os.environ: {'INFURA_API_KEY' in os.environ}")
print(f"INFURA_URL in os.environ: {'INFURA_URL' in os.environ}")

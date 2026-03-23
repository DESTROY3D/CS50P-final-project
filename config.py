from dotenv import load_dotenv
import os

load_dotenv()

SEARCHAPI_KEY = os.getenv("SEARCHAPI_KEY")
SERPAPI_KEY = os.getenv("SERPAPI_KEY")
GOOGLEAPI_KEY = os.getenv("GOOGLEAPI_KEY")
EXCHANGERATE_API = os.getenv("EXCHANGERATE_API")
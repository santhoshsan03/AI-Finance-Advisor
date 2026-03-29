import os
import sys

# Ensure the root directory is in the python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Import the actual streamlit application from the frontend module
from frontend import streamlit_app

if __name__ == "__main__":
    streamlit_app.main()

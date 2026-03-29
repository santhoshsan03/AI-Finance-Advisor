# AI-Finance-Advisor

## Project Overview

The AI Financial Intelligence Platform is a comprehensive, production-ready enterprise application designed to provide holistic financial advice, document intelligence, and real-time analytics. Originally built as an Investment Advisor, it has been significantly upgraded to leverage multiple AI domains into a single unified dashboard system.

By integrating Advanced Machine Learning models, Computer Vision, Natural Language Processing, and Retrieval-Augmented Generation (RAG), the platform processes unstructured financial documents (receipts, contracts, bank statements) and combines this insight with deep financial profiling to deliver tailored investment strategies.

---

## Architecture

The project follows a modular, scalable architecture organized as follows:

```
ai_financial_intelligence_platform/
├── app/
│   ├── api/            # Future API integration endpoints
│   ├── cv_processing/  # Computer Vision module (Payment Slip Scanner)
│   ├── ml_models/      # Financial Analysis Engine & Explainable AI
│   ├── nlp_processing/ # Natural Language Processing (Entity extraction)
│   ├── rag_system/     # FAISS Vector Store + Generative AI Chatbot
│   ├── services/       # Auth Services & PDF generators
│   ├── utils/          # Helper modules
│   └── database/       # SQLite databases for session management
├── frontend/
│   ├── streamlit_app.py # Main UI application
│   └── visualizations.py# Plotly data science dashboards
├── vector_store/       # Directory for serialized models/FAISS indices
├── data/               # Local user data assets
├── tests/              # Pytest component test cases
├── app.py              # Application Launcher
├── requirements.txt    # Project dependencies
└── README.md           # This file
```

---

## Capabilities & Feature List

1. **AI / ML Financial Profiler:** Predicts optimal asset allocation based on age, income, and risk tolerance using `RandomForestRegressor`. Offers Explainable AI output describing decisions.
2. **Computer Vision Scanning:** Upload a receipt or payment slip. The system uses Tesseract OCR and Regex parsing to autofill fields like Merchant, Amount, and Date.
3. **NLP Document Processing:** Upload unstructured files. SpaCy performs Named Entity Recognition (NER) for Dates, Organizations, and Money.
4. **Generative AI Chatbot:** Talk directly to a financial assistant powered by Groq (Llama-3). 
5. **RAG Knowledge Retrieval:** Upload personal financial documents directly into the Chatbot via FAISS vector indexing; the AI grounds its financial advice on your specific documents.
6. **Data Science Dashboards:** Deep dive into visual analytics rendered with Plotly, mapping your risk-return ratio against market expectations.

---

## Setup Instructions

### Prerequisites
- **Python 3.9+**
- **Tesseract OCR**: Needs to be installed on your operating system (e.g., `apt-get install tesseract-ocr` or Windows installer).
- **Groq API Key**: Needed for the conversational Generative AI.

### Installation

1. Select your Python virtual environment and activate it.
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Download the spaCy NLP model:
   ```bash
   python -m spacy download en_core_web_sm
   ```

4. Create a `.env` file in the root directory and add your keys:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

### Running the App

```bash
streamlit run app.py
```

---

## Example Queries (AI Assistant)

Try asking the assistant these queries once you have updated your profile:
- *"Explain my current investment risk in simple terms."*
- *"Based on my uploaded bank statement, what is my biggest expense?"*
- *"What are the risks in adding high-volatility cryptocurrency to my current profile?"*
- *"Summarize the contract I just uploaded."*

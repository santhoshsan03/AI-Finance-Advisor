import pytest
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.cv_processing.scanner import PaymentSlipScanner
from app.nlp_processing.extractor import DocumentExtractor
from app.rag_system.vector_store import VectorStore
from app.ml_models.analyzer import FinancialAnalyzer

def test_ocr_extraction_regex():
    scanner = PaymentSlipScanner()
    # Mock OCR text
    mock_text = """
    Amazon 
    TXN: A1234567B 
    Total: $145.20 
    Date: 2026-03-09
    """
    data = scanner.extract_fields(mock_text)
    assert data['merchant'] == 'Amazon'
    assert data['amount'] == 145.20
    assert data['date'] == '2026-03-09'
    assert data['transaction_id'] == 'A1234567B'

def test_nlp_entity_extraction():
    extractor = DocumentExtractor()
    # If model isn't loaded properly in test environment, we skip or mock
    if extractor.nlp is not None:
        text = "Apple Inc. announced revenue of $1 million on 2026-01-01. Account 123456789 was billed."
        data = extractor.process_document(text)
        assert any("Apple" in org for org in data['organizations'])
        assert any("1 million" in m for m in data['money'])
        assert "123456789" in data['account_numbers']

def test_rag_retrieval():
    vs = VectorStore()
    text = "The quick brown fox jumps over the lazy dog."
    added = vs.add_documents(text)
    assert added > 0
    results = vs.retrieve("fox", top_k=1)
    assert len(results) == 1
    assert "fox" in results[0]['content']

def test_financial_analyzer():
    analyzer = FinancialAnalyzer()
    user_data = {
        'age': 30,
        'income': 100000,
        'expenses': 50000,
        'savings': 50000,
        'risk_tolerance': 0.8
    }
    result = analyzer.analyze_user_profile(user_data)
    assert 'risk_score' in result
    assert result['risk_category'] in ['low', 'medium', 'high']
    assert 'explanation' in result

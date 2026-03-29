import spacy
import re

class DocumentExtractor:
    def __init__(self):
        # We will load the small spacy model. 
        # Needs `python -m spacy download en_core_web_sm`
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            self.nlp = None

    def process_document(self, text):
        """
        Process the document text using spaCy and regex 
        to extract financial entities and structure.
        """
        result = {
            "organizations": [],
            "dates": [],
            "money": [],
            "account_numbers": [],
            "summary": "No text provided.",
            "error": None
        }

        if not text or len(text.strip()) == 0:
            return result

        if self.nlp is None:
            result["error"] = "SpaCy model 'en_core_web_sm' is not loaded."
            return result

        doc = self.nlp(text)

        # 1. Entity Recognition (SpaCy)
        orgs = set()
        dates = set()
        monies = set()

        for ent in doc.ents:
            if ent.label_ == "ORG":
                orgs.add(ent.text)
            elif ent.label_ == "DATE":
                dates.add(ent.text)
            elif ent.label_ == "MONEY":
                monies.add(ent.text)

        result["organizations"] = list(orgs)
        result["dates"] = list(dates)
        result["money"] = list(monies)

        # 2. Extract Account Numbers (Regex fallback)
        # Typically looks like account numbers, IBANs, or patterns of 8-12 digits
        acc_pattern = r'\b(?:Acct|Account|ACC)[:\-\s]*([A-Z0-9]{8,15})\b'
        matches = re.finditer(acc_pattern, text, re.IGNORECASE)
        accs = set([m.group(1) for m in matches])
        result["account_numbers"] = list(accs)

        # 3. Simple Extractive Summarization
        # Get first few meaningful sentences
        sentences = list(doc.sents)
        if len(sentences) > 0:
            summary = " ".join([sent.text for sent in sentences[:3]])
            result["summary"] = summary

        return result

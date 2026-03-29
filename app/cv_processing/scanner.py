import cv2
import pytesseract
import re
from PIL import Image
import numpy as np

# Set Tesseract path for macOS (Homebrew installation)
pytesseract.pytesseract.tesseract_cmd = "/opt/homebrew/bin/tesseract"


class PaymentSlipScanner:
    def __init__(self):
        # Configure tesseract options
        self.custom_config = r'--oem 3 --psm 6'

    def process_image(self, image_bytes):
        """
        Takes raw image bytes, converts them, extracts text, and parses fields.
        """

        try:
            # Convert bytes to numpy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if img is None:
                return {'error': "Image could not be decoded."}

            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Apply thresholding
            _, threshold = cv2.threshold(
                gray, 150, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU
            )

            # Convert to PIL image
            pil_img = Image.fromarray(threshold)

            # OCR extraction
            text = pytesseract.image_to_string(pil_img, config=self.custom_config)

        except Exception as e:
            return {'error': f"OCR Failed. Is Tesseract installed? Details: {str(e)}"}

        return self.extract_fields(text)

    def extract_fields(self, text):
        """
        Extract structured data using regex from OCR text.
        """

        extracted_data = {
            "merchant": "Unknown Merchant",
            "amount": 0.0,
            "date": None,
            "transaction_id": None
        }

        lines = [line.strip() for line in text.split('\n') if line.strip()]

        # Attempt to find Merchant
        if lines:
            for line in lines[:3]:
                if any(c.isalpha() for c in line) and len(line) > 3:
                    extracted_data["merchant"] = line
                    break

        # Attempt to find Amount
        amount_pattern = r'\$?\s*(\d+[.,]\d{2})'
        for line in lines:
            matches = re.finditer(amount_pattern, line)
            for match in matches:
                try:
                    val = float(match.group(1).replace(',', '.'))
                    if val > extracted_data['amount']:
                        extracted_data['amount'] = val
                except:
                    pass

        # Attempt to find Date
        date_pattern = r'(\d{2,4}[-/]\d{1,2}[-/]\d{2,4})'
        for line in lines:
            match = re.search(date_pattern, line)
            if match:
                extracted_data["date"] = match.group(1)
                break

        # Attempt to find Transaction ID
        txn_pattern = r'(?i)(txn|transaction|ref|reference)[:\-\s]*([A-Z0-9]+)'
        for line in lines:
            match = re.search(txn_pattern, line)
            if match:
                extracted_data["transaction_id"] = match.group(2)
                break

        return extracted_data
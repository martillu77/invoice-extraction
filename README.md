# Invoice Extraction Pipeline (LLM-based, Mistral)

## Overview

This project is a lightweight pipeline that extracts structured data from invoice documents using a Large Language Model (LLM), in this case the Mistral model. It is designed to transform unstructured invoice text (typically extracted from PDFs) into a consistent JSON format, with basic validation and error tracking.

It requires the MISTRAL_API_KEY environment variable to be properly set.

The system is intentionally simple and focuses on robustness rather than model complexity.

---

## Features

- Extracts structured fields from raw invoice text
- Normalizes output into a fixed JSON schema
- Handles inconsistent or noisy LLM outputs
- Validates extracted data (types, required fields, consistency checks)
- Detects and logs problematic cases for debugging
- Supports multiple invoice formats (including irregular layouts)

Several examples of invoices are provided as PDFs.



---

## Pipeline:

### 1. PDF to Text
- Invoice PDFs are converted into raw text using a PDF parser.
- Output is unstructured text, often noisy or poorly formatted.

### 2. LLM Extraction
- Raw text is sent to an LLM.
- The model is prompted to return a structured JSON object.

### 3. Normalization
- Fixes common inconsistencies:
  - Date formats
  - Numeric representations
  - Missing or partial fields

### 4. Validation
- Ensures output follows expected schema:
  - Required fields are present
  - Data types are correct
  - Currency format is valid (ISO 4217)
  - Basic consistency checks (e.g. totals vs item sums)

### 5. Error Logging
- Invalid or suspicious outputs are stored for later inspection.
- Each saved case includes:
  - Raw LLM output
  - Parsed structured data
  - Validation issues and warnings



---

## Output Schema

Each invoice is converted into the following structure:

```json
{
  "company": "string",
  "date": "YYYY-MM-DD or original format if unclear",
  "total": number,
  "invoice_currency": "ISO 4217 currency code (e.g. EUR, USD, JPY)",
  "items": [
    {
      "name": "string",
      "quantity": number,
      "unit_price": number,
      "line_total": number,
      "currency": "optional ISO 4217 code"
    }
  ]
}


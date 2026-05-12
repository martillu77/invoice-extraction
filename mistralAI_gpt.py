from mistralai import Mistral

import os
import time

def handle_invoice(text):
    prompt = f"""
Extract structured data from this invoice.
- Return ONLY valid JSON (no explanations)
- Use EXACTLY the field names provided
- Currency must be a 3-letter ISO 4217 code (e.g. USD, EUR, JPY)
- Always include invoice currency (use the currency of the total)
- Include item currency only if different from invoice currency
- For missing fields use null
For each item:
- Extract quantity from text when explicitly mentioned (e.g. "3 machines" → quantity = 3)
- unit_price = price per unit. Use unit_price before tax when both before-tax and after-tax values are present
- line_total should be the final amount for that line (including tax if available)
- Use explicit values from the invoice when available
- Only compute unit_price if it is not explicitly given
Items are products or services sold:
- Do NOT include taxes (VAT, IVA) as items
- Do NOT include subtotal, total, or tax summary lines as items
- Additional charges (e.g. surcharges) are separate items with quantity = 1
Return this schema:
{{
  "company": string,
  "date": string (YYYY-MM-DD if possible. If unclear, return original string),
  "total": number,
  "invoice_currency": string (ISO 4217, e.g. USD, EUR, JPY),
  "items": [
    {{
      "name": string,
      "quantity": number,
      "unit_price": number,
      "line_total": number,
      "currency": string (only if different than invoice_currency, otherwise omit. If needed use ISO 4217)
    }}
  ]
}}

Invoice text:
{text}
"""

#    print(prompt)


    # Get you API's key:
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        raise ValueError("MISTRAL_API_KEY environment variable not found")

    # Initialize the client with your API key
    client = Mistral(api_key=api_key)

    mmodel = "mistral-tiny"  # Free model
    #mmodel = "mistral-small"  # Free model
    print(f"\n\nCalling: {mmodel} \n\n")
    answer = "Nothing"
    # Call the API
    while True:
        try:
            response = client.chat.complete(
                model=mmodel,  # Model gratuït
#                model="mistral-small",
                messages=[
#                    	{"role": "user", "content": "Hola, com estàs?"}
                    	{"role": "user", "content": prompt}
                ]
            )
            # Show answer
            answer = response.choices[0].message.content
            print(f"\n\nAnswer is {answer}")
            # print(response.headers)
            # Show Tokens information
            print("\n--- Tokens information ---")
            print(f"Tokens used (input): {response.usage.prompt_tokens}")
            print(f"Tokens used (output): {response.usage.completion_tokens}")
            print(f"Tokens (totals): {response.usage.total_tokens}")

            # Show the current limit (from the headers)
#            print("\n--- Current limits ---")
#            for key, value in response.headers.items():
#                if "ratelimit" in key.lower() or "usage" in key.lower():
#                    print(f"{key}: {value}")

#            usage = client.usage.list()
#            print(usage)    
            break

        
#        except RateLimitError as e:
#            print(f"Quota Error : {e}. Wait 60 seconds...")
#            time.sleep(60)  # Wait 1 minute
        except Exception as e:
            print(f"Unexpected Error: {e}")
            break
        
    return answer
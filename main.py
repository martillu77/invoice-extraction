import pdf_to_text
from pdf_to_text import pdf_to_text
#print(f"Module location: {pdf_to_text.__file__}")

from mistralAI_gpt import handle_invoice

import validation
from validation import validate_totals, validate_invoice, save_bad_case

import json_utils
from json_utils import parse_llm_json

import json


pdfpath = "invoices_ex/invoice1.pdf"  # path to invoice's PDF
text = pdf_to_text(pdfpath)

#print(text)

raw = handle_invoice(text)       # answer (string) coming from the LLM



if not raw == "Nothing":
    answer_dict = {}
    try:
        raw_str = raw.split("```json")[1].split("```")[0].strip()
    except json.JSONDecodeError as e:
        print(f"JSON Decode Error: {e}")


    #print(f"\n\n\n Answer was: \n\n {raw_str}\n\n")
    answer_str, parse_warnings = parse_llm_json(raw_str)
    answer_dict = json.loads(answer_str)

    #print(f"\n\n\n Answer was: \n\n {answer_str}\n\n")

    #print(answer_dict)
    #print("\n\n")
    validation_results = validate_totals(answer_dict)
    issues, validate_warnings = validate_invoice(answer_dict)

    warnings = parse_warnings + validate_warnings

    #print(issues)
    #print(warnings)
    if issues == []:
        print("\n\nNo issues found in any item :-)")
    else:
        print("\n\nSome issues found:")
        for issue in issues:
            print(f"--> Issue: {issue}")
            
        path = save_bad_case(raw, answer_dict, issues)
        print(f"Saved bad case to {path}")

#    if validation_results["ok"] != True:
#        print(f"\nTotal may not be correct. Possible difference between items sum and total is {validation_results['diff']}")
    if not validation_results["ok"]:
        warnings.append(f"total mismatch (within tolerance?): items_sum={validation_results['items_sum']}, total={validation_results['total']}, diff={validation_results['diff']}"
    )
        
    if warnings == []:
        print("\nNo warnings found in any item :-)")
    else:
        print("\nSome warnings found:")
        for warning in warnings:
            print(f"--> Warning: {warning}")
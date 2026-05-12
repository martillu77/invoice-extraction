from datetime import datetime
from typing import Any, Dict, List, Tuple

import os
import json
from datetime import datetime



def validate_totals(answer, tolerance=0.05):
    """
    Validate that the total is correct (within a certain tolerance) given the items. Return a dict with the results.
        - answer: dict with the parsed answer from the LLM
        - tolerance: tolerance for the total mismatch (relative to items sum)
    The function checks if the total is correct given the items, allowing for a certain tolerance.
    It returns a dict (see return statement below)
      """
    items_sum = sum(
        (it.get("line_total") or 0.0) for it in answer.get("items", [])
    )
    total = answer.get("total", 0.0)

    print(f"Items sum {items_sum}, total {total} ")

    diff = items_sum - total
    ok = abs(diff) <= tolerance
    return {
        "ok": ok,
        "items_sum": items_sum,
        "total": total,
        "diff": diff
    }

def validate_invoice(answer, tol=0.05):
    """
    Make some checks on the parsed answer. Return a list of issues and warnings found.
    Issues are more severe problems that likely indicate a parsing error, while warnings are less severe and may indicate potential problems or things to check.
    """
    
    required_fields = ["company", "date", "total", "invoice_currency", "items"]
    issues = []
    warnings = []

    # Valdate mandatory fields in the header
    for field in required_fields:
        if field not in answer:
            issues.append(f"Missing mandatory field in header: {field}")
        elif answer[field] == None:
            issues.append(f"Mandatory field is null: {field}")
        elif isinstance(answer[field], str) and answer[field].strip() == "":
            issues.append(f"Mandatory field is empty: {field}")


    # If there are missing mandatory fileds in the header stop
    if issues:
        print("There are issues in the header, skipping further validation:")
        return issues, warnings
    
    # Validate data types in answer header:
    # 1- Company and date should be strings
    if not isinstance(answer["company"], str):
        issues.append(f"Company name {answer['company']} should be a string but it is {type(answer['company']).__name__}")
    if isinstance(answer["company"], str):
        if len(answer["company"].strip()) < 3:
            warnings.append(f"Short company name: {answer['company']}. Please, check it is correct.")

    # 2- Date (string and format YYYY-MM-DD)
    if not isinstance(answer["date"], str):
        issues.append(f"'date' must be string, however it is {type(answer['date']).__name__}")
    else:
        # Validate format YYYY-MM-DD
        try:
            datetime.strptime(answer["date"], "%Y-%m-%d")
        except ValueError:
            issues.append(f"'date' must be in YYYY-MM-DD format (value: '{answer['date']}')")

    # 3- Total should be a number
    if not isinstance(answer["total"], (int, float)):
        issues.append(f"'total' must be a number, however it is {type(answer['total']).__name__}")
    elif answer["total"] < 0:
        issues.append(f"'total' should not be negative, value: {answer['total']}")


    # 4- Currency (ISO 4217 - 3 letters)
    if not isinstance(answer["invoice_currency"], str):
        issues.append(f"'invoice_currency' must be a string, however it is {type(answer['invoice_currency']).__name__}")
    elif len(answer["invoice_currency"]) != 3 or not answer["invoice_currency"].isalpha():
        issues.append(f"'invoice_currency' must be in ISO 4217 format (3 letters), value: '{answer['invoice_currency']}'")
    elif not answer["invoice_currency"].isupper():
        issues.append(f"'invoice_currency' must be in uppercase, value: '{answer['invoice_currency']}'")





    # 5- items
    if not isinstance(answer["items"], list):
        issues.append(f"'items' must be a list, however it is {type(answer['items']).__name__}")


    if len(answer.get("items", [])) > 50:
        warnings.append("There are many items (possible parsing issue). Please, check there are actually more than 50 items in the invoice.")

    for i, it in enumerate(answer.get("items", [])):
        name = it.get("name")
        quantity = it.get("quantity")
        unit_price = it.get("unit_price")
        line_total = it.get("line_total")
        currency = it.get("currency")

        # Mandatory fields in items: name, quantity, unit_price and line_total
        if name is None:
            issues.append(f"missing name in item {i+1}")
        elif not isinstance(name, str) or name.strip() == "":
            issues.append(f"'name' must be a non-empty string in item {i+1}")
        elif isinstance(name, str):
            if len(name.strip()) < 3:
                warnings.append(f"Short name for item {i+1}. Please, check item: {name}.")

        if quantity is None:
            issues.append(f"missing quantity in item {i+1}")
        elif not isinstance(quantity, (int, float)):
            issues.append(f"'quantity' must be a number in item {i+1}, however it is {type(quantity).__name__}")
        elif quantity <= 0:
            issues.append(f"'quantity' should be a positive number in item {i+1} ({name}), value: {quantity}")
        elif isinstance(quantity, float) and not quantity.is_integer():
            warnings.append(f"non-integer quantity in item {i+1}: {name} quantity: {quantity}")

        if unit_price is None:
            issues.append(f"missing unit_price in item {i+1}")
        elif isinstance(unit_price, float):
            if round(unit_price, 2) != unit_price:
                warnings.append(f"unit_price has more than 2 decimals in item {i+1} (likely computed)")
        if quantity not in (None, 1) and unit_price is not None:
            if abs(line_total - unit_price) < 1e-6:
                warnings.append(f"line_total equals unit_price but quantity != 1 in item {i+1}: {name}")


        if line_total is None:
            issues.append(f"missing line_total in item {i+1}")
        elif not isinstance(line_total, (int, float)):
            issues.append(f"'line_total' must be a number in item {i+1}, however it is {type(line_total).__name__}")
        elif line_total < 0:
            issues.append(f"'line_total' should not be negative in item {i+1}, value: {line_total}")

        #continue
        if currency is not None and currency != answer.get("invoice_currency"):
            warnings.append(f"attention: item {i+1} has currency '{currency}' different than invoice currency '{answer['invoice_currency']}'")

        if quantity is not None and unit_price is not None:
        # If we have quantity and unit_price, we can make an estimate
            estimation = quantity * unit_price
            # only soft check (there might be VAT)
            if estimation > 0 and abs(line_total - estimation) / estimation > 0.5:
                issues.append(f"suspicious mismatch: estimation={estimation}, line_total={line_total}")

    #print(issues)
    #print(warnings)

    return issues, warnings


def save_bad_case(raw, parsed, issues, folder="bad_cases"):
    os.makedirs(folder, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"{folder}/case_{timestamp}.json"

    data = {
        "timestamp": timestamp,
        "raw_input": raw,
        "parsed_output": parsed,
        "issues": issues
    }

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return filename
import re
import json

def fix_commas_in_numbers(text_str):
    """
    Convert numbers to JSON format.
    1,791 -> 1791
    1,791,30 -> 1791.30
    1.791,30 -> 1791.30 (also included)
    """

    warnings = []

    # Find all parts with commas
    def convert(match):
        num = match.group(0)
        # If it has two or more commas, the last one is decimal
        if num.count(',') >= 2:
            # "1,791,30" -> split at the last comma
            parts = num.rsplit(',', 1)
            result = f"{parts[0].replace(',', '')}.{parts[1]}"
            warnings.append(f"{num} has too many commas. Please, check the result ({result}) is correct.")
            # Remove commas to the left and convert to float
            return result
        elif num.count(',') == 1:
            # It could be "1,791" (thousand) or "1791,30" (decimal)
            # If, after coma there are 1-2 digits, it's decimal
            before, after = num.split(',')
            if len(after) <= 2 and before.replace(',', '').isdigit():
                # It's decimal
                result = f"{before.replace(',', '')}.{after}"
                warnings.append(f"{num} has a comma. Please, check the result ({result}) is correct.")
                return result
            else:
                # Thousands:
                result = before + after
                warnings.append(f"{num} has a comma. Please, check the result ({result}) is correct.")
                return result   
                
        return num
    
    # Pattern: numbers with commas (outside strings)
    pattern = r'\d+(?:,\d+)+'
    return re.sub(pattern, convert, text_str), warnings


def fix_leading_zero_numbers(text):
    """
    Replace things like : 04242026 → : "04242026"
    """
    #
    text = re.sub(r':\s*0(\d+)', r': "0\1"', text)
    return text

def normalize_text(text):
    # Normalize date
    date = text.get("date")

    if isinstance(date, int):
        # convert to string
        date_str = str(date)

        # try to interpret formats like MMDDYYYY
        if len(date_str) == 8:
            mm = date_str[:2]
            dd = date_str[2:4]
            yyyy = date_str[4:]
            text["date"] = f"{yyyy}-{mm}-{dd}"
        else:
            text["date"] = date_str



    return text


def parse_llm_json(text_str):
    text_str = fix_leading_zero_numbers(text_str)
    text_str, warnings = fix_commas_in_numbers(text_str)
    #print(text)

    text_dict = json.loads(text_str)
    #print(text_dict)

    answer = normalize_text(text_dict)
    #print(answer)

    answer_str = json.dumps(answer, indent=2, ensure_ascii=False)

    return answer_str, warnings
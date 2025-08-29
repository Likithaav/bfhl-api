from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Any
import re
import uvicorn

app = FastAPI(title="BFHL API", version="1.0.0")

# ----- Customize these with your details -----
DEFAULT_FULL_NAME_LOWER = "john_doe"        # must be lowercase with underscore
DEFAULT_DOB_DDMMYYYY   = "17091999"         # ddmmyyyy
DEFAULT_EMAIL          = "john@xyz.com"
DEFAULT_ROLL           = "ABCD123"
# --------------------------------------------

DIGITS_RE = re.compile(r"^-?\d+$")
LETTER_RE = re.compile(r"[A-Za-z]+")

class BFHLRequest(BaseModel):
    data: List[Any] = Field(..., description="Array of strings (mixed)")

class BFHLResponse(BaseModel):
    is_success: bool
    user_id: str
    email: str
    roll_number: str
    odd_numbers: List[str]
    even_numbers: List[str]
    alphabets: List[str]
    special_characters: List[str]
    sum: str
    concat_string: str

def is_pure_number(s: str) -> bool:
    return bool(DIGITS_RE.fullmatch(s))

def is_pure_alpha(s: str) -> bool:
    return s.isalpha()

def alternating_caps(s: str) -> str:
    """
    Given a string s, return alternating caps starting Upper, then lower...
    Example: 'eoddcbaa' -> 'EoDdCbAa'
    """
    out = []
    upper = True
    for ch in s:
        if upper:
            out.append(ch.upper())
        else:
            out.append(ch.lower())
        upper = not upper
    return "".join(out)

def extract_letters_in_order(arr: List[str]) -> str:
    """
    Take every element, pull out only alphabetical characters (if any),
    concatenate them in the same order as input, preserving per-item order.
    """
    letters = []
    for item in arr:
        # ensure string
        s = str(item)
        for ch in s:
            if ch.isalpha():
                letters.append(ch)
    return "".join(letters)

@app.post("/bfhl", response_model=BFHLResponse)
def bfhl_endpoint(payload: BFHLRequest):
    try:
        # normalize to list of strings
        raw_items = [str(x) for x in payload.data]

        # numeric classification (strings only)
        nums = [x for x in raw_items if is_pure_number(x)]
        # even/odd lists (as strings)
        even_numbers = [n for n in nums if int(n) % 2 == 0]
        odd_numbers = [n for n in nums if int(n) % 2 != 0]

        # alphabets: items that are purely letters -> uppercase
        alphabets = [x.upper() for x in raw_items if is_pure_alpha(x)]

        # specials: not purely digits and not purely letters
        special_characters = [x for x in raw_items if not is_pure_number(x) and not is_pure_alpha(x)]

        # sum (string)
        total_sum = str(sum(int(n) for n in nums)) if nums else "0"

        # concat_string logic:
        # 1) extract all letters from every element, in order
        # 2) reverse
        # 3) alternating caps (start Upper)
        letters = extract_letters_in_order(raw_items)
        reversed_letters = letters[::-1]
        concat_str = alternating_caps(reversed_letters)

        # identity fields
        user_id = f"{DEFAULT_FULL_NAME_LOWER}_{DEFAULT_DOB_DDMMYYYY}"
        email = DEFAULT_EMAIL
        roll_number = DEFAULT_ROLL

        response = {
            "is_success": True,
            "user_id": user_id,
            "email": email,
            "roll_number": roll_number,
            "odd_numbers": odd_numbers,
            "even_numbers": even_numbers,
            "alphabets": alphabets,
            "special_characters": special_characters,
            "sum": total_sum,
            "concat_string": concat_str
        }
        return response

    except Exception as e:
        # Graceful error handling
        raise HTTPException(status_code=400, detail=f"Invalid payload: {e}")

if __name__ == "__main__":
    # Local dev run
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

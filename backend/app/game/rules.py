import re
import secrets

def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", str(text))).strip()

MAX_QUESTIONS = 20
HINT_AFTER = 10
MAX_LINE = 200

SECRETS = [
    {
        "id": "elephant",
        "name": "elephant",
        "aliases": ["elephants"],
        "category": "animal",
        "facts": [
            "It is an animal",
            "It is very big",
            "It has a trunk",
            "It has four legs",
            "It is grey",
            "It lives on land",
            "It eats plants",
            "It lives in Africa or Asia",
            "It has big ears"
        ]
    },
    {
        "id": "penguin",
        "name": "penguin",
        "aliases": ["penguins"],
        "category": "animal",
        "facts": [
            "It is an animal",
            "It is a bird",
            "It cannot fly",
            "It has two wings",
            "It has two legs",
            "It has black and white feathers",
            "It can swim",
            "It lives in cold regions",
            "It eats fish"
        ]
    },
    {
        "id": "pizza",
        "name": "pizza",
        "aliases": ["pizzas"],
        "category": "food",
        "facts": [
            "It is a type of food",
            "It is usually round",
            "It is often eaten hot",
            "It has a bread base",
            "It can have cheese",
            "It can have tomato sauce",
            "It can have different toppings",
            "It is usually cut into slices",
            "It is popular in Italy"
        ]
    },
    {
        "id": "banana",
        "name": "banana",
        "aliases": ["bananas"],
        "category": "food",
        "facts": [
            "It is a type of fruit",
            "It is usually yellow",
            "It has a curved shape",
            "It has soft flesh",
            "It has a peel",
            "It grows on plants",
            "It contains potassium",
            "It can be eaten raw",
            "It is naturally sweet"
        ]
    },
    {
        "id": "bicycle",
        "name": "bicycle",
        "aliases": ["bicycles", "bike", "bikes"],
        "category": "object",
        "facts": [
            "It is a means of transport",
            "It has two wheels",
            "It has handlebars",
            "It has a seat",
            "It uses pedals",
            "It does not need fuel",
            "It can be used for exercise",
            "It usually travels on roads",
            "It can be used by one person"
        ]
    },
    {
        "id": "guitar",
        "name": "guitar",
        "aliases": ["guitars"],
        "category": "object",
        "facts": [
            "It is a musical instrument",
            "It has strings",
            "It can produce different sounds",
            "It is played using fingers or a pick",
            "It can be made of wood",
            "It usually has six strings",
            "It can be acoustic or electric",
            "It is used in many music genres",
            "It has a neck and a body"
        ]
    },
    {
        "id": "umbrella",
        "name": "umbrella",
        "aliases": ["umbrellas"],
        "category": "object",
        "facts": [
            "It is a useful object",
            "It protects people from rain",
            "It can protect people from sunlight",
            "It has a handle",
            "It has a folding frame",
            "It is usually waterproof",
            "It can be opened and closed",
            "It can be carried by hand",
            "It comes in different colours"
        ]
    },
    {
        "id": "pyramid",
        "name": "pyramid",
        "aliases": ["pyramids"],
        "category": "place",
        "facts": [
            "It is a historical structure",
            "It has a triangular shape on its sides",
            "It has a square base in many examples",
            "It can be made of stone",
            "It is associated with ancient Egypt",
            "It was built thousands of years ago",
            "It can contain chambers",
            "It is a famous tourist attraction",
            "It was used as a tomb for some ancient Egyptian kings"
        ]
    },
    {
        "id": "moon",
        "name": "moon",
        "aliases": ["earth's moon"],
        "category": "place",
        "facts": [
            "It is a natural object in space",
            "It orbits the Earth",
            "It is visible at night",
            "It reflects sunlight",
            "It has craters",
            "It has no breathable atmosphere",
            "It has lower gravity than Earth",
            "It has different phases",
            "Humans have walked on its surface"
        ]
    },
    {
        "id": "telescope",
        "name": "telescope",
        "aliases": ["telescopes"],
        "category": "object",
        "facts": [
            "It is a scientific instrument",
            "It helps people see distant objects",
            "It can be used to observe stars",
            "It can be used to observe planets",
            "It can use lenses or mirrors",
            "It is used by astronomers",
            "It can be placed on a tripod",
            "It makes distant objects appear closer",
            "It is used to study space"
        ]
    }
]

BY_ID = {item["id"]: item for item in SECRETS}

class BadMove(Exception):
    pass

def pick_secret():
    return secrets.choice(SECRETS)["id"]

def clean_line(text:str):
    text = clean_text(text)
    if not 2 <= len(text) <= MAX_LINE:
        raise BadMove(f"Type between 2 and {MAX_LINE} characters.")
    return text

def normal(text:str):
    text = " ".join(re.findall(r"[a-z]+", text.lower()))
    return re.sub(r"^(a|an|the) ", "", text)

def is_correct(secret_id:str, guess:str):
    secret = BY_ID[secret_id]
    return normal(guess) in {normal(name) for name in [secret["name"], *secret["aliases"]]}

def mention_secret(secret_id:str, text:str):
    secret = BY_ID[secret_id]
    lowered = text.lower()
    return any(re.search(rf"\b{re.escape(name.lower())}\b", lowered) for name in [secret["name"], *secret["aliases"]])

def fallback_hint(secret_id:str):
    return BY_ID [secret_id]["facts"][3].capitalize() + "."

def practice_answer(secret_id: str, question: str) -> str:
    ignored = {"is", "it", "a", "an", "the", "does", "do", "have", "has", "are", "was", "were", "can", "could", "will", "would", "of", "on", "in", "to", "and", "or", "its", "this", "that", "there", "they", "he", "she", "we", "you", "i", "be", "from", "with", "for", "as", "at", "by", "not"}
    words = set(re.findall(r"[a-z]+", question.lower())) - ignored
    facts = " ".join(BY_ID[secret_id]["facts"]).lower()
    fact_words = set(re.findall(r"[a-z]+", facts)) - ignored
    return "yes" if words & fact_words else "no"

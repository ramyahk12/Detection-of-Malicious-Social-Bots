import re
import os
import joblib
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

STOPWORDS = set(stopwords.words('english'))
ps = PorterStemmer()

def basic_clean(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+|https\S+", "", text)
    text = re.sub(r"@\w+|#\w+", "", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    words = [ps.stem(w) for w in text.split() if w not in STOPWORDS]
    return " ".join(words)

def save_model(model, vect):
    os.makedirs("models", exist_ok=True)
    joblib.dump(model, "models/model.pkl")
    joblib.dump(vect, "models/vectorizer.pkl")

def load_model():
    try:
        model = joblib.load("models/model.pkl")
        vect = joblib.load("models/vectorizer.pkl")
        return model, vect
    except:
        return None, None

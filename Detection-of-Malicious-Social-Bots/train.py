import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib
import os

DATA_PATH = "data/mal.csv"
MODEL_DIR = "models"

# ✅ Create model directory if missing
os.makedirs(MODEL_DIR, exist_ok=True)

def load_data():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"❌ Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    # ✅ Auto-detect text column
    text_columns = ["tweet", "text", "content", "message", "tweets", "Tweet"]

    detected_col = None
    for col in text_columns:
        if col in df.columns:
            detected_col = col
            break

    if detected_col is None:
        raise ValueError(
            f"❌ No text column found. Available columns: {list(df.columns)}\n"
            f"Expected one of: {text_columns}"
        )

    print(f"✅ Detected text column: {detected_col}")

    # ✅ Auto-detect label column
    label_columns = ["label", "class", "target", "is_bot", "bot"]

    detected_label = None
    for col in label_columns:
        if col in df.columns:
            detected_label = col
            break

    if detected_label is None:
        raise ValueError(
            f"❌ No label column found. Available columns: {list(df.columns)}\n"
            f"Expected one of: {label_columns}"
        )

    print(f"✅ Detected label column: {detected_label}")

    return df, detected_col, detected_label


def train_and_save():
    df, text_col, label_col = load_data()

    X = df[text_col].astype(str)
    y = df[label_col]

    print("✅ Training model...")

    vectorizer = TfidfVectorizer(stop_words="english")
    X_vec = vectorizer.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(
        X_vec, y, test_size=0.2, random_state=42
    )

    model = LogisticRegression(max_iter=2000)
    model.fit(X_train, y_train)

    accuracy = model.score(X_test, y_test)
    print(f"✅ Accuracy: {accuracy:.4f}")

    joblib.dump(model, f"{MODEL_DIR}/model.pkl")
    joblib.dump(vectorizer, f"{MODEL_DIR}/vectorizer.pkl")

    print("✅ Model and vectorizer saved successfully!")


if __name__ == "__main__":
    train_and_save()

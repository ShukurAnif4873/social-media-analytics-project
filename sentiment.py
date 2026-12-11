import re
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

NEGATIVE_WORDS = {
    "sad", "sadness", "depressed", "depression", "hate", "hatred",
    "angry", "anger", "lonely", "hopeless", "worthless", "fear",
    "anxiety", "anxious", "stress", "stressed", "miserable", "cry",
    "crying", "pain", "suffering", "grief", "terrible", "awful",
    "disappointed", "disappointment", "failure", "broken", "hurt",
    "upset", "worried", "panic", "suicidal"
}
POSITIVE_WORDS = {
    "happy", "happiness", "love", "great", "excellent", "good",
    "joy", "joyful", "wonderful", "amazing", "excited", "hopeful",
    "peaceful", "grateful", "success", "awesome"
}
STOPWORDS = {"this","that","with","from","have","your","they","them","then",
             "when","what","where","which","will","would","could","should",
             "there","their","about","because","into","just","been","were",
             "was","are","the","and","for"}
analyzer = SentimentIntensityAnalyzer()

def analyze_text(text: str):
    tokens = re.findall(r"[A-Za-z']+", text.lower())
    negative_words = sorted(set(tokens) & NEGATIVE_WORDS)
    positive_words = sorted(set(tokens) & POSITIVE_WORDS)
    vader = analyzer.polarity_scores(text)
    compound = vader["compound"]
    if negative_words and compound > -0.05:
        compound = min(compound, -0.25)
    elif positive_words and not negative_words and compound < 0.05:
        compound = max(compound, 0.25)
    label = "NEGATIVE" if compound <= -0.05 else (
        "POSITIVE" if compound >= 0.05 else "NEUTRAL")
    keywords = sorted({w for w in tokens if len(w) > 3 and w not in STOPWORDS})
    return {"compound": round(float(compound), 4),
            "pos": round(float(vader["pos"]), 4),
            "neg": round(float(vader["neg"]), 4),
            "neu": round(float(vader["neu"]), 4),
            "sentiment": label, "negative_words": negative_words,
            "positive_words": positive_words, "keywords": keywords}

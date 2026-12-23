import os
import re
import math
import torch
from collections import Counter
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification


class TextAIDetector:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model_path = r"D:\AI_Deepfake_Detection\backend\trained_models\text_model"

        if not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Trained text model not found at: {self.model_path}"
            )

        self.tokenizer = DistilBertTokenizerFast.from_pretrained(self.model_path)
        self.model = DistilBertForSequenceClassification.from_pretrained(
            self.model_path
        )

        self.model = self.model.to(self.device)
        self.model.eval()

    def _safe_split_sentences(self, text: str):
        parts = re.split(r"[.!?]+", text)
        return [p.strip() for p in parts if p.strip()]

    def _safe_split_words(self, text: str):
        return re.findall(r"\b[\w'-]+\b", text.lower())

    def _rule_based_ai_score(self, text: str) -> float:
        words = self._safe_split_words(text)
        sentences = self._safe_split_sentences(text)

        if not words:
            return 0.5

        word_count = len(words)
        sentence_count = max(len(sentences), 1)

        avg_word_len = sum(len(w) for w in words) / word_count
        avg_sentence_len = word_count / sentence_count

        unique_ratio = len(set(words)) / word_count

        counts = Counter(words)
        repeated_ratio = sum(c for c in counts.values() if c > 1) / word_count

        sentence_lengths = [
            len(self._safe_split_words(s)) for s in sentences if s.strip()
        ]
        if len(sentence_lengths) > 1:
            mean_len = sum(sentence_lengths) / len(sentence_lengths)
            variance = sum((x - mean_len) ** 2 for x in sentence_lengths) / len(
                sentence_lengths
            )
            std_sentence_len = math.sqrt(variance)
        else:
            std_sentence_len = 0.0

        punctuation_count = len(re.findall(r"[,:;]", text))
        punctuation_ratio = punctuation_count / max(len(text), 1)

        formal_phrases = [
            "in conclusion",
            "moreover",
            "furthermore",
            "as a result",
            "in addition",
            "it is important to note",
            "across industries",
            "modern society",
            "human progress",
            "rapid advancement",
            "transforming the world",
        ]
        formal_hits = sum(1 for p in formal_phrases if p in text.lower())

        score = 0.0

        if repeated_ratio > 0.45:
            score -= 0.15

        if unique_ratio < 0.45:
            score -= 0.10

        if std_sentence_len < 4 and sentence_count >= 3:
            score += 0.12

        if avg_word_len > 4.7:
            score += 0.08

        if 12 <= avg_sentence_len <= 24:
            score += 0.08

        score += min(formal_hits * 0.06, 0.18)

        if punctuation_ratio > 0.015:
            score += 0.04

        if word_count < 25:
            score -= 0.12

        final_score = 0.5 + score
        final_score = max(0.0, min(final_score, 1.0))
        return final_score

    def predict(self, text: str):
        if not text or not text.strip():
            return "HUMAN", 0.0

        cleaned_text = text.strip()

        inputs = self.tokenizer(
            cleaned_text,
            truncation=True,
            padding="max_length",
            max_length=128,
            return_tensors="pt",
        )

        inputs = {key: value.to(self.device) for key, value in inputs.items()}

        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.softmax(outputs.logits, dim=1)[0]

        human_prob = probs[0].item()
        ai_prob = probs[1].item()

        model_ai_score = ai_prob
        rule_ai_score = self._rule_based_ai_score(cleaned_text)

        final_ai_score = (0.75 * model_ai_score) + (0.25 * rule_ai_score)
        final_human_score = 1.0 - final_ai_score

        if final_ai_score >= 0.82:
            prediction = "AI_GENERATED"
            confidence = final_ai_score * 100
        elif final_human_score >= 0.82:
            prediction = "HUMAN"
            confidence = final_human_score * 100
        else:
            prediction = "UNCERTAIN"
            confidence = max(final_ai_score, final_human_score) * 100

        return prediction, round(confidence, 2)

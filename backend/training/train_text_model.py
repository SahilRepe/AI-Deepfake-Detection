import os
import pandas as pd
import torch
from sklearn.model_selection import train_test_split
from datasets import Dataset
from transformers import (
    DistilBertTokenizerFast,
    DistilBertForSequenceClassification,
    Trainer,
    TrainingArguments,
)

csv_path = r"D:\AI_Deepfake_Detection\datasets\AI_Human.csv"
save_dir = r"D:\AI_Deepfake_Detection\backend\trained_models\text_model"

os.makedirs(save_dir, exist_ok=True)

print("Loading dataset...")
df = pd.read_csv(csv_path)

# फक्त लागणारे columns
df = df[["text", "generated"]].dropna()

# text clean
df["text"] = df["text"].astype(str).str.strip()
df = df[df["text"] != ""]

# label column rename
df = df.rename(columns={"generated": "label"})
df["label"] = df["label"].astype(int)

# खूप छोटे / noisy texts काढून टाक
df = df[df["text"].str.len() >= 30]
df = df[df["text"].str.split().str.len() >= 8]

# balanced sample
human_df = df[df["label"] == 0]
ai_df = df[df["label"] == 1]

sample_per_class = 30000  # 30k human + 30k ai = 60k total

if len(human_df) > sample_per_class:
    human_df = human_df.sample(n=sample_per_class, random_state=42)

if len(ai_df) > sample_per_class:
    ai_df = ai_df.sample(n=sample_per_class, random_state=42)

df = pd.concat([human_df, ai_df]).sample(frac=1, random_state=42).reset_index(drop=True)

print("Final dataset size:", len(df))
print("Human samples:", len(df[df["label"] == 0]))
print("AI samples:", len(df[df["label"] == 1]))
print(df.head())

train_df, val_df = train_test_split(
    df, test_size=0.2, random_state=42, stratify=df["label"]
)

print("Train rows:", len(train_df))
print("Validation rows:", len(val_df))

train_dataset = Dataset.from_pandas(train_df.reset_index(drop=True))
val_dataset = Dataset.from_pandas(val_df.reset_index(drop=True))

tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")


def tokenize_function(example):
    return tokenizer(
        example["text"],
        truncation=True,
        padding="max_length",
        max_length=128,
    )


print("Tokenizing dataset...")
train_dataset = train_dataset.map(tokenize_function, batched=True)
val_dataset = val_dataset.map(tokenize_function, batched=True)

train_dataset = train_dataset.remove_columns(["text"])
val_dataset = val_dataset.remove_columns(["text"])

train_dataset.set_format("torch")
val_dataset.set_format("torch")

model = DistilBertForSequenceClassification.from_pretrained(
    "distilbert-base-uncased", num_labels=2
)

device = "cuda" if torch.cuda.is_available() else "cpu"
print("Using device:", device)

training_args = TrainingArguments(
    output_dir=save_dir,
    eval_strategy="epoch",
    save_strategy="epoch",
    learning_rate=2e-5,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    num_train_epochs=3,
    weight_decay=0.01,
    logging_steps=100,
    load_best_model_at_end=True,
    save_total_limit=1,
    report_to="none",
)


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    predictions = logits.argmax(axis=-1)
    accuracy = (predictions == labels).mean()
    return {"accuracy": accuracy}


trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    compute_metrics=compute_metrics,
)

print("Starting text model training...")
trainer.train()

print("Saving model...")
trainer.save_model(save_dir)
tokenizer.save_pretrained(save_dir)

print("Text model training completed.")
print("Saved to:", save_dir)

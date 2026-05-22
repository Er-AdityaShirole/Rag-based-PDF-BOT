import os
from typing import List

import openai
import requests
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from app.config import Settings

settings = Settings()

LOCAL_MODEL = "google/flan-t5-small"


def build_prompt(query: str, chunks: List[str]) -> str:
    context = "\n\n".join(f"Excerpt {index + 1}: {chunk}" for index, chunk in enumerate(chunks))
    return (
        "Use the following document excerpts to answer the question. "
        "If the answer is not contained in the context, say that the answer is not available.\n\n"
        f"{context}\n\nQuestion: {query}\nAnswer:"
    )


def openai_answer(prompt: str) -> str:
    openai.api_key = settings.OPENAI_API_KEY
    completion = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=256,
    )
    return completion.choices[0].message.content.strip()


def huggingface_inference(prompt: str) -> str:
    if not settings.HUGGINGFACE_API_TOKEN:
        raise RuntimeError("Hugging Face token is required for inference.")
    url = "https://router.huggingface.co/hf-inference/models/google/flan-t5-small"
    headers = {"Authorization": f"Bearer {settings.HUGGINGFACE_API_TOKEN}"}
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 256,
            "temperature": 0.2,
            "return_full_text": False,
        },
    }
    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    output = response.json()
    if isinstance(output, list) and output:
        return output[0].get("generated_text", "").strip()
    return str(output).strip()


def local_flan_answer(prompt: str) -> str:
    tokenizer = AutoTokenizer.from_pretrained(LOCAL_MODEL)
    model = AutoModelForSeq2SeqLM.from_pretrained(LOCAL_MODEL)
    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_length=256, do_sample=False)
    return tokenizer.decode(outputs[0], skip_special_tokens=True).strip()


def generate_answer(query: str, chunks: List[str]) -> str:
    prompt = build_prompt(query, chunks)
    provider = settings.LLM_PROVIDER.lower()
    if provider == "openai" and settings.OPENAI_API_KEY:
        return openai_answer(prompt)
    if provider == "huggingface" and settings.HUGGINGFACE_API_TOKEN:
        return huggingface_inference(prompt)
    return local_flan_answer(prompt)

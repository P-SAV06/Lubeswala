import os
from google import genai
from google.genai import types
import numpy as np
import json

# Fallback AI setup
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    # Dummy fallback if no key is present during local dev
    class DummyClient:
        class models:
            def generate_content(self, model, contents, config=None):
                class Resp:
                    text = '{"seo_title": "Generated Title", "meta_description": "Meta", "product_description": "Desc"}'
                return Resp()
            def embed_content(self, model, contents):
                class EmbedResp:
                    embeddings = [type('obj', (object,), {'values': [0.1]*768})]
                return EmbedResp()
    client = DummyClient()
else:
    client = genai.Client(api_key=api_key)


def get_embedding(text: str) -> list[float]:
    response = client.models.embed_content(
        model='text-embedding-004',
        contents=text,
    )
    return response.embeddings[0].values

def generate_seo_content(title, brand, category_name, pack_size):
    prompt = f"""
    You are an expert industrial SEO copywriter.
    Generate a JSON object with strictly these keys: "seo_title", "meta_description", "product_description".
    Product: {title}
    Brand: {brand}
    Category: {category_name}
    Size: {pack_size}
    
    Make the description industrial, B2B-focused, emphasizing performance, engineering precision, and reliability. No playful language.
    """
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        ),
    )
    return json.loads(response.text)

def cosine_similarity(vec1, vec2):
    v1 = np.array(vec1)
    v2 = np.array(vec2)
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

def get_similar_products(product, all_products, top_n=4):
    """
    Local fallback for recommendation engine using numpy cosine similarity.
    Replaces pgvector.
    """
    if not product.embedding:
        return []
        
    scores = []
    for p in all_products:
        if p.id != product.id and p.embedding:
            score = cosine_similarity(product.embedding, p.embedding)
            scores.append((score, p))
            
    # Sort by descending score
    scores.sort(key=lambda x: x[0], reverse=True)
    return [p for score, p in scores[:top_n]]

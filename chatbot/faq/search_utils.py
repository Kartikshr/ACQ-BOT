# chatbot/search_utils.py
import numpy as np
from sentence_transformers import SentenceTransformer, util
from faq.models import FAQ

# Load the model once when the server starts so it stays in memory
# This model is fast, accurate, and optimized for customer support QA matching
model = SentenceTransformer('all-MiniLM-L6-v2')

def find_best_faq_match(user_query):
    """
    Compares the user's input string against all FAQ questions in the database
    and returns the best matching FAQ dictionary along with its confidence score.
    """
    # 1. Fetch all 200 questions from your database
    faqs = list(FAQ.objects.all())
    
    if not faqs:
        return {"id": None, "question": "", "answer": "", "confidence_score": 0.0}

    db_questions = [faq.question for faq in faqs]

    # 2. Convert the user query and your database questions into vector embeddings
    query_embedding = model.encode(user_query, convert_to_tensor=True)
    question_embeddings = model.encode(db_questions, convert_to_tensor=True)

    # 3. Compute cosine similarity scores between user query and all questions
    similarity_scores = util.cos_sim(query_embedding, question_embeddings)[0]

    # 4. Find the index of the highest scoring match
    best_match_idx = int(np.argmax(similarity_scores.cpu().numpy()))
    best_score = float(similarity_scores[best_match_idx])

    # 5. Retrieve the actual FAQ object for the best match
    matched_faq = faqs[best_match_idx]

    return {
        "id": matched_faq.id,
        "question": matched_faq.question,
        "answer": matched_faq.answer,
        "confidence_score": best_score
    }
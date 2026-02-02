import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import PyPDF2
import pdfplumber
import logging
from decouple import config
from typing import List, Tuple

logger = logging.getLogger(__name__)

# Try to import OpenAI (optional)
try:
    import openai
    openai.api_key = config('OPENAI_API_KEY', default='')
    OPENAI_AVAILABLE = bool(openai.api_key)
except:
    OPENAI_AVAILABLE = False


def parse_resume(file_path: str) -> str:
    """
    Parse PDF/Word document and extract text
    Supports PDF and DOCX files
    """
    try:
        if file_path.endswith('.pdf'):
            return parse_pdf(file_path)
        elif file_path.endswith(('.doc', '.docx')):
            return parse_docx(file_path)
        else:
            return ""
    except Exception as e:
        logger.error(f"Error parsing resume: {str(e)}")
        return ""


def parse_pdf(file_path: str) -> str:
    """Extract text from PDF file"""
    try:
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        logger.error(f"Error parsing PDF: {str(e)}")
        return ""


def parse_docx(file_path: str) -> str:
    """Extract text from DOCX file"""
    try:
        from docx import Document
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text.strip()
    except Exception as e:
        logger.error(f"Error parsing DOCX: {str(e)}")
        return ""


def generate_embeddings(text: str) -> List[float]:
    """
    Generate embeddings for text using TF-IDF
    This is a lightweight alternative to expensive OpenAI embeddings
    """
    try:
        if not text or len(text.strip()) < 10:
            return []
        
        # Use TF-IDF vectorizer for basic embeddings
        vectorizer = TfidfVectorizer(max_features=100)
        embeddings = vectorizer.fit_transform([text]).toarray()[0].tolist()
        return embeddings
    except Exception as e:
        logger.error(f"Error generating embeddings: {str(e)}")
        return []


def calculate_match_score(resume_text: str, job_description: str) -> float:
    """
    Calculate match score between resume and job using hybrid approach
    Returns score from 0-100
    """
    try:
        if not resume_text or not job_description:
            return 0.0
        
        # Method 1: TF-IDF Similarity (free, fast)
        tfidf_score = calculate_tfidf_similarity(resume_text, job_description)
        
        # Method 2: OpenAI Semantic Similarity (if available)
        semantic_score = 0.0
        if OPENAI_AVAILABLE:
            semantic_score = calculate_semantic_similarity_openai(
                resume_text,
                job_description
            )
        
        # Hybrid score: 60% TF-IDF + 40% Semantic (if available)
        if semantic_score > 0:
            final_score = (tfidf_score * 0.6) + (semantic_score * 0.4)
        else:
            final_score = tfidf_score
        
        return min(100.0, max(0.0, final_score))
    except Exception as e:
        logger.error(f"Error calculating match score: {str(e)}")
        return 0.0


def calculate_tfidf_similarity(text1: str, text2: str) -> float:
    """
    Calculate similarity between two texts using TF-IDF and cosine similarity
    Returns score from 0-100
    """
    try:
        vectorizer = TfidfVectorizer(max_features=200, stop_words='english')
        texts = [text1, text2]
        
        tfidf_matrix = vectorizer.fit_transform(texts)
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        
        # Convert to 0-100 scale
        return similarity * 100
    except Exception as e:
        logger.error(f"Error calculating TF-IDF similarity: {str(e)}")
        return 0.0


def calculate_semantic_similarity_openai(text1: str, text2: str) -> float:
    """
    Calculate semantic similarity using OpenAI embeddings
    Returns score from 0-100
    """
    if not OPENAI_AVAILABLE:
        return 0.0
    
    try:
        # Truncate texts if too long
        max_tokens = 2000
        text1 = text1[:max_tokens]
        text2 = text2[:max_tokens]
        
        # Get embeddings
        emb1_response = openai.Embedding.create(
            input=text1,
            model="text-embedding-ada-002"
        )
        emb1 = emb1_response['data'][0]['embedding']
        
        emb2_response = openai.Embedding.create(
            input=text2,
            model="text-embedding-ada-002"
        )
        emb2 = emb2_response['data'][0]['embedding']
        
        # Calculate cosine similarity
        emb1_np = np.array(emb1)
        emb2_np = np.array(emb2)
        
        similarity = np.dot(emb1_np, emb2_np) / (
            np.linalg.norm(emb1_np) * np.linalg.norm(emb2_np)
        )
        
        # Convert to 0-100 scale
        return max(0, similarity * 100)
    except Exception as e:
        logger.error(f"Error with OpenAI semantic similarity: {str(e)}")
        return 0.0


def extract_keywords(text: str, num_keywords: int = 10) -> List[str]:
    """
    Extract key terms/skills from text using TF-IDF
    """
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        
        vectorizer = TfidfVectorizer(max_features=num_keywords, stop_words='english')
        vectorizer.fit_transform([text])
        
        keywords = vectorizer.get_feature_names_out().tolist()
        return keywords
    except Exception as e:
        logger.error(f"Error extracting keywords: {str(e)}")
        return []


def find_skill_gaps(resume_text: str, job_requirements: str) -> Tuple[List[str], List[str]]:
    """
    Identify required skills present in resume and missing skills
    """
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        
        # Extract skills from both
        resume_skills = extract_keywords(resume_text, num_keywords=20)
        job_skills = extract_keywords(job_requirements, num_keywords=20)
        
        # Find gaps
        resume_skills_set = set(resume_skills)
        job_skills_set = set(job_skills)
        
        matched_skills = list(resume_skills_set.intersection(job_skills_set))
        missing_skills = list(job_skills_set.difference(resume_skills_set))
        
        return matched_skills, missing_skills
    except Exception as e:
        logger.error(f"Error finding skill gaps: {str(e)}")
        return [], []

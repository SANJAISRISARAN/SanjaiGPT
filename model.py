import pandas as pd
import numpy as np

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class SanjaiGPTModel:

    def __init__(self, dataset_path):

        print("Loading SanjaiGPT model...")

        # Load embedding model
        self.encoder = SentenceTransformer(
            "all-MiniLM-L6-v2",
            local_files_only=True
        )

        # Load personal dataset
        self.dataset = pd.read_csv(
            dataset_path
        ).fillna("")

        self.questions = (
            self.dataset["question"].astype(str).tolist()
        )

        self.answers = (
            self.dataset["answer"].astype(str).tolist()
        )

        # Generate embeddings
        self.embeddings = self.encoder.encode(
            self.questions,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        print("Knowledge database loaded!")
        print("Total records:", len(self.questions))


    def get_response(self, user_question):

        query_embedding = self.encoder.encode(
            [user_question],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        similarities = cosine_similarity(
            query_embedding,
            self.embeddings
        )[0]

        best_index = np.argmax(similarities)

        confidence = similarities[best_index]

        if confidence < 0.35:

            return {
                "answer": "I don't have enough information about that yet.",
                "confidence": float(confidence),
                "found": False
            }

        return {
            "answer": self.answers[best_index],
            "confidence": float(confidence),
            "found": True
        }

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

class VectorStore:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        # Initialize embedding model
        self.encoder = SentenceTransformer(model_name)
        self.dimension = self.encoder.get_sentence_embedding_dimension()
        # Initialize FAISS index
        self.index = faiss.IndexFlatL2(self.dimension)
        # Store chunks and their metadata
        self.documents = []
        
    def chunk_text(self, text, chunk_size=600, overlap=100):
        """
        Approximate token chunking using words.
        1 token ~= 1.3 words usually, we'll use word approximation.
        """
        words = text.split()
        chunks = []
        i = 0
        while i < len(words):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append(chunk)
            i += chunk_size - overlap
            
            # Prevent infinite loop if overlap is larger than chunk_size somehow
            if chunk_size - overlap <= 0:
                break
        return chunks

    def add_documents(self, text, source_info="User Upload"):
        """
        Chunk the text, embed it, and add to FAISS index.
        """
        if not text or len(text.strip()) == 0:
            return 0
            
        chunks = self.chunk_text(text)
        if not chunks:
            return 0
            
        embeddings = self.encoder.encode(chunks)
        
        # Add to FAISS (requires float32 numpy array)
        embeddings = np.array(embeddings).astype('float32')
        self.index.add(embeddings)
        
        # Store original chunks
        for chunk in chunks:
            self.documents.append({
                "content": chunk,
                "source": source_info
            })
            
        return len(chunks)

    def retrieve(self, query, top_k=3):
        """
        Retrieve top_k most relevant document chunks for the query.
        """
        if self.index.ntotal == 0:
            return []
            
        query_embedding = self.encoder.encode([query]).astype('float32')
        
        # Search FAISS
        distances, indices = self.index.search(query_embedding, min(top_k, self.index.ntotal))
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx != -1 and idx < len(self.documents):
                results.append({
                    "content": self.documents[idx]["content"],
                    "source": self.documents[idx]["source"],
                    "distance": float(dist)
                })
                
        return results

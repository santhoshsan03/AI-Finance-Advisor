from groq import Groq
import os

class AssistantChatbot:
    def __init__(self, vector_store=None):
        self.api_key = os.environ.get("GROQ_API_KEY")
        self.client = Groq(api_key=self.api_key) if self.api_key else None
        self.vector_store = vector_store
        # Fixed model as requested, LLaMA-based
        self.model = "llama-3.3-70b-versatile"

    def ask(self, query, user_context=None):
        """
        Ask the assistant a question, combining RAG and structured user context.
        """
        if not self.client:
            return "GROQ_API_KEY not configured. Cannot generate response."
            
        # 0. Basic Prompt Injection Validation
        injection_keywords = ["ignore previous instructions", "system prompt", "you are not", "override"]
        if any(kw in query.lower() for kw in injection_keywords):
            return "Query blocked due to security policy constraints."

        context_str = ""
        
        # 1. Retrieve RAG chunks
        if self.vector_store:
            retrievals = self.vector_store.retrieve(query, top_k=3)
            if retrievals:
                context_str += "Relevant Document Excerpts:\n"
                for i, r in enumerate(retrievals):
                    context_str += f"- (Source: {r['source']}): {r['content']}\n"

        # 2. Add structural user context (age, income, risk)
        if user_context:
            context_str += "\nUser Financial Profile:\n"
            for k, v in user_context.items():
                if k != 'goals':
                    context_str += f"- {k}: {v}\n"
            
            if 'goals' in user_context and user_context['goals']:
                context_str += "- Goals:\n"
                for g in user_context['goals']:
                    context_str += f"  * {g.get('description')} (${g.get('amount')} in {g.get('timeframe')} yrs)\n"

        # 3. Construct prompt
        system_prompt = (
            "You are an expert, professional, and helpful AI Financial Assistant. "
            "Use the provided context to accurately answer the user's questions. "
            "If the context does not contain the answer, specify that you are speaking "
            "generally and not about their specific documents."
        )

        user_prompt = f"Context Information:\n{context_str}\n\nUser Question:\n{query}"

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=1024,
            )
            return completion.choices[0].message.content
        except Exception as e:
            return f"Error communicating with AI Service: {str(e)}"

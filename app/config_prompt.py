document_store = {
    "doc1": "The capital of France is Paris.",
    "doc2": "Paris is known for the Eiffel Tower.",
    "doc3": "The Louvre Museum is located in Paris.",
}

prompt_database = {
    "general": "Query: {query}\n\nContext:\n{context}\n\nBased on the above context, please answer the query.",
    "summary": "Query: {query}\n\nContext:\n{context}\n\nPlease provide a brief summary of the information related to the query.",
    "detailed": "Query: {query}\n\nContext:\n{context}\n\nPlease provide a detailed answer to the query, including all relevant information from the context."
}

system_prompt_database = {
    "default": "You are a helpful assistant specializing in product information.",
    "concise": "You are a concise assistant. Provide brief, accurate answers.",
    "elaborate": "You are a detailed assistant. Provide comprehensive answers with examples when possible."
}
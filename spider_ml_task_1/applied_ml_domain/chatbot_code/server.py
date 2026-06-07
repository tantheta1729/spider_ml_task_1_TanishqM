from flask import Flask, render_template, request, jsonify
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
import os

app = Flask(__name__)

# Connected to our new chroma_db1 folder
db_path = r"C:\Users\tanth\OneDrive\Desktop\Documents\ML\mla\chroma_db1"
print("🧠 Loading Database v1...")
embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vector_store = Chroma(persist_directory=db_path, embedding_function=embedding_model)

print("🦙 Connecting to Local Ollama (Llama 3)...")
ai_generator = OllamaLLM(model="llama3", temperature=0.0, num_predict=1024)
print("✨ Multimodal RAG Engine 1 Online!")

@app.route('/')
def home():
    return render_template('index1.html')  # 🌟 Points to new index1.html!

@app.route('/query_json', methods=['POST'])
def query_json():
    user_question = request.form['question'].strip()
    
    # Intent Routing Guardrail
    routing_prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>
    You are a classification router. Decide if the user's input is a general greeting/chit-chat/politeness (like "hi", "hello", "how are you", "who are you") OR an academic/technical question looking for facts.
    Reply with exactly ONE word: either "CHITCHAT" or "ACADEMIC". Do not include any other characters.
    <|eot_id|><|start_header_id|>user<|end_header_id|>
    Input: {user_question}
    Response:<|eot_id|><|start_header_id|>assistant<|end_header_id|>"""
    
    query_type = ai_generator.invoke(routing_prompt).strip().upper()
    print(f"🚦 Intent Router classification: {query_type}")

    if "CHITCHAT" in query_type or len(user_question) < 4:
        chat_prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>
        You are an academic RAG assistant. Respond politely, say you are ready, and ask them to enter technical or comparative research queries about the papers in the library. Keep it short.
        <|eot_id|><|start_header_id|>user<|end_header_id|>
        {user_question}
        <|eot_id|><|start_header_id|>assistant<|end_header_id|>"""
        
        generated_answer = ai_generator.invoke(chat_prompt).strip()
        return jsonify({
            'question': user_question,
            'answer': generated_answer,
            'sources': "None (Conversational Query)",
            'image_url': None  
        })

    # Retrieve top 8 positions for multimodal scanning
    docs = vector_store.similarity_search(user_question, k=8)
    
    retrieved_text_context = ""
    sources_found = set()
    matched_image_file = None
    
    for doc in docs:
        doc_type = doc.metadata.get("type", "text")
        if doc_type == "image":
            if not matched_image_file:  
                matched_image_file = doc.metadata.get("image_filename")
        else:
            retrieved_text_context += doc.page_content + "\n---\n"
        sources_found.add(doc.metadata.get("source", "Unknown Paper"))

    prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>
    You are an expert academic research assistant. Your task is to thoroughly answer the user's question using ONLY the facts found in the text context provided below.
    
    CRITICAL INSTRUCTIONS:
    1. Base your response entirely on the provided text context. You are permitted to summarize, structure, and synthesize the information to directly answer the query.
    2. If the provided context does not contain any relevant text or background facts related to the question at all, reply exactly with: "Information not found in the source papers."
    3. Do NOT use outside world knowledge or make up facts that are missing from the text context. Keep it highly factual, professional, and completely objective.
    <|eot_id|><|start_header_id|>user<|end_header_id|>
    
    TEXT CONTEXT FROM PAPERS:
    {retrieved_text_context}
    
    USER QUESTION: 
    {user_question}
    <|eot_id|><|start_header_id|>assistant<|end_header_id|>"""
    
    print(f"🤔 Running factual retrieval generation query: '{user_question}'...")
    generated_answer = ai_generator.invoke(prompt).strip()
    
    for i in range(1, 10):
        old_number = f"{i}. "
        new_format = f"<br><br><strong>{i}.</strong> "
        generated_answer = generated_answer.replace(old_number, new_format)
    generated_answer = generated_answer.replace("\n", "<br>")
    
    terms_to_highlight = ["BERT", "GPT", "Transformer", "bidirectional", "unidirectional", "attention", "RAG", "LoRA", "self-attention", "recurrence", "architecture"]
    for term in terms_to_highlight:
        generated_answer = generated_answer.replace(term, f"<strong>{term}</strong>")

    sources_string = ", ".join(sources_found) if sources_found else "None"
    if "Information not found" in generated_answer:
        sources_string = "None (Context Insufficient)"
        matched_image_file = None 

    # Points to static/extracted_images1
    final_image_url = f"/static/extracted_images1/{matched_image_file}" if matched_image_file else None

    return jsonify({
        'question': user_question,
        'answer': generated_answer,
        'sources': sources_string,
        'image_url': final_image_url  
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
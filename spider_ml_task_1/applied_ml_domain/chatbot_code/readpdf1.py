import os
import fitz  # PyMuPDF
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

# Paths configured for our version 1 setup
folder_path = r"C:\Users\tanth\OneDrive\Desktop\Documents\ML\mla\rp"  
db_path = r"C:\Users\tanth\OneDrive\Desktop\Documents\ML\mla\chroma_db1" # New separate database folder!
images_output_dir = r"C:\Users\tanth\OneDrive\Desktop\Documents\ML\mla\static\extracted_images1"

os.makedirs(images_output_dir, exist_ok=True)
all_documents = []

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=2000,
    chunk_overlap=400,
    separators=["\n\n", "\n", ".", " "]
)

print("📚 Step 1: Initiating Advanced Multimodal Research PDF Parsing (Pipeline 1)...")

if os.path.exists(folder_path):
    for file_name in os.listdir(folder_path):
        if file_name.endswith('.pdf'):
            full_path = os.path.join(folder_path, file_name)
            print(f"\n🚀 Scanning layout structures inside: {file_name}")
            
            doc = fitz.open(full_path)
            for page_idx in range(len(doc)):
                page = doc[page_idx]
                text_content = page.get_text()
                
                # --- EXTRACT TEXT CHUNKS ---
                if text_content.strip():
                    page_chunks = text_splitter.split_text(text_content)
                    for chunk in page_chunks:
                        all_documents.append(Document(
                            page_content=chunk,
                            metadata={"source": file_name, "page": page_idx + 1, "type": "text"}
                        ))
                
                # --- EXTRACT IMAGES / FIGURES ---
                image_list = page.get_images(full=True)
                if image_list:
                    print(f"   ↳ Found {len(image_list)} image objects on Page {page_idx + 1}")
                    for img_idx, img in enumerate(image_list):
                        try:
                            xref = img[0]
                            base_image = doc.extract_image(xref)
                            image_bytes = base_image["image"]
                            image_ext = base_image["ext"]
                            
                            img_name = f"fig_{file_name.replace('.pdf', '')}_p{page_idx+1}_{img_idx}.{image_ext}"
                            img_save_path = os.path.join(images_output_dir, img_name)
                            
                            with open(img_save_path, "wb") as f:
                                f.write(image_bytes)
                                
                            caption_context = ""
                            lines = text_content.split('\n')
                            for line in lines:
                                if "figure" in line.lower() or "fig." in line.lower():
                                    caption_context += line + " "
                            
                            if not caption_context.strip():
                                caption_context = f"Figure chart image graphic illustration on page {page_idx+1} of research paper {file_name}"
                            
                            all_documents.append(Document(
                                page_content=f"[IMAGE REFERENCE] {caption_context}",
                                metadata={
                                    "source": file_name,
                                    "page": page_idx + 1,
                                    "type": "image",
                                    "image_filename": img_name  
                                }
                            ))
                        except Exception:
                            continue
            doc.close()
            
    print(f"\n✅ Total parsed items mapped to memory: {len(all_documents)}")
else:
    print("⚠️ Error: Check path configurations.")
    exit()

print("\n🧠 Step 2: Connecting to vector embedding model spaces...")
embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

print(f"\n💾 Step 3: Compiling completely fresh Multimodal index at: {db_path}...")
vector_store = Chroma.from_documents(
    documents=all_documents, 
    embedding=embedding_model, 
    persist_directory=db_path
)

print("\n🎉 Success! Your pipeline 1 vector index store is ready!")
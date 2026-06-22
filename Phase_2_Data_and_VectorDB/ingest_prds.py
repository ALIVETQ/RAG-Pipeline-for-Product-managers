import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pinecone import Pinecone

def main():
    # Load environment variables from the .env file in the current directory
    load_dotenv()

    # Initialize SDK clients
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    pinecone_api_key = os.getenv("PINECONE_API_KEY")
    
    if not gemini_api_key or not pinecone_api_key:
        print("Error: Missing GEMINI_API_KEY or PINECONE_API_KEY in .env file.")
        return

    gemini_client = genai.Client(api_key=gemini_api_key)
    pc = Pinecone(api_key=pinecone_api_key)

    # Define the target index based on the setup guide
    index_name = "rasoi-rasta-roadmap"
    
    try:
        index = pc.Index(index_name)
    except Exception as e:
        print(f"Error accessing Pinecone Index '{index_name}': {e}")
        return

    # Path to the directory containing PRDs
    prd_directory = Path("Mock_Roadmap_PRDs")
    
    if not prd_directory.exists() or not prd_directory.is_dir():
        print(f"Error: Directory '{prd_directory}' not found.")
        return

    print("Starting PRD ingestion pipeline...")

    # Loop through all markdown files in the folder
    for prd_path in prd_directory.glob("*.md"):
        file_name = prd_path.name
        print(f"\nProcessing: {file_name}")

        # 1. Read the markdown content
        with open(prd_path, "r", encoding="utf-8") as f:
            raw_text = f.read()

        title = file_name.replace(".md", "")
        for line in raw_text.split('\n'):
            if line.startswith("**Project Name:**"):
                title = line.replace("**Project Name:**", "").strip()
                break

        # 2. Determine Smart Partitioning (Namespace)
        namespace = ""
        if "POS" in file_name:
            namespace = "merchant-pos"
        elif "Diners" in file_name:
            namespace = "diner-app"
        else:
            print(f" -> Skipping {file_name}: Could not determine namespace. Filename must contain 'POS' or 'Diners'.")
            continue

        print(f" -> Assigned Namespace: {namespace}")

        # 3. Generate Embedding using Gemini
        try:
            print(" -> Generating embedding via Gemini API...")
            response = gemini_client.models.embed_content(
                model='gemini-embedding-2',
                contents=raw_text
            )
            
            # Extract the raw floats out safely
            if hasattr(response, 'embeddings') and len(response.embeddings) > 0:
                embedding_vector = response.embeddings[0].values
            elif hasattr(response, 'embedding'):
                embedding_vector = response.embedding.values
            else:
                embedding_vector = response.values

            print(f" -> Successfully generated embedding of dimension: {len(embedding_vector)}")
        except Exception as e:
            print(f" -> Failed to generate embedding: {e}")
            continue

        # 4. Construct Metadata & Upsert to Pinecone
        metadata = {
            "title": title,
            "text": raw_text
        }

        # Use the filename without extension as a stable unique vector ID
        vector_id = file_name.replace(".md", "")

        try:
            print(f" -> Upserting to Pinecone index '{index_name}'...")
            index.upsert(
                vectors=[{
                    "id": vector_id,
                    "values": embedding_vector,
                    "metadata": metadata
                }],
                namespace=namespace
            )
            print(" -> Upsert SUCCESS.")
        except Exception as e:
            print(f" -> Failed to upsert to Pinecone: {e}")

    print("\nIngestion pipeline completed successfully.")

if __name__ == "__main__":
    main()
import os
import time
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# --- CONFIGURAZIONE ---
# Definiamo i percorsi principali del nostro progetto.
# Questo rende lo script flessibile e facile da mantenere.
SOURCE_DOCS_DIR = os.path.join("data", "source_books")
VECTOR_STORE_DIR = os.path.join("data", "vector_stores")
# Nome del modello di embedding. È un modello piccolo e veloce che girerà sulla tua CPU.
# La prima volta che esegui lo script, verrà scaricato automaticamente (circa 230MB).
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

def main():
    """
    Funzione principale che orchestra il processo di indicizzazione.
    1. Chiede all'utente il nome del file da indicizzare e il nome da dare al database.
    2. Carica il documento PDF.
    3. Lo divide in "chunk" (pezzi di testo).
    4. Crea gli "embedding" (vettori numerici) per ogni chunk.
    5. Salva i chunk e i loro vettori in un database ChromaDB persistente.
    """
    print("--- Avvio del Processo di Indicizzazione per Valentain ---")

    # 1. Raccolta informazioni dall'utente
    print(f"\nDocumenti trovati in '{SOURCE_DOCS_DIR}':")
    available_docs = [f for f in os.listdir(SOURCE_DOCS_DIR) if f.endswith('.pdf')]
    if not available_docs:
        print(f"ERRORE: Nessun file PDF trovato nella cartella '{SOURCE_DOCS_DIR}'.")
        print("Per favore, aggiungi un libro in formato PDF e riprova.")
        return
        
    for i, doc_name in enumerate(available_docs):
        print(f"  [{i+1}] {doc_name}")
    
    try:
        doc_choice_idx = int(input("\nScegli il numero del documento da indicizzare: ")) - 1
        source_doc_name = available_docs[doc_choice_idx]
        source_doc_path = os.path.join(SOURCE_DOCS_DIR, source_doc_name)
    except (ValueError, IndexError):
        print("ERRORE: Scelta non valida.")
        return

    db_name = input("Inserisci un nome per il nuovo database (es. 'filosofia_vol1'): ")
    if not db_name.strip():
        print("ERRORE: Il nome del database non può essere vuoto.")
        return
        
    db_path = os.path.join(VECTOR_STORE_DIR, db_name)

    print(f"\nDocumento selezionato: '{source_doc_name}'")
    print(f"Nome database: '{db_name}'")
    print("-" * 50)
    
    # 2. Caricamento del documento PDF
    print(f"1. Caricamento di '{source_doc_name}'...")
    start_time = time.time()
    loader = PyPDFLoader(source_doc_path)
    documents = loader.load()
    print(f"   ...fatto in {time.time() - start_time:.2f} secondi. Pagine caricate: {len(documents)}")

    # 3. Divisione del testo in chunk
    print("2. Divisione del testo in 'chunk'...")
    start_time = time.time()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts = text_splitter.split_documents(documents)
    print(f"   ...fatto in {time.time() - start_time:.2f} secondi. Creati {len(texts)} chunk.")

    # 4. Creazione degli embeddings
    print("3. Inizializzazione del modello di embedding (potrebbe richiedere un download)...")
    start_time = time.time()
    # Usiamo un modello che gira localmente sulla CPU.
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
    print(f"   ...modello inizializzato in {time.time() - start_time:.2f} secondi.")

    # 5. Creazione e salvataggio del database vettoriale
    print(f"4. Creazione degli embeddings e salvataggio nel database ChromaDB in '{db_path}'...")
    print("   (Questo processo potrebbe richiedere diversi minuti a seconda della dimensione del libro e della potenza della CPU)...")
    start_time = time.time()
    # Questo è il comando magico: prende i testi, usa il modello di embedding
    # per creare i vettori e salva tutto nella cartella specificata.
    db = Chroma.from_documents(
        documents=texts, 
        embedding=embeddings, 
        persist_directory=db_path
    )
    print(f"\n--- PROCESSO COMPLETATO in {time.time() - start_time:.2f} secondi! ---")
    print(f"Database '{db_name}' creato con successo e salvato.")
    print("Ora sei pronto per interrogare questa nuova base di conoscenza!")


if __name__ == "__main__":
    main()
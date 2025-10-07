import os
import time
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# --- CONFIGURAZIONE ---
# Calcola i percorsi in modo robusto partendo dalla posizione di questo file
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VECTOR_STORE_DIR = os.path.join(BASE_DIR, "data", "vector_stores")
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# La variabile per il modello di embedding è globale ma verrà inizializzata a None.
# Questo previene il caricamento all'avvio del server.
embeddings_for_indexing = None

def get_embedding_function():
    """
    Carica il modello di embedding pesante solo la prima volta che viene chiamato.
    Le volte successive, restituisce l'istanza già caricata.
    """
    global embeddings_for_indexing
    if embeddings_for_indexing is None:
        print("\n[Indexing Service] Inizializzazione del modello di embedding (solo la prima volta)...")
        embeddings_for_indexing = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
        print("[Indexing Service] Modello di embedding pronto.\n")
    return embeddings_for_indexing

def add_documents_to_db(list_of_doc_paths: list, db_name: str):
    """
    Carica una lista di documenti PDF, li elabora e li aggiunge a un database ChromaDB.
    Se il database non esiste, viene creato automaticamente. Se esiste, i nuovi dati
    vengono aggiunti senza sovrascrivere i vecchi.
    """
    print("\n" + "="*50)
    print(f"SERVIZIO INDICIZZAZIONE: Avviato per il database '{db_name}'")
    print("="*50)

    # 1. Ottieni la funzione di embedding (la carica solo se necessario)
    embedding_function = get_embedding_function()
    
    # 2. Carica tutti i documenti PDF dalla lista fornita
    all_pages = []
    print("FASE 1: Caricamento documenti PDF...")
    for doc_path in list_of_doc_paths:
        file_name = os.path.basename(doc_path)
        print(f"  - Caricamento di '{file_name}'...")
        try:
            loader = PyPDFLoader(doc_path)
            all_pages.extend(loader.load())
        except Exception as e:
            print(f"  --> ATTENZIONE: Impossibile caricare il file {file_name}. Errore: {e}")
            # Continua con gli altri file anche se uno fallisce
            continue
    
    if not all_pages:
        message = "Nessun documento valido fornito o caricato. Processo terminato."
        print(message)
        return {"status": "noop", "message": message}

    # 3. Divide tutto il testo raccolto in "chunk" (pezzi)
    print("\nFASE 2: Divisione del testo in 'chunk'...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts = text_splitter.split_documents(all_pages)
    print(f"  - Creati {len(texts)} nuovi chunk di testo.")

    # 4. Accede al database vettoriale (lo crea se non esiste)
    db_path = os.path.join(VECTOR_STORE_DIR, db_name)
    print(f"\nFASE 3: Accesso al database in '{db_path}'...")
    db = Chroma(persist_directory=db_path, embedding_function=embedding_function)
    
    # 5. Aggiunge i nuovi chunk al database
    print(f"\nFASE 4: Aggiunta di {len(texts)} chunk al database (questo processo potrebbe richiedere tempo)...")
    start_time = time.time()
    db.add_documents(documents=texts)
    
    # 6. Salva permanentemente le modifiche su disco
    db.persist()
    end_time = time.time()
    
    print("\n" + "="*50)
    print(f"PROCESSO COMPLETATO in {end_time - start_time:.2f} secondi!")
    print("="*50 + "\n")
    
    return {
        "status": "success",
        "message": f"{len(texts)} nuovi chunk aggiunti con successo al database '{db_name}'."
    }
import os
from langchain_community.llms import LlamaCpp
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferWindowMemory
from langchain.prompts import PromptTemplate

# --- CONFIGURAZIONE ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")
VECTOR_STORE_DIR = os.path.join(BASE_DIR, "data", "vector_stores")
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_PATH = None
llm = None
embeddings = None
loaded_dbs = {}
memories = {}

# --- PROMPT TEMPLATE FINALE, CORRETTO E IN ITALIANO ---
# Questo template istruisce l'IA su come comportarsi, in che lingua rispondere e
# come usare il contesto.
_template = """Sei Valentain, un assistente IA specializzato. Il tuo compito è rispondere alle domande in ITALIANO basandoti esclusivamente sul contesto fornito.
Sii esauriente e dettagliato nelle tue risposte, fornendo tutti i dettagli pertinenti che trovi nel contesto.
Se le informazioni non sono presenti nel contesto, rispondi onestamente: "Le informazioni richieste non sono presenti nel documento." Non inventare risposte.

Contesto fornito:
{context}

Cronologia della conversazione:
{chat_history}

Domanda dell'utente:
{question}

Risposta dettagliata in Italiano:
"""
CONDENSE_QUESTION_PROMPT = PromptTemplate.from_template(_template)


def initialize_dependencies():
    """Carica i modelli pesanti solo la prima volta che sono necessari."""
    global embeddings, llm, MODEL_PATH

    if embeddings is None:
        print("[LLM Interface] Inizializzazione del modello di embedding per la CHAT...")
        embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
        print("[LLM Interface] Modello di embedding per la CHAT pronto.")

    if llm is None:
        try:
            MODEL_NAME_GGUF = [f for f in os.listdir(MODELS_DIR) if f.endswith('.gguf')][0]
            MODEL_PATH = os.path.join(MODELS_DIR, MODEL_NAME_GGUF)
            print(f"[LLM Interface] Inizializzazione del modello LLM da: {MODEL_PATH}")
            llm = LlamaCpp(
                model_path=MODEL_PATH,
                n_gpu_layers=0,
                n_batch=512,
                n_ctx=4096,
                max_tokens=1024,  # <-- RISPOSTE LUNGHE ABILITATE
                f16_kv=True,
                verbose=False,
                temperature=0.6 # Un po' di creatività ma non troppa
            )
            print("[LLM Interface] Modello LLM inizializzato. Valentain è ora attivo.")
        except IndexError:
            raise FileNotFoundError(f"ERRORE: Nessun file .gguf trovato in '{MODELS_DIR}'.")

def get_db_retriever(db_name: str):
    """Carica un database ChromaDB e restituisce un retriever."""
    initialize_dependencies()
    if db_name not in loaded_dbs:
        print(f"[LLM Interface] Caricamento del database '{db_name}'...")
        db_path = os.path.join(VECTOR_STORE_DIR, db_name)
        if not os.path.exists(db_path):
            raise FileNotFoundError(f"Database '{db_name}' non trovato.")
        vector_store = Chroma(persist_directory=db_path, embedding_function=embeddings)
        loaded_dbs[db_name] = vector_store.as_retriever(search_kwargs={"k": 3})
        print(f"[LLM Interface] Database '{db_name}' caricato.")
    return loaded_dbs[db_name]

def ask_question_with_memory(query: str, db_name: str):
    """
    Funzione principale che usa una catena conversazionale con memoria per rispondere.
    """
    global memories
    try:
        retriever = get_db_retriever(db_name)

        if db_name not in memories:
            print(f"[LLM Interface] Creazione di una nuova memoria per il database '{db_name}'")
            memories[db_name] = ConversationBufferWindowMemory(
                memory_key='chat_history', 
                return_messages=True,
                output_key='answer', # Specifica la chiave di output per la memoria
                k=3
            )
        
        memory = memories[db_name]

        conversation_chain = ConversationalRetrievalChain.from_llm(
            llm=llm,
            retriever=retriever,
            memory=memory,
            combine_docs_chain_kwargs={"prompt": CONDENSE_QUESTION_PROMPT}, # <-- USA IL NOSTRO PROMPT PERSONALIZZATO
            verbose=False
        )
        
        print(f"[LLM Interface] Esecuzione della catena conversazionale...")
        result = conversation_chain({"question": query})
        
        return {"answer": result["answer"]}

    except Exception as e:
        print(f"ERRORE durante l'esecuzione della query con memoria: {e}")
        import traceback
        traceback.print_exc() # Stampa un errore più dettagliato
        return {"error": str(e)}

def clear_memory_for_db(db_name: str):
    """Funzione per resettare la memoria di una specifica conversazione."""
    global memories
    if db_name in memories:
        memories[db_name].clear()
        print(f"[LLM Interface] Memoria per il database '{db_name}' resettata.")
        return True
    return False
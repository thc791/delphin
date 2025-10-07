import os
from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv

# Importiamo le funzioni dal nostro backend
from llm_interface import ask_question_with_memory, clear_memory_for_db
from indexing_service import add_documents_to_db

load_dotenv()
app = Flask(__name__, static_folder='../frontend', template_folder='../frontend')
app.secret_key = os.urandom(24)
SECRET_API_KEY = os.getenv("API_KEY")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VECTOR_STORE_DIR = os.path.join(BASE_DIR, "data", "vector_stores")
SOURCE_DOCS_DIR = os.path.join(BASE_DIR, "data", "source_books")

@app.route('/api/get_source_documents', methods=['GET'])
def get_source_documents():
    try:
        if not os.path.exists(SOURCE_DOCS_DIR): return jsonify([])
        docs = [f for f in os.listdir(SOURCE_DOCS_DIR) if f.lower().endswith('.pdf')]
        return jsonify(docs)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/index_files', methods=['POST'])
def handle_index_files():
    data = request.get_json()
    doc_names = data.get('doc_names')
    db_name = data.get('db_name')

    if not db_name or not doc_names:
        return jsonify({"error": "Nome database o lista documenti mancante"}), 400

    doc_paths = [os.path.join(SOURCE_DOCS_DIR, name) for name in doc_names]
    
    try:
        result = add_documents_to_db(doc_paths, db_name)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/get_databases', methods=['GET'])
def get_databases():
    try:
        if not os.path.exists(VECTOR_STORE_DIR): return jsonify([])
        dbs = [d for d in os.listdir(VECTOR_STORE_DIR) if os.path.isdir(os.path.join(VECTOR_STORE_DIR, d))]
        return jsonify(dbs)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/set_active_db', methods=['POST'])
def set_active_db():
    data = request.get_json()
    db_name = data.get('db_name')
    if db_name:
        session['active_db'] = db_name
        return jsonify({"message": f"Database '{db_name}' impostato."}), 200
    return jsonify({"error": "Nome database non fornito."}), 400

# --- NUOVO ENDPOINT PER RESETTARE LA MEMORIA ---
@app.route('/api/clear_memory', methods=['POST'])
def handle_clear_memory():
    db_name = session.get('active_db')
    if not db_name:
        return jsonify({"error": "Nessun database attivo per cui resettare la memoria."}), 400
    
    if clear_memory_for_db(db_name):
        return jsonify({"message": f"Memoria per '{db_name}' resettata."}), 200
    else:
        return jsonify({"message": f"Nessuna memoria trovata per '{db_name}'."}), 200

@app.route('/api/v1/query', methods=['POST'])
def handle_query():
    if 'X-API-Key' in request.headers:
        if request.headers.get('X-API-Key') != SECRET_API_KEY:
            return jsonify({"error": "Unauthorized."}), 401
        data = request.get_json()
        db_name = data.get('db_name')
    else:
        data = request.get_json()
        db_name = session.get('active_db')
    
    if not db_name:
        return jsonify({"error": "Nessun database selezionato."}), 400
    query = data.get('query')
    if not query:
        return jsonify({"error": "Query vuota."}), 400
    
    safe_query_for_print = query.encode('ascii', 'ignore').decode('ascii', 'ignore')
    print(f"Ricevuta query: '{safe_query_for_print}' sul database: '{db_name}'")
    
    # CHIAMA LA NUOVA FUNZIONE CON MEMORIA
    result = ask_question_with_memory(query, db_name)
    
    if "error" in result:
        return jsonify(result), 500
    return jsonify(result)

if __name__ == '__main__':
    print("Avvio del server di Valentain...")
    app.run(host='0.0.0.0', port=5001, debug=False)
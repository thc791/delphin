# IA Multi-Database App
Questo progetto integra un LLM locale con un database vettoriale personalizzato creato da una collezione di libri.

# Valentain - Assistente IA Personale con Memoria Locale

**Valentain** è un'applicazione web completa che ti permette di chattare con un potente modello di linguaggio (LLM) eseguito localmente. L'IA può rispondere alle tue domande basandosi sui contenuti di documenti PDF che tu stesso le fornisci, creando una base di conoscenza personalizzata.

L'applicazione è dotata di un'interfaccia web intuitiva, una memoria conversazionale e un'API per l'integrazione con altri software.

## Funzionalità Principali

-   **Backend Potente:** Utilizza un modello LLM in formato GGUF (come Mistral/Dolphin) che gira interamente sulla tua macchina (CPU o GPU).
-   **Knowledge Base Personalizzata:** Indicizza il contenuto di documenti PDF per creare database vettoriali (memorie a lungo termine) che l'IA usa per rispondere.
-   **Aggiornamenti Incrementali:** Aggiungi nuovi documenti a un database esistente senza dover re-indicizzare tutto da capo.
-   **Memoria Conversazionale:** Valentain ricorda gli ultimi scambi della conversazione per contestualizzare meglio le tue domande.
-   **Interfaccia Web:** Un'applicazione web user-friendly per gestire i database e chattare con l'IA.
-   **Endpoint API:** Esponi la potenza di Valentain ad altre applicazioni tramite un'API sicura basata su chiave.

---

## 🚀 Guida Rapida all'Installazione e Avvio

Segui questi passaggi per installare e avviare l'applicazione.

### Prerequisiti

-   [Python 3.10+](https://www.python.org/downloads/)
-   [Git](https://git-scm.com/downloads/) (per clonare il repository)
-   (Opzionale, per la GPU) Una scheda video NVIDIA con driver aggiornati e [CUDA Toolkit](https://developer.nvidia.com/cuda-toolkit-archive).

### 1. Preparazione dell'Ambiente

Apri un terminale (come Git Bash su Windows) e naviga nella cartella dove vuoi installare il progetto.

**a. Crea la struttura del progetto e naviga al suo interno**
_Se hai già seguito la guida, salta questo passaggio e vai direttamente al punto 2._

**b. Crea un ambiente virtuale Python**
_Questo isola le dipendenze del progetto per evitare conflitti._
```bash
python -m venv venv
c. Attiva l'ambiente virtuale
Questo comando va eseguito ogni volta che apri un nuovo terminale per lavorare sul progetto.
code
Bash
source venv/Scripts/activate
Il prompt del terminale dovrebbe ora mostrare (venv) all'inizio.
d. Installa tutte le librerie necessarie
code
Bash
pip install -r requirements.txt
Questo comando potrebbe richiedere alcuni minuti.
2. Configurazione del Modello IA
a. Scarica il Modello LLM
L'applicazione è ottimizzata per modelli in formato GGUF. Il modello consigliato è dolphin-2.2.1-mistral-7B.Q4_K_M.gguf. Puoi scaricarlo da Hugging Face, preferibilmente usando un'applicazione come LM Studio che ne facilita la gestione.
b. Posiziona il Modello
Copia il file .gguf scaricato e incollalo nella cartella:
ia-multidb-app/models/
3. Configurazione dell'API Key
Crea un file chiamato .env nella cartella principale del progetto e aggiungi la tua chiave segreta:
code
Code
API_KEY="valentain_super_secret_key_12345"
📖 Come si Usa l'Applicazione
1. Avviare il Server
Assicurati che l'ambiente virtuale (venv) sia attivo, poi lancia il server:
code
Bash
python backend/server.py
Attendi finché non vedi il messaggio Running on http://127.0.0.1:5001. Lascia questo terminale aperto.
2. Usare l'Interfaccia Web
Apri il tuo browser e naviga all'indirizzo:
http://127.0.0.1:5001
a. Creare o Aggiornare un Database di Conoscenza
Prepara i Documenti: Copia i file PDF che vuoi usare come conoscenza nella cartella ia-multidb-app/data/source_books/.
Apri l'Interfaccia di Indicizzazione: Nell'applicazione web, clicca sul pulsante "Crea / Aggiorna DB".
Seleziona i File: Si aprirà una finestra. Metti la spunta sui PDF che vuoi aggiungere.
Specifica il Database:
Per creare un nuovo DB: Scrivi un nome nuovo (es. "progetto_robotica") nel campo di testo.
Per aggiornare un DB esistente: Clicca su uno dei nomi nella lista sottostante per popolarlo automaticamente.
Avvia il Processo: Clicca su "Avvia Indicizzazione". Controlla il terminale del server per vedere i messaggi di progresso. Al termine, riceverai una notifica nella chat.
b. Chattare con Valentain
Seleziona un Database: Clicca su "Seleziona DB Attivo". Si aprirà una finestra con la lista dei database che hai creato.
Scegli la Conoscenza: Clicca sul nome del database che vuoi usare per la conversazione.
Inizia a Chattare: Una volta che la chat conferma il caricamento, puoi fare le tue domande. Valentain userà il contenuto dei PDF in quel database per risponderti.
Inizia una Nuova Chat: Clicca su "Nuova Chat" per resettare la memoria a breve termine della conversazione e ricominciare da capo, mantenendo lo stesso database di conoscenza.
3. Usare l'Endpoint API
Puoi interrogare Valentain da un altro programma o script. Invia una richiesta POST all'endpoint http://127.0.0.1:5001/api/v1/query.
Metodo: POST
Header:
Content-Type: application/json
X-API-Key: la_tua_chiave_segreta_dal_file_.env
Body (JSON):
code
JSON
{
    "query": "La tua domanda qui",
    "db_name": "il_nome_del_database_da_usare"
}
Puoi usare lo script api_client_example.py come riferimento.
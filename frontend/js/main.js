document.addEventListener('DOMContentLoaded', () => {
    // --- Riferimenti a tutti gli elementi necessari ---
    const chatWindow = document.getElementById('chat-window');
    const dbStatus = document.querySelector('.db-status');
    const sendBtn = document.getElementById('send-btn');
    const userInput = document.getElementById('user-input');

    // Modale Selezione DB Chat
    const selectDbBtn = document.getElementById('select-db-btn');
    const dbModal = document.getElementById('db-modal');
    const dbModalListContainer = dbModal.querySelector('ul');
    const dbModalCloseBtn = dbModal.querySelector('button');

    // Modale Indicizzazione
    const prepareIndexingBtn = document.getElementById('prepare-indexing-btn-main');
    const indexingModal = document.getElementById('indexing-modal');
    const sourceDocsList = document.getElementById('source-docs-list');
    const destDbList = document.getElementById('dest-db-list');
    const indexingDbNameInput = document.getElementById('indexing-db-name');
    const startIndexingBtn = document.getElementById('start-indexing-btn');
    const closeIndexingModalBtn = document.getElementById('close-indexing-modal-btn');

    // Pulsante Nuova Chat
    const newChatBtn = document.getElementById('new-chat-btn');
    
    let activeDB = null;
    let chatHistory = []; // Array per la cronologia della chat corrente

    // --- LOGICA DI GESTIONE CRONOLOGIA CHAT NEL BROWSER ---
    function saveChatHistory() {
        if (activeDB) {
            localStorage.setItem(`chatHistory_${activeDB}`, JSON.stringify(chatHistory));
        }
    }

    function loadChatHistory(dbName) {
        const savedHistory = localStorage.getItem(`chatHistory_${dbName}`);
        chatHistory = savedHistory ? JSON.parse(savedHistory) : [];
        chatWindow.innerHTML = '';
        chatHistory.forEach(msg => addMessage(msg.text, msg.sender, false, true)); // il 'true' evita di risalvare
    }

    // --- LOGICA DI INDICIZZAZIONE ---
    prepareIndexingBtn.addEventListener('click', async () => {
        try {
            const docsResponse = await fetch('/api/get_source_documents');
            const docs = await docsResponse.json();
            sourceDocsList.innerHTML = '';
            if (docs.length > 0) {
                docs.forEach(docName => {
                    sourceDocsList.innerHTML += `<div><input type="checkbox" id="doc_${docName}" name="source_doc" value="${docName}"><label for="doc_${docName}">${docName}</label></div>`;
                });
            } else {
                sourceDocsList.innerHTML = '<p>Nessun documento PDF trovato in data/source_books.</p>';
            }
        } catch (error) { console.error('Errore:', error); }

        try {
            const dbsResponse = await fetch('/api/get_databases');
            const dbs = await dbsResponse.json();
            destDbList.innerHTML = '';
            if (dbs.length > 0) {
                dbs.forEach(dbName => {
                    const div = document.createElement('div');
                    div.className = 'list-item';
                    div.textContent = dbName;
                    div.onclick = () => { indexingDbNameInput.value = dbName; };
                    destDbList.appendChild(div);
                });
            } else {
                destDbList.innerHTML = '<p>Nessun DB esistente. Scrivi un nome per crearne uno.</p>';
            }
        } catch(error) { console.error('Errore:', error); }

        indexingModal.classList.remove('hidden');
    });

    closeIndexingModalBtn.addEventListener('click', () => {
        indexingModal.classList.add('hidden');
    });
    
    startIndexingBtn.addEventListener('click', async () => {
        const selectedDocs = Array.from(document.querySelectorAll('input[name="source_doc"]:checked')).map(cb => cb.value);
        const dbName = indexingDbNameInput.value.trim();

        if (selectedDocs.length === 0 || dbName === '') {
            alert('Seleziona almeno un documento e specifica un nome per il database.');
            return;
        }

        indexingModal.classList.add('hidden');
        addMessage(`Avvio indicizzazione. Controlla il terminale del server per i progressi...`, 'ai');
        
        try {
            const response = await fetch('/api/index_files', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ doc_names: selectedDocs, db_name: dbName }),
            });
            const result = await response.json();
            addMessage(result.message || 'Errore sconosciuto.', 'ai');
        } catch (error) {
            addMessage('Errore di connessione durante l\'indicizzazione.', 'ai');
        }
    });

    // --- LOGICA SELEZIONE DATABASE E NUOVA CHAT ---
    async function openDbSelectionModal(onSelectCallback) {
        try {
            const response = await fetch('/api/get_databases');
            const dbs = await response.json();
            dbModalListContainer.innerHTML = '';
            if (dbs.length > 0) {
                dbs.forEach(dbName => {
                    const li = document.createElement('li');
                    li.textContent = dbName;
                    li.addEventListener('click', () => onSelectCallback(dbName));
                    dbModalListContainer.appendChild(li);
                });
            } else {
                dbModalListContainer.innerHTML = '<li>Nessun database trovato.</li>';
            }
            dbModal.classList.remove('hidden');
        } catch (error) { console.error('Errore:', error); }
    }
    
    if (dbModalCloseBtn) {
        dbModalCloseBtn.addEventListener('click', () => {
            dbModal.classList.add('hidden');
        });
    }
    
    selectDbBtn.addEventListener('click', () => {
        openDbSelectionModal(setActiveDb);
    });

    async function setActiveDb(dbName) {
        try {
            const response = await fetch('/api/set_active_db', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ db_name: dbName }),
            });
            if (response.ok) {
                activeDB = dbName;
                dbStatus.textContent = `Database attivo: ${activeDB}`;
                loadChatHistory(activeDB); // Carica la cronologia per questo DB
                if (chatHistory.length === 0) {
                    addMessage(`Database "${activeDB}" caricato. Pronto per le tue domande.`, 'ai');
                } else {
                    addMessage(`Database "${activeDB}" caricato. Cronologia chat ripristinata.`, 'ai');
                }
                dbModal.classList.add('hidden');
            }
        } catch (error) { console.error('Errore:', error); }
    }

    newChatBtn.addEventListener('click', async () => {
        if (!activeDB) {
            alert('Seleziona prima un database attivo.');
            return;
        }
        if (confirm(`Sei sicuro di voler iniziare una nuova chat e resettare la memoria per il database '${activeDB}'? La cronologia visualizzata verrà cancellata.`)) {
            // Svuota la cronologia locale e del browser
            chatHistory = [];
            saveChatHistory();
            chatWindow.innerHTML = '';
            addMessage(`Nuova sessione di chat iniziata per "${activeDB}". La memoria è stata resettata.`, 'ai');
            
            // Chiama il backend per resettare la memoria del server
            await fetch('/api/clear_memory', { method: 'POST' });
        }
    });


    // --- LOGICA DELLA CHAT ---
    sendBtn.addEventListener('click', sendMessage);
    userInput.addEventListener('keydown', (event) => {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            sendMessage();
        }
    });

    async function sendMessage() {
        const messageText = userInput.value.trim();
        if (messageText === '' || !activeDB) {
            if (!activeDB) alert('Per favore, seleziona un database attivo.');
            return;
        }
        addMessage(messageText, 'user');
        userInput.value = '';
        addMessage('Valentain sta pensando...', 'ai', true);
        try {
            const response = await fetch('/api/v1/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: messageText }),
            });
            const result = await response.json();
            const loadingMessage = document.getElementById('loading-message');
            if (loadingMessage) loadingMessage.remove();
            
            if (result.error) {
                addMessage(`Errore: ${result.error}`, 'ai');
            } else {
                addMessage(result.answer, 'ai');
            }
        } catch (error) {
            console.error('Errore API:', error);
            addMessage('Errore di connessione con il server.', 'ai');
        }
    }

    function addMessage(text, sender, isLoading = false, isLoadingFromHistory = false) {
        if (isLoading) {
            const existingLoading = document.getElementById('loading-message');
            if (existingLoading) existingLoading.remove();
        }
        const messageElement = document.createElement('div');
        messageElement.classList.add('message', `${sender}-message`);
        if (isLoading) {
            messageElement.id = 'loading-message';
        }
        const p = document.createElement('p');
        p.textContent = text;
        messageElement.appendChild(p);
        
        if (!isLoading && !isLoadingFromHistory) {
            chatHistory.push({ text, sender });
            saveChatHistory();
        }
        
        chatWindow.appendChild(messageElement);
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }
});
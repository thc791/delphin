from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return "Ciao mondo! Il server di test funziona."

if __name__ == '__main__':
    print("Avvio del server di TEST...")
    app.run(port=5002)
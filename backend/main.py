from database.db import init_db
# Falls dein Importpfad anders konfiguriert ist, z. B. import database.db as db

def main():
    # 1. Datenbank beim Start initialisieren
    init_db()
    
    # 2. Frontend / App starten
    print("Datenbank bereit. Starte Getränkeautomat...")

if __name__ == "__main__":
    main()

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from database.db import init_db
from frontend.app import VendingMachineApp



def main():
    #Initialisiere die Datenbank
    init_db()
    
    #Lade das Frontend
    app = VendingMachineApp()
    app.mainloop()

    
if __name__ == "__main__":
    main()

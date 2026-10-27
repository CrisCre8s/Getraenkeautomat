import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent
for path in (PROJECT_ROOT, BACKEND_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from database.db import init_db
from frontend.app import VendingMachineApp


def main():
    init_db()
    app = VendingMachineApp()
    app.mainloop()


if __name__ == "__main__":
    main()

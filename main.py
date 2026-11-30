import sys
from ui.app import InventoryApp

def main():
    app = InventoryApp(db_name="inventory.db")
    app.mainloop()

if __name__ == "__main__":
    main()

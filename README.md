# Modern Inventory Manager

A comprehensive, desktop-based Inventory Management System built with Python, Tkinter (ttk), and SQLite.

## Features
- **Inventory Dashboard**: View, search, and filter stock items with real-time stats.
- **Stock Operations**: Quick Check-In (receive) and Check-Out (dispatch) of items.
- **Low Stock Alerts**: Automatic tracking and highlighting of items below safety threshold.
- **Transaction Audit Log**: Full historical ledger of all inventory adjustments.
- **SQLite Persistence**: Reliable local relational database storage.

## Setup and Running

### Prerequisites
- Python 3.8+
- `tkinter` (included in standard Python installations on Windows/macOS; install `python3-tk` on Linux if missing).

### Installation
1. Clone or extract the repository.
2. Install dependencies (for testing):
   ```bash
   pip install -r requirements.txt
   ```

### Run Application
```bash
python main.py
```

### Run Unit Tests
```bash
pytest
```

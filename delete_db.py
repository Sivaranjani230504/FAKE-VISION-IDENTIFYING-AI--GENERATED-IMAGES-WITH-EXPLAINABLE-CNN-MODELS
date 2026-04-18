import os
try:
    os.remove('backend/database/cifake.db')
    print("Successfully deleted backend/database/cifake.db")
except FileNotFoundError:
    print("backend/database/cifake.db not found, skipping deletion.")
except Exception as e:
    print(f"Error deleting backend/database/cifake.db: {e}")
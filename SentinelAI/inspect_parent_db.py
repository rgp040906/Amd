import sqlite3

db_path = r"c:\Users\Guru Prasanna\Documents\AMD project\sentinelai.db"

def inspect():
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Query uploads
        cursor.execute("SELECT id, original_name, status, file_type, error_message FROM uploads;")
        print("Parent DB Uploads:")
        for row in cursor.fetchall():
            print(row)
            
        # Query incidents
        cursor.execute("SELECT id, upload_id, title, overall_severity, risk_score FROM incidents;")
        print("\nParent DB Incidents:")
        for row in cursor.fetchall():
            print(row)
            
        conn.close()
    except Exception as e:
        print("Error accessing parent DB:", e)

if __name__ == "__main__":
    inspect()

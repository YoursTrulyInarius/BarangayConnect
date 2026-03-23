import sqlite3
import os

class DatabaseManager:
    def __init__(self, db_name="barangay_connect.db"):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Residents Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS residents (
                    resident_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    address TEXT NOT NULL,
                    birthdate TEXT NOT NULL,
                    contact TEXT NOT NULL
                )
            ''')
            
            # Certificates Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS certificates (
                    certificate_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    resident_id INTEGER NOT NULL,
                    type TEXT NOT NULL,
                    issue_date TEXT NOT NULL,
                    FOREIGN KEY (resident_id) REFERENCES residents (resident_id) ON DELETE CASCADE
                )
            ''')
            
            # Complaints Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS complaints (
                    complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    resident_id INTEGER NOT NULL,
                    description TEXT NOT NULL,
                    date_reported TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Pending',
                    FOREIGN KEY (resident_id) REFERENCES residents (resident_id) ON DELETE CASCADE
                )
            ''')
            
            # Service Requests Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS service_requests (
                    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    resident_id INTEGER NOT NULL,
                    service_type TEXT NOT NULL,
                    date_requested TEXT NOT NULL,
                    FOREIGN KEY (resident_id) REFERENCES residents (resident_id) ON DELETE CASCADE
                )
            ''')
            
            conn.commit()

    def normalize_name(self, name):
        # Remove periods, lowercase, and filter out single-character initials
        clean_name = str(name).replace(".", "").strip().lower()
        words = [w for w in clean_name.split() if len(w) > 1]
        return " ".join(words)

    def resident_exists(self, name, ignore_id=None):
        new_norm = self.normalize_name(name)
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT resident_id, name FROM residents")
            all_residents = cursor.fetchall()
            
            for res_id, existing_name in all_residents:
                if ignore_id and res_id == ignore_id:
                    continue
                if self.normalize_name(existing_name) == new_norm:
                    return True
            return False

    # CRUD for Residents
    def add_resident(self, name, address, birthdate, contact):
        name = name.strip()
        if self.resident_exists(name):
            raise ValueError(f"Resident with name '{name}' already exists.")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO residents (name, address, birthdate, contact)
                VALUES (?, ?, ?, ?)
            ''', (name, address, birthdate, contact))
            conn.commit()
            return cursor.lastrowid

    def get_residents(self, search_query=None):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if search_query:
                cursor.execute("SELECT * FROM residents WHERE name LIKE ? OR address LIKE ?", 
                               (f'%{search_query}%', f'%{search_query}%'))
            else:
                cursor.execute("SELECT * FROM residents")
            return cursor.fetchall()

    def update_resident(self, resident_id, name, address, birthdate, contact):
        if self.resident_exists(name, ignore_id=resident_id):
            raise ValueError(f"Another resident with name '{name}' already exists.")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE residents 
                SET name=?, address=?, birthdate=?, contact=?
                WHERE resident_id=?
            ''', (name.strip(), address.strip(), birthdate.strip(), contact.strip(), resident_id))
            conn.commit()

    def delete_resident(self, resident_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM residents WHERE resident_id=?", (resident_id,))
            conn.commit()

    # CRUD for Certificates
    def add_certificate(self, resident_id, cert_type, issue_date):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO certificates (resident_id, type, issue_date)
                VALUES (?, ?, ?)
            ''', (resident_id, cert_type, issue_date))
            conn.commit()

    def get_certificates(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT c.certificate_id, r.name, c.type, c.issue_date, c.resident_id
                FROM certificates c
                JOIN residents r ON c.resident_id = r.resident_id
            ''')
            return cursor.fetchall()

    def update_certificate(self, cert_id, resident_id, cert_type, issue_date):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE certificates SET resident_id=?, type=?, issue_date=?
                WHERE certificate_id=?
            ''', (resident_id, cert_type, issue_date, cert_id))
            conn.commit()

    def delete_certificate(self, cert_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM certificates WHERE certificate_id=?", (cert_id,))
            conn.commit()

    # CRUD for Complaints
    def add_complaint(self, resident_id, description, date_reported, status="Pending"):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO complaints (resident_id, description, date_reported, status)
                VALUES (?, ?, ?, ?)
            ''', (resident_id, description, date_reported, status))
            conn.commit()

    def get_complaints(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT comp.complaint_id, r.name, comp.description, comp.date_reported, comp.status, comp.resident_id
                FROM complaints comp
                JOIN residents r ON comp.resident_id = r.resident_id
            ''')
            return cursor.fetchall()

    def update_complaint(self, complaint_id, resident_id, description, date_reported, status):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE complaints SET resident_id=?, description=?, date_reported=?, status=?
                WHERE complaint_id=?
            ''', (resident_id, description, date_reported, status, complaint_id))
            conn.commit()

    def delete_complaint(self, complaint_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM complaints WHERE complaint_id=?", (complaint_id,))
            conn.commit()

    # CRUD for Service Requests
    def add_service_request(self, resident_id, service_type, date_requested):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO service_requests (resident_id, service_type, date_requested)
                VALUES (?, ?, ?)
            ''', (resident_id, service_type, date_requested))
            conn.commit()

    def get_service_requests(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT s.request_id, r.name, s.service_type, s.date_requested, s.resident_id
                FROM service_requests s
                JOIN residents r ON s.resident_id = r.resident_id
            ''')
            return cursor.fetchall()

    def update_service_request(self, request_id, resident_id, service_type, date_requested):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE service_requests SET resident_id=?, service_type=?, date_requested=?
                WHERE request_id=?
            ''', (resident_id, service_type, date_requested, request_id))
            conn.commit()

    def delete_service_request(self, request_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM service_requests WHERE request_id=?", (request_id,))
            conn.commit()

if __name__ == "__main__":
    # Test initialization
    db = DatabaseManager()
    print("Database initialized successfully.")
    # Quick test add
    rid = db.add_resident("Test Resident", "123 Street", "1990-01-01", "09123456789")
    print(f"Added test resident with ID: {rid}")
    residents = db.get_residents()
    print(f"Current residents: {residents}")
    db.delete_resident(rid)
    print("Test resident deleted.")

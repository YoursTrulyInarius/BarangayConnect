# BarangayConnect – Community Services & Records Management System

BarangayConnect is a modern, desktop-based information system designed for Philippine barangay offices. It replaces manual, paper-based record-keeping with a secure and efficient digital platform for managing resident profiles, certificates, complaints, and service requests.

## 🚀 System Overview

The system provides a unified dashboard to monitor community statistics and dedicated modules for different barangay services. It focuses on data integrity, input validation, and user accessibility.

### Key Features
- **Dashboard**: Real-time statistics of total residents, certificates issued, and active complaints.
- **Resident Management**: Full CRUD (Create, Read, Update, Delete) operations with duplication prevention and smart name normalization (ignores middle initials).
- **Certificate Issuance**: Easily issue and track Barangay Clearances, Indigency, and Residency certificates.
- **Complaint Logging**: Record and monitor the status of community complaints (Pending, Resolved, etc.).
- **Service Requests**: Log and manage requests for health checkups, financial aid, and permits.
- **Advanced Search**: Real-time filtering across all modules.
- **Multi-Delete**: Support for bulk deletion of records to save time.

---

## 📊 System Flowchart

```mermaid
graph TD
    A[Start Application] --> B[Sidebar Navigation]
    
    B --> C[Dashboard]
    B --> D[Residents]
    B --> E[Certificates]
    B --> F[Complaints]
    B --> G[Service Requests]
    
    C --> C1[View Stats]
    
    D --> D1[Search/Filter]
    D --> D2[Add New Resident]
    D --> D3[Edit/Delete Selected]
    
    E --> E1[Issue New Certificate]
    E --> E2[Link to Resident]
    E --> E3[Update/Delete]
    
    F --> F1[File New Complaint]
    F --> F2[Track Status]
    F --> F3[Update/Delete]
    
    G --> G1[Log New Request]
    G --> G2[Update/Delete]
    
    D2 & D3 & E1 & E3 & F1 & F3 & G1 & G2 --> H[(SQLite Database)]
    H --> C1
```

---

## 🛠️ Step-by-Step Process

1. **Launch**: Open the application via the Python terminal.
2. **Dashboard**: Upon opening, the Dashboard provides a quick summary of the current records.
3. **Adding Residents**: Navigate to the "Residents" tab to register community members. (The system will automatically format birthdates and validate contact numbers).
4. **Managing Services**: 
   - To issue a certificate or file a complaint, ensure the resident is already registered.
   - Select the resident from the dropdown menu in the respective module forms.
5. **Searching**: Use the search bar at the top of each list to find specific records instantly.
6. **Editing/Deleting**: Select one or more rows from the table and use the action buttons at the bottom.

---

## 💻 Tech Stack

- **Language**: Python 3.x
- **GUI Framework**: Tkinter (built-in)
- **Database**: SQLite3 (built-in)
- **Styling**: Flat UI Design (Primary: Blue, Secondary: White/Slate, Accent: Bright Blue)

---

## 📥 Installation and Setup

### Prerequisites
- Python 3.x installed on your system.

### How to Run
1. **Clone/Download** the project folder to your local machine.
2. **Open a terminal** (Command Prompt or PowerShell) in the project directory.
3. **Run the application**:
   ```bash
   python main.py
   ```

### Library Requirements
This system uses Python's **standard libraries**, meaning you normally don't need to install external packages.
- `tkinter`: For the graphical user interface.
- `sqlite3`: For the database management.
- `datetime`: For timestamping and date formatting.

---

## ⚖️ Validation Rules
- **Names**: Case-insensitive duplicate check (ignores middle initials like "C.").
- **Contact**: Must be exactly 11 digits (numeric only).
- **Birthdate**: Automatically converts various formats (e.g., `2006/05/11/`) into `MONTH DD YYYY` (e.g., `MAY 11 2006`).

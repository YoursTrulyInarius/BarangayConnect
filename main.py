import tkinter as tk
from tkinter import ttk, messagebox
from database_manager import DatabaseManager
from datetime import datetime

# Color Palette (3 colors)
PRIMARY_COLOR = "#1e3a8a"      # Navy Blue
SECONDARY_COLOR = "#f8fafc"    # Off-white / Light Background
ACCENT_COLOR = "#2563eb"       # Complementary Blue

class BarangayConnectApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BarangayConnect – Community Services & Records Management")
        self.root.geometry("1100x700")
        self.root.configure(bg=SECONDARY_COLOR)
        
        self.db = DatabaseManager()
        
        self.setup_styles()
        self.create_sidebar()
        self.main_container = tk.Frame(self.root, bg=SECONDARY_COLOR)
        self.main_container.pack(side="right", fill="both", expand=True)
        
        self.frames = {}
        for F in (DashboardView, ResidentsView, CertificatesView, ComplaintsView, ServiceRequestsView):
            page_name = F.__name__
            frame = F(parent=self.main_container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")
        
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)
        
        self.show_frame("DashboardView")

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        # Treeview Styling
        style.configure("Treeview", 
                        background="white", 
                        foreground="black", 
                        rowheight=40, 
                        fieldbackground="white",
                        font=("Segoe UI", 12))
        style.map("Treeview", background=[("selected", ACCENT_COLOR)])
        style.configure("Treeview.Heading", font=("Segoe UI", 13, "bold"), background=SECONDARY_COLOR)
        
        # Button Styling
        style.configure("Primary.TButton", 
                        font=("Segoe UI", 12, "bold"), 
                        foreground="white", 
                        background=PRIMARY_COLOR,
                        borderwidth=0)
        style.map("Primary.TButton", background=[("active", ACCENT_COLOR)])

        style.configure("Accent.TButton", 
                        font=("Segoe UI", 12, "bold"), 
                        foreground="white", 
                        background=ACCENT_COLOR,
                        padding=15,
                        borderwidth=0)
        
        style.configure("Delete.TButton", 
                        font=("Segoe UI", 12, "bold"), 
                        foreground="white", 
                        background="#dc2626", # Red for delete
                        padding=15,
                        borderwidth=0)
        
    def create_sidebar(self):
        sidebar = tk.Frame(self.root, bg=PRIMARY_COLOR, width=250)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        title_label = tk.Label(sidebar, text="BarangayConnect", bg=PRIMARY_COLOR, fg="white", 
                               font=("Segoe UI", 22, "bold"), pady=40)
        title_label.pack()
        
        buttons = [
            ("Dashboard", "DashboardView"),
            ("Residents", "ResidentsView"),
            ("Certificates", "CertificatesView"),
            ("Complaints", "ComplaintsView"),
            ("Service Requests", "ServiceRequestsView"),
        ]
        
        for text, view in buttons:
            btn = tk.Button(sidebar, text=text, bg=PRIMARY_COLOR, fg="white", 
                            font=("Segoe UI", 15), bd=0, padx=20, pady=20, 
                            anchor="w", cursor="hand2",
                            activebackground=ACCENT_COLOR, activeforeground="white",
                            command=lambda v=view: self.show_frame(v))
            btn.pack(fill="x")
            
        footer = tk.Label(sidebar, text="v1.0 - Offline System", bg=PRIMARY_COLOR, fg="#cbd5e1", 
                          font=("Segoe UI", 9), pady=20)
        footer.pack(side="bottom")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        if hasattr(frame, "refresh"):
            frame.refresh()

class ViewFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=SECONDARY_COLOR)
        self.controller = controller
        self.db = controller.db

class DashboardView(ViewFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        label = tk.Label(self, text="Dashboard Overview", font=("Segoe UI", 28, "bold"), 
                         bg=SECONDARY_COLOR, fg=PRIMARY_COLOR, pady=50)
        label.pack()
        
        self.stats_frame = tk.Frame(self, bg=SECONDARY_COLOR)
        self.stats_frame.pack(fill="both", expand=True, padx=50)
        
        self.residents_card = self.create_stat_card("Total Residents", "0")
        self.certs_card = self.create_stat_card("Certificates Issued", "0")
        self.complaints_card = self.create_stat_card("Active Complaints", "0")

    def create_stat_card(self, title, value):
        card = tk.Frame(self.stats_frame, bg="white", highlightbackground="#e2e8f0", 
                        highlightthickness=1, padx=40, pady=40)
        card.pack(side="left", padx=20, fill="both", expand=True)
        
        lbl_title = tk.Label(card, text=title, font=("Segoe UI", 14), bg="white", fg="#64748b")
        lbl_title.pack()
        
        lbl_val = tk.Label(card, text=value, font=("Segoe UI", 32, "bold"), bg="white", fg=PRIMARY_COLOR)
        lbl_val.pack(pady=15)
        
        return lbl_val

    def refresh(self):
        res_count = len(self.db.get_residents())
        certs_count = len(self.db.get_certificates())
        complaints_count = len([c for c in self.db.get_complaints() if c[4] == 'Pending'])
        
        self.residents_card.config(text=str(res_count))
        self.certs_card.config(text=str(certs_count))
        self.complaints_card.config(text=str(complaints_count))

class ResidentsView(ViewFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        header = tk.Frame(self, bg=SECONDARY_COLOR, pady=20, padx=30)
        header.pack(fill="x")
        
        tk.Label(header, text="Resident Management", font=("Segoe UI", 24, "bold"), 
                 bg=SECONDARY_COLOR, fg=PRIMARY_COLOR).pack(side="left")
        
        btn_add = ttk.Button(header, text="+ Add Resident", style="Primary.TButton", 
                             command=self.open_add_window)
        btn_add.pack(side="right")
        
        # Search Area
        search_frame = tk.Frame(self, bg=SECONDARY_COLOR, padx=30, pady=10)
        search_frame.pack(fill="x")
        tk.Label(search_frame, text="Search:", font=("Segoe UI", 13), bg=SECONDARY_COLOR).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda n, i, m: self.refresh())
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 13), width=50)
        search_entry.pack(side="left", padx=10)

        # Table
        table_frame = tk.Frame(self, bg="white", padx=30, pady=20)
        table_frame.pack(fill="both", expand=True)
        
        columns = ("ID", "Name", "Address", "Birthdate", "Contact")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="extended")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        
        # Hide the ID column
        self.tree["displaycolumns"] = ("Name", "Address", "Birthdate", "Contact")
        
        self.tree.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Context Menu / Actions Area
        actions_frame = tk.Frame(self, bg=SECONDARY_COLOR, padx=30, pady=20)
        actions_frame.pack(fill="x")
        ttk.Button(actions_frame, text="Edit Selected", style="Accent.TButton", command=self.open_edit_window).pack(side="left", padx=10)
        ttk.Button(actions_frame, text="Delete Selected", style="Delete.TButton", command=self.delete_resident).pack(side="left", padx=10)

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        query = self.search_var.get()
        residents = self.db.get_residents(query if query else None)
        for row in residents:
            self.tree.insert("", "end", values=row)

    def open_add_window(self):
        self.resident_form()

    def open_edit_window(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a resident to edit.")
            return
        # If multiple selected, only edit the first one
        values = self.tree.item(selected[0])['values']
        self.resident_form(values)

    def resident_form(self, data=None):
        win = tk.Toplevel(self)
        win.title("Add Resident" if not data else "Edit Resident")
        win.geometry("500x700")
        win.configure(bg=SECONDARY_COLOR, padx=30, pady=30)
        win.transient(self.controller.root)
        win.grab_set()

        fields = [("Name", "name"), ("Address", "address"), ("Birthdate (YYYY-MM-DD)", "birthdate"), ("Contact", "contact")]
        entries = {}
        
        # Validation for Contact
        vcmd = (win.register(self.validate_contact), '%P')

        for i, (label, key) in enumerate(fields):
            tk.Label(win, text=label, bg=SECONDARY_COLOR, font=("Segoe UI", 13)).pack(anchor="w", pady=(15, 0))
            if key == "contact":
                entry = tk.Entry(win, font=("Segoe UI", 14), width=40, validate='key', validatecommand=vcmd)
            else:
                entry = tk.Entry(win, font=("Segoe UI", 14), width=40)
            entry.pack(pady=8)
            if data:
                entry.insert(0, data[i+1])
            entries[key] = entry
            
        def save():
            vals = {k: v.get().strip() for k, v in entries.items()}
            if not all(vals.values()):
                messagebox.showerror("Error", "All fields are required.")
                return

            # Validate and Format Birthdate
            # Attempt to parse YYYY/MM/DD or YYYY-MM-DD or MONTH DD YYYY
            raw_date = vals['birthdate'].rstrip('/')
            try:
                # Support multiple separators and already-formatted dates
                for fmt in ("%Y/%m/%d", "%Y-%m-%d", "%m/%d/%Y", "%Y %m %d", "%B %d %Y"):
                    try:
                        dt = datetime.strptime(raw_date, fmt)
                        vals['birthdate'] = dt.strftime("%B %d %Y").upper()
                        break
                    except ValueError:
                        continue
                else:
                    # If no format matched
                    raise ValueError("Invalid date format")
            except Exception:
                messagebox.showerror("Error", "Invalid Birthdate. Please use YYYY/MM/DD format.")
                return

            # Validate Contact (Already restricted by vcmd, but double check on save)
            contact = vals['contact']
            if len(contact) != 11 or not contact.isdigit():
                messagebox.showerror("Error", "Contact number must be exactly 11 digits.")
                return

            try:
                if data:
                    self.db.update_resident(data[0], vals['name'], vals['address'], vals['birthdate'], vals['contact'])
                else:
                    self.db.add_resident(vals['name'], vals['address'], vals['birthdate'], vals['contact'])
                
                win.destroy()
                self.refresh()
            except ValueError as e:
                messagebox.showerror("Error", str(e))

        ttk.Button(win, text="Save Changes", style="Accent.TButton", command=save).pack(pady=30, fill="x")

    def validate_contact(self, P):
        if len(P) > 11:
            return False
        if P == "" or P.isdigit():
            return True
        return False

    def delete_resident(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select record(s) to delete.")
            return
            
        count = len(selected)
        msg = f"Delete {count} record(s)? This will also delete related certificates and complaints." if count > 1 else "Delete this resident record?"
        
        if messagebox.askyesno("Confirm", msg):
            for item in selected:
                res_id = self.tree.item(item)['values'][0]
                self.db.delete_resident(res_id)
            self.refresh()
            messagebox.showinfo("Success", f"Successfully deleted {count} record(s).")

# Placeholder Classes for other views - will implement details next
class CertificatesView(ViewFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        header = tk.Frame(self, bg=SECONDARY_COLOR, pady=20, padx=30)
        header.pack(fill="x")
        tk.Label(header, text="Certificates Issued", font=("Segoe UI", 24, "bold"), 
                 bg=SECONDARY_COLOR, fg=PRIMARY_COLOR).pack(side="left")
        
        btn_add = ttk.Button(header, text="+ Issue Certificate", style="Primary.TButton", 
                             command=self.open_add_window)
        btn_add.pack(side="right")
        
        table_frame = tk.Frame(self, bg="white", padx=30, pady=20)
        table_frame.pack(fill="both", expand=True)
        
        columns = ("ID", "Resident", "Type", "Issue Date", "ResidentID")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="extended")
        for col in columns:
            self.tree.heading(col, text=col)
        
        # Hide columns
        self.tree["displaycolumns"] = ("Resident", "Type", "Issue Date")
        
        self.tree.pack(side="left", fill="both", expand=True)

        # Actions Area
        actions_frame = tk.Frame(self, bg=SECONDARY_COLOR, padx=30, pady=20)
        actions_frame.pack(fill="x")
        ttk.Button(actions_frame, text="Edit Selected", style="Accent.TButton", command=self.open_edit_window).pack(side="left", padx=10)
        ttk.Button(actions_frame, text="Delete Selected", style="Delete.TButton", command=self.delete_certificate).pack(side="left", padx=10)

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in self.db.get_certificates():
            self.tree.insert("", "end", values=row)

    def open_add_window(self):
        self.certificate_form()

    def open_edit_window(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a certificate to edit.")
            return
        values = self.tree.item(selected[0])['values']
        self.certificate_form(values)

    def certificate_form(self, data=None):
        residents = self.db.get_residents()
        if not residents:
            messagebox.showwarning("Warning", "No residents found. Add a resident first.")
            return
            
        win = tk.Toplevel(self)
        win.title("Issue Certificate" if not data else "Edit Certificate")
        win.geometry("500x500")
        win.configure(bg=SECONDARY_COLOR, padx=30, pady=30)
        
        tk.Label(win, text="Select Resident", bg=SECONDARY_COLOR, font=("Segoe UI", 12)).pack(anchor="w")
        res_names = [f"{r[0]} - {r[1]}" for r in residents]
        
        # Find index for resident if editing
        initial_val = res_names[0]
        if data:
            for n in res_names:
                if n.startswith(str(data[4])):
                    initial_val = n
                    break

        res_var = tk.StringVar(value=initial_val)
        res_dropdown = ttk.Combobox(win, textvariable=res_var, values=res_names, state="readonly", width=45)
        res_dropdown.pack(pady=10)
        
        tk.Label(win, text="Certificate Type", bg=SECONDARY_COLOR, font=("Segoe UI", 12)).pack(anchor="w", pady=(15,0))
        type_var = tk.StringVar(value=data[2] if data else "Barangay Clearance")
        type_dropdown = ttk.Combobox(win, textvariable=type_var, values=["Barangay Clearance", "Indigency", "Residency"], state="readonly", width=45)
        type_dropdown.pack(pady=10)
        
        def save():
            res_id = res_var.get().split(" - ")[0]
            if data:
                self.db.update_certificate(data[0], res_id, type_var.get(), data[3])
            else:
                self.db.add_certificate(res_id, type_var.get(), datetime.now().strftime("%Y-%m-%d"))
            win.destroy()
            self.refresh()
            
        ttk.Button(win, text="Save Changes", style="Accent.TButton", command=save).pack(pady=30, fill="x")

    def delete_certificate(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select record(s) to delete.")
            return
        count = len(selected)
        if messagebox.askyesno("Confirm", f"Delete {count} certificate record(s)?"):
            for item in selected:
                cert_id = self.tree.item(item)['values'][0]
                self.db.delete_certificate(cert_id)
            self.refresh()
            messagebox.showinfo("Success", f"Successfully deleted {count} record(s).")

class ComplaintsView(ViewFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        header = tk.Frame(self, bg=SECONDARY_COLOR, pady=20, padx=30)
        header.pack(fill="x")
        tk.Label(header, text="Complaints Management", font=("Segoe UI", 24, "bold"), 
                 bg=SECONDARY_COLOR, fg=PRIMARY_COLOR).pack(side="left")
        
        btn_add = ttk.Button(header, text="+ File Complaint", style="Primary.TButton", 
                             command=self.open_add_window)
        btn_add.pack(side="right")
        
        table_frame = tk.Frame(self, bg="white", padx=30, pady=20)
        table_frame.pack(fill="both", expand=True)
        
        columns = ("ID", "Complainant", "Description", "Date", "Status", "ResidentID")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="extended")
        for col in columns:
            self.tree.heading(col, text=col)
        
        # Hide columns
        self.tree["displaycolumns"] = ("Complainant", "Description", "Date", "Status")
        
        self.tree.pack(side="left", fill="both", expand=True)

        # Actions Area
        actions_frame = tk.Frame(self, bg=SECONDARY_COLOR, padx=30, pady=20)
        actions_frame.pack(fill="x")
        ttk.Button(actions_frame, text="Edit Selected", style="Accent.TButton", command=self.open_edit_window).pack(side="left", padx=10)
        ttk.Button(actions_frame, text="Delete Selected", style="Delete.TButton", command=self.delete_complaint).pack(side="left", padx=10)

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in self.db.get_complaints():
            self.tree.insert("", "end", values=row)

    def open_add_window(self):
        self.complaint_form()

    def open_edit_window(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a complaint to edit.")
            return
        values = self.tree.item(selected[0])['values']
        self.complaint_form(values)

    def complaint_form(self, data=None):
        residents = self.db.get_residents()
        if not residents:
            messagebox.showwarning("Warning", "No residents found. Add a resident first.")
            return
            
        win = tk.Toplevel(self)
        win.title("File Complaint" if not data else "Edit Complaint")
        win.geometry("500x700")
        win.configure(bg=SECONDARY_COLOR, padx=30, pady=30)
        
        tk.Label(win, text="Select Complainant", bg=SECONDARY_COLOR, font=("Segoe UI", 12)).pack(anchor="w")
        res_names = [f"{r[0]} - {r[1]}" for r in residents]
        
        initial_res = res_names[0]
        if data:
            for n in res_names:
                if n.startswith(str(data[5])):
                    initial_res = n
                    break

        res_var = tk.StringVar(value=initial_res)
        ttk.Combobox(win, textvariable=res_var, values=res_names, state="readonly", width=45).pack(pady=10)
        
        tk.Label(win, text="Description", bg=SECONDARY_COLOR, font=("Segoe UI", 12)).pack(anchor="w", pady=(15,0))
        desc_text = tk.Text(win, height=8, width=45, font=("Segoe UI", 12))
        desc_text.pack(pady=10)
        if data:
            desc_text.insert("1.0", data[2])
            
        tk.Label(win, text="Status", bg=SECONDARY_COLOR, font=("Segoe UI", 12)).pack(anchor="w", pady=(15,0))
        status_var = tk.StringVar(value=data[4] if data else "Pending")
        ttk.Combobox(win, textvariable=status_var, values=["Pending", "Scheduled", "Resolved", "Dismissed"], state="readonly", width=45).pack(pady=10)
        
        def save():
            res_id = res_var.get().split(" - ")[0]
            if data:
                self.db.update_complaint(data[0], res_id, desc_text.get("1.0", "end-1c"), data[3], status_var.get())
            else:
                self.db.add_complaint(res_id, desc_text.get("1.0", "end-1c"), datetime.now().strftime("%Y-%m-%d"))
            win.destroy()
            self.refresh()
            
        ttk.Button(win, text="Save Changes", style="Accent.TButton", command=save).pack(pady=30, fill="x")

    def delete_complaint(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select record(s) to delete.")
            return
        count = len(selected)
        if messagebox.askyesno("Confirm", f"Delete {count} complaint record(s)?"):
            for item in selected:
                comp_id = self.tree.item(item)['values'][0]
                self.db.delete_complaint(comp_id)
            self.refresh()
            messagebox.showinfo("Success", f"Successfully deleted {count} record(s).")

class ServiceRequestsView(ViewFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        header = tk.Frame(self, bg=SECONDARY_COLOR, pady=20, padx=30)
        header.pack(fill="x")
        tk.Label(header, text="Service Requests", font=("Segoe UI", 24, "bold"), 
                 bg=SECONDARY_COLOR, fg=PRIMARY_COLOR).pack(side="left")
        
        btn_add = ttk.Button(header, text="+ Log Request", style="Primary.TButton", 
                             command=self.open_add_window)
        btn_add.pack(side="right")
        
        table_frame = tk.Frame(self, bg="white", padx=30, pady=20)
        table_frame.pack(fill="both", expand=True)
        
        columns = ("ID", "Resident", "Service Type", "Date", "ResidentID")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="extended")
        for col in columns:
            self.tree.heading(col, text=col)
        
        # Hide columns
        self.tree["displaycolumns"] = ("Resident", "Service Type", "Date")
        
        self.tree.pack(side="left", fill="both", expand=True)

        # Actions Area
        actions_frame = tk.Frame(self, bg=SECONDARY_COLOR, padx=30, pady=20)
        actions_frame.pack(fill="x")
        ttk.Button(actions_frame, text="Edit Selected", style="Accent.TButton", command=self.open_edit_window).pack(side="left", padx=10)
        ttk.Button(actions_frame, text="Delete Selected", style="Delete.TButton", command=self.delete_request).pack(side="left", padx=10)

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in self.db.get_service_requests():
            self.tree.insert("", "end", values=row)

    def open_add_window(self):
        self.request_form()

    def open_edit_window(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a request to edit.")
            return
        values = self.tree.item(selected[0])['values']
        self.request_form(values)

    def request_form(self, data=None):
        residents = self.db.get_residents()
        if not residents:
            messagebox.showwarning("Warning", "No residents found. Add a resident first.")
            return
            
        win = tk.Toplevel(self)
        win.title("Log Service Request" if not data else "Edit Service Request")
        win.geometry("500x500")
        win.configure(bg=SECONDARY_COLOR, padx=30, pady=30)
        
        tk.Label(win, text="Select Resident", bg=SECONDARY_COLOR, font=("Segoe UI", 12)).pack(anchor="w")
        res_names = [f"{r[0]} - {r[1]}" for r in residents]
        
        initial_res = res_names[0]
        if data:
            for n in res_names:
                if n.startswith(str(data[4])):
                    initial_res = n
                    break

        res_var = tk.StringVar(value=initial_res)
        ttk.Combobox(win, textvariable=res_var, values=res_names, state="readonly", width=45).pack(pady=10)
        
        tk.Label(win, text="Service Type", bg=SECONDARY_COLOR, font=("Segoe UI", 12)).pack(anchor="w", pady=(15,0))
        service_var = tk.StringVar(value=data[2] if data else "Health Checkup")
        ttk.Combobox(win, textvariable=service_var, values=["Health Checkup", "Financial Aid", "Building Permit", "Business Permit"], state="readonly", width=45).pack(pady=10)
        
        def save():
            res_id = res_var.get().split(" - ")[0]
            if data:
                self.db.update_service_request(data[0], res_id, service_var.get(), data[3])
            else:
                self.db.add_service_request(res_id, service_var.get(), datetime.now().strftime("%Y-%m-%d"))
            win.destroy()
            self.refresh()
            
        ttk.Button(win, text="Save Changes", style="Accent.TButton", command=save).pack(pady=30, fill="x")

    def delete_request(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select record(s) to delete.")
            return
        count = len(selected)
        if messagebox.askyesno("Confirm", f"Delete {count} service request record(s)?"):
            for item in selected:
                req_id = self.tree.item(item)['values'][0]
                self.db.delete_service_request(req_id)
            self.refresh()
            messagebox.showinfo("Success", f"Successfully deleted {count} record(s).")

if __name__ == "__main__":
    root = tk.Tk()
    app = BarangayConnectApp(root)
    root.mainloop()

import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import Error
from datetime import datetime

class TravelSystem:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Tour & Travel Management System")
        self.root.geometry("1200x700")
        self.root.configure(bg="#F7FFF2")

        style = ttk.Style()
        style.configure("TLabel", font=("Helvetica", 11))
        style.configure("TButton", font=("Helvetica", 11))
        style.configure("TCombobox", font=("Helvetica", 11))
        style.configure("Treeview.Heading", font=("Helvetica", 11, "bold"))

        self.db = self.connect_db()
        self.current_user = None
        self.current_role = None
        self.current_username = None

        self.create_landing_ui()

    def connect_db(self):
        try:
            return mysql.connector.connect(
                host='localhost',
                user='root',
                password='',
                database='tour_and_travel'
            )
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to connect: {e}")
            return None

    def create_landing_ui(self):
        self.clear_window()

        landing_frame = ttk.Frame(self.root)
        landing_frame.pack(expand=True)

        ttk.Label(landing_frame, text="Tour & Travel", font=("Helvetica", 22, "bold"), foreground="#6CA60A").pack(pady=20)
        ttk.Label(landing_frame, text="Welcome to Tour & Travel Management System", font=("Helvetica", 14), foreground="#6CA60A").pack(pady=10)

        ttk.Button(landing_frame, text="Login as Traveler", command=lambda: self.create_login_ui('traveler')).pack(pady=10)
        ttk.Button(landing_frame, text="Login as Guide", command=lambda: self.create_login_ui('guide')).pack(pady=10)

        ttk.Button(self.root, text="Admin Login", command=lambda: self.create_login_ui('admin')).place(relx=1, x=-10, y=10, anchor='ne')

    def create_login_ui(self, role):
        self.clear_window()

        login_frame = ttk.LabelFrame(self.root, text=f"{role.capitalize()} Login", padding=20)
        login_frame.pack(pady=100, padx=200, fill="both", expand=True)

        ttk.Label(login_frame, text="Email:").grid(row=0, column=0, padx=5, pady=5)
        self.login_email = ttk.Entry(login_frame, width=30)
        self.login_email.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(login_frame, text="Password:").grid(row=1, column=0, padx=5, pady=5)
        self.login_password = ttk.Entry(login_frame, width=30, show="*")
        self.login_password.grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(login_frame, text="Login", command=lambda: self.authenticate(role)).grid(row=2, column=1, pady=10)

        if role == 'traveler':
            ttk.Button(login_frame, text="Register as Traveler", command=self.show_register).grid(row=3, column=1)

        ttk.Button(login_frame, text="Back", command=self.create_landing_ui).grid(row=4, column=1, pady=10)

    def authenticate(self, role):
        email = self.login_email.get()
        password = self.login_password.get()

        if not all([email, password]):
            messagebox.showwarning("Warning", "All fields are required")
            return

        try:
            cursor = self.db.cursor()
            if role == 'admin':
                cursor.execute("SELECT user_id, name FROM Users WHERE email=%s AND password=%s AND role IS NULL", 
                              (email, password))
            else:
                cursor.execute("SELECT user_id, name FROM Users WHERE email=%s AND password=%s AND role=%s", 
                              (email, password, role))
            user = cursor.fetchone()

            if user:
                self.current_user = user[0]
                self.current_username = user[1]
                self.current_role = role
                messagebox.showinfo("Success", f"Welcome {user[1]}!")
                self.show_dashboard()
            else:
                messagebox.showerror("Error", "Invalid credentials or role")
        except Error as e:
            messagebox.showerror("Error", f"Login failed: {e}")

    def show_register(self):
        self.clear_window()

        reg_frame = ttk.LabelFrame(self.root, text="Traveler Registration", padding=20)
        reg_frame.pack(pady=50, padx=200, fill="both", expand=True)

        fields = ["Name:", "Email:", "Password:", "Phone:"]
        self.reg_entries = []

        for i, field in enumerate(fields):
            ttk.Label(reg_frame, text=field).grid(row=i, column=0, padx=5, pady=5)
            entry = ttk.Entry(reg_frame, width=30)
            entry.grid(row=i, column=1, padx=5, pady=5)
            if field == "Password:":
                entry.config(show="*")
            self.reg_entries.append(entry)

        ttk.Button(reg_frame, text="Register", command=self.register_traveler).grid(row=len(fields), column=1, pady=10)
        ttk.Button(reg_frame, text="Back", command=self.create_landing_ui).grid(row=len(fields)+1, column=1)

    def register_traveler(self):
        name, email, password, phone = (entry.get() for entry in self.reg_entries)

        if not all([name, email, password, phone]):
            messagebox.showwarning("Warning", "All fields are required")
            return

        try:
            cursor = self.db.cursor()
            cursor.execute("INSERT INTO Users (name, email, password, phone, role) VALUES (%s, %s, %s, %s, 'traveler')", 
                          (name, email, password, phone))
            self.db.commit()
            messagebox.showinfo("Success", "Registration successful! Please login.")
            self.create_login_ui('traveler')
        except Error as e:
            messagebox.showerror("Error", f"Registration failed: {e}")

    def show_dashboard(self):
        self.clear_window()
        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=10, pady=5)
        ttk.Label(header, text=f"Logged in as {self.current_role.capitalize()}: {self.current_username}", 
                 font=('Helvetica', 12, 'bold')).pack(side="left")
        ttk.Button(header, text="Logout", command=self.create_landing_ui).pack(side="right")

        if self.current_role == "admin":
            self.admin_dashboard()
        elif self.current_role == "guide":
            self.guide_dashboard()
        else:
            self.traveler_dashboard()

    def traveler_dashboard(self):
        notebook = ttk.Notebook(self.root)

        browse_tab = ttk.Frame(notebook)
        self.create_traveler_browse_ui(browse_tab)

        bookings_tab = ttk.Frame(notebook)
        self.create_traveler_bookings_ui(bookings_tab)

        notebook.add(browse_tab, text="Browse & Book Packages")
        notebook.add(bookings_tab, text="My Bookings")
        notebook.pack(expand=True, fill="both", padx=10, pady=10)

    def create_traveler_browse_ui(self, parent):
        ttk.Label(parent, text="Available Packages", font=("Helvetica", 13, "bold")).pack(pady=10)
        
        columns = ("Package ID", "Title", "Description", "Price", "Guide")
        self.package_tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)

        for col in columns:
            self.package_tree.heading(col, text=col)
            self.package_tree.column(col, width=150)
        self.package_tree.pack(pady=10, padx=10, fill="both", expand=True)

        ttk.Button(parent, text="Book Selected Package", command=self.book_selected_package).pack(pady=5)
        self.load_packages()

    def load_packages(self):
        try:
            cursor = self.db.cursor(dictionary=True)
            query = """
            SELECT p.package_id, p.title, p.description, p.price, u.name as guide_name 
            FROM Packages p
            JOIN Users u ON p.guide_id = u.user_id
            """
            cursor.execute(query)
            
            for item in self.package_tree.get_children():
                self.package_tree.delete(item)
                
            for package in cursor.fetchall():
                self.package_tree.insert('', tk.END, values=(
                    package['package_id'],
                    package['title'],
                    package['description'],
                    f"${package['price']:.2f}",
                    package['guide_name']
                ))
        except Error as e:
            messagebox.showerror("Error", f"Could not load packages: {e}")

    def book_selected_package(self):
        selected = self.package_tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a package to book.")
            return

        package_id = self.package_tree.item(selected)['values'][0]
        try:
            cursor = self.db.cursor()
            booking_date = datetime.now().strftime('%Y-%m-%d')
            cursor.execute(
                "INSERT INTO Bookings (traveler_id, package_id, booking_date, status) VALUES (%s, %s, %s, 'confirmed')",
                (self.current_user, package_id, booking_date)
            )
            self.db.commit()
            messagebox.showinfo("Success", "Package booked successfully!")
            if hasattr(self, 'bookings_tree'):
                self.load_traveler_bookings()
        except Error as e:
            messagebox.showerror("Error", f"Booking failed: {e}")

    def create_traveler_bookings_ui(self, parent):
        ttk.Label(parent, text="My Bookings", font=("Helvetica", 13, "bold")).pack(pady=10)
        
        columns = ("Booking ID", "Package", "Guide", "Booking Date", "Status")
        self.bookings_tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)

        for col in columns:
            self.bookings_tree.heading(col, text=col)
            self.bookings_tree.column(col, width=150)
        self.bookings_tree.pack(pady=10, padx=10, fill="both", expand=True)

        ttk.Button(parent, text="Refresh", command=self.load_traveler_bookings).pack(pady=5)
        self.load_traveler_bookings()

    def load_traveler_bookings(self):
        try:
            cursor = self.db.cursor(dictionary=True)
            cursor.execute("""
            SELECT b.booking_id, p.title as package_title, u.name as guide_name, 
                   b.booking_date, b.status
            FROM Bookings b
            JOIN Packages p ON b.package_id = p.package_id
            JOIN Users u ON p.guide_id = u.user_id
            WHERE b.traveler_id = %s
            """, (self.current_user,))
            
            for item in self.bookings_tree.get_children():
                self.bookings_tree.delete(item)
                
            for booking in cursor.fetchall():
                self.bookings_tree.insert('', tk.END, values=(
                    booking['booking_id'],
                    booking['package_title'],
                    booking['guide_name'],
                    booking['booking_date'],
                    booking['status'].capitalize()
                ))
        except Error as e:
            messagebox.showerror("Error", f"Could not load bookings: {e}")

    def guide_dashboard(self):
        notebook = ttk.Notebook(self.root)

        package_tab = ttk.Frame(notebook)
        self.create_guide_packages_ui(package_tab)

        bookings_tab = ttk.Frame(notebook)
        self.create_guide_bookings_ui(bookings_tab)

        notebook.add(package_tab, text="Manage Packages")
        notebook.add(bookings_tab, text="My Package Bookings")
        notebook.pack(expand=True, fill="both", padx=10, pady=10)

    def create_guide_packages_ui(self, parent):
        form_frame = ttk.LabelFrame(parent, text="Create/Edit Package", padding=10)
        form_frame.pack(fill="x", padx=10, pady=10)

        ttk.Label(form_frame, text="Title:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.pkg_title = ttk.Entry(form_frame, width=30)
        self.pkg_title.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Description:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.pkg_desc = ttk.Entry(form_frame, width=30)
        self.pkg_desc.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Price:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.pkg_price = ttk.Entry(form_frame, width=30)
        self.pkg_price.grid(row=2, column=1, padx=5, pady=5)

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Save Package", command=self.save_package).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Clear Form", command=self.clear_package_form).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Delete Selected", command=self.delete_selected_package).pack(side="left", padx=5)

        list_frame = ttk.LabelFrame(parent, text="My Packages", padding=10)
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("ID", "Title", "Description", "Price")
        self.pkg_list = ttk.Treeview(list_frame, columns=columns, show="headings")
        
        for col in columns:
            self.pkg_list.heading(col, text=col)
            self.pkg_list.column(col, width=150)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.pkg_list.yview)
        self.pkg_list.configure(yscrollcommand=scrollbar.set)
        
        self.pkg_list.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.pkg_list.bind("<<TreeviewSelect>>", self.on_package_select)
        
        self.load_my_packages()

    def clear_package_form(self):
        self.pkg_title.delete(0, tk.END)
        self.pkg_desc.delete(0, tk.END)
        self.pkg_price.delete(0, tk.END)

    def on_package_select(self, event):
        selected = self.pkg_list.focus()
        if selected:
            item = self.pkg_list.item(selected)
            self.clear_package_form()
            self.pkg_title.insert(0, item['values'][1])
            self.pkg_desc.insert(0, item['values'][2])
            self.pkg_price.insert(0, item['values'][3])

    def save_package(self):
        title = self.pkg_title.get()
        description = self.pkg_desc.get()
        price = self.pkg_price.get()

        if not all([title, description, price]):
            messagebox.showwarning("Warning", "All fields are required")
            return

        try:
            price = float(price)
        except ValueError:
            messagebox.showwarning("Warning", "Price must be a number")
            return

        try:
            cursor = self.db.cursor()
            
            selected = self.pkg_list.focus()
            if selected:
                package_id = self.pkg_list.item(selected)['values'][0]
                cursor.execute(
                    "UPDATE Packages SET title=%s, description=%s, price=%s WHERE package_id=%s AND guide_id=%s",
                    (title, description, price, package_id, self.current_user))
            else:
                cursor.execute(
                    "INSERT INTO Packages (title, description, price, guide_id) VALUES (%s, %s, %s, %s)",
                    (title, description, price, self.current_user))
            
            self.db.commit()
            messagebox.showinfo("Success", "Package saved successfully")
            self.load_my_packages()
            self.clear_package_form()
        except Error as e:
            messagebox.showerror("Error", f"Failed to save package: {e}")

    def delete_selected_package(self):
        selected = self.pkg_list.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a package to delete")
            return

        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this package?"):
            return

        package_id = self.pkg_list.item(selected)['values'][0]
        try:
            cursor = self.db.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM Bookings WHERE package_id = %s", (package_id,))
            if cursor.fetchone()[0] > 0:
                messagebox.showwarning("Warning", "Cannot delete package with existing bookings")
                return
            
            cursor.execute("DELETE FROM Packages WHERE package_id = %s AND guide_id = %s", 
                          (package_id, self.current_user))
            self.db.commit()
            
            if cursor.rowcount > 0:
                messagebox.showinfo("Success", "Package deleted successfully")
                self.load_my_packages()
                self.clear_package_form()
            else:
                messagebox.showwarning("Warning", "Package not found or you don't have permission")
        except Error as e:
            messagebox.showerror("Error", f"Failed to delete package: {e}")

    def load_my_packages(self):
        try:
            cursor = self.db.cursor()
            cursor.execute("SELECT package_id, title, description, price FROM Packages WHERE guide_id = %s", 
                         (self.current_user,))
            
            for i in self.pkg_list.get_children():
                self.pkg_list.delete(i)
                
            for row in cursor.fetchall():
                self.pkg_list.insert('', tk.END, values=row)
        except Error as e:
            messagebox.showerror("Error", f"Could not load packages: {e}")

    def create_guide_bookings_ui(self, parent):
        ttk.Label(parent, text="Bookings for My Packages", font=("Helvetica", 13, "bold")).pack(pady=10)
        
        columns = ("Booking ID", "Traveler", "Package", "Booking Date", "Status")
        self.guide_bookings_tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)

        for col in columns:
            self.guide_bookings_tree.heading(col, text=col)
            self.guide_bookings_tree.column(col, width=150)
        self.guide_bookings_tree.pack(pady=10, padx=10, fill="both", expand=True)

        status_frame = ttk.Frame(parent)
        status_frame.pack(pady=5)
        
        ttk.Label(status_frame, text="Update Status:").pack(side="left")
        self.status_var = tk.StringVar()
        status_options = ttk.Combobox(status_frame, textvariable=self.status_var, 
                                     values=["confirmed", "completed", "cancelled"], state="readonly")
        status_options.pack(side="left", padx=5)
        
        ttk.Button(status_frame, text="Update", command=self.update_booking_status).pack(side="left")

        ttk.Button(parent, text="Refresh", command=self.load_guide_bookings).pack(pady=5)
        self.load_guide_bookings()

    def update_booking_status(self):
        selected = self.guide_bookings_tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a booking to update")
            return

        new_status = self.status_var.get()
        if not new_status:
            messagebox.showwarning("Warning", "Please select a status")
            return

        booking_id = self.guide_bookings_tree.item(selected)['values'][0]
        try:
            cursor = self.db.cursor()
            cursor.execute(
                "UPDATE Bookings SET status=%s WHERE booking_id=%s",
                (new_status, booking_id)
            )
            self.db.commit()
            messagebox.showinfo("Success", "Booking status updated successfully")
            self.load_guide_bookings()
        except Error as e:
            messagebox.showerror("Error", f"Failed to update booking status: {e}")

    def load_guide_bookings(self):
        try:
            cursor = self.db.cursor(dictionary=True)
            query = """
            SELECT b.booking_id, u.name as traveler_name, p.title as package_title, 
                   b.booking_date, b.status
            FROM Bookings b
            JOIN Packages p ON b.package_id = p.package_id
            JOIN Users u ON b.traveler_id = u.user_id
            WHERE p.guide_id = %s
            ORDER BY b.booking_date DESC
            """
            cursor.execute(query, (self.current_user,))
            
            for item in self.guide_bookings_tree.get_children():
                self.guide_bookings_tree.delete(item)
                
            for booking in cursor.fetchall():
                self.guide_bookings_tree.insert('', tk.END, values=(
                    booking['booking_id'],
                    booking['traveler_name'],
                    booking['package_title'],
                    booking['booking_date'],
                    booking['status'].capitalize()
                ))
        except Error as e:
            messagebox.showerror("Error", f"Could not load bookings: {e}")

    def admin_dashboard(self):
        notebook = ttk.Notebook(self.root)

        users_tab = ttk.Frame(notebook)
        self.create_admin_users_ui(users_tab)

        packages_tab = ttk.Frame(notebook)
        self.create_admin_packages_ui(packages_tab)

        bookings_tab = ttk.Frame(notebook)
        self.create_admin_bookings_ui(bookings_tab)

        notebook.add(users_tab, text="Users")
        notebook.add(packages_tab, text="Packages")
        notebook.add(bookings_tab, text="Bookings")
        notebook.pack(expand=True, fill="both", padx=10, pady=10)

    def create_admin_users_ui(self, parent):
        ttk.Label(parent, text="User Management", font=("Helvetica", 13, "bold")).pack(pady=10)
        
        columns = ("ID", "Name", "Email", "Phone", "Role")
        self.users_tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)

        for col in columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=150)
        self.users_tree.pack(pady=10, padx=10, fill="both", expand=True)

        ttk.Button(parent, text="Refresh", command=self.load_all_users).pack(pady=5)
        self.load_all_users()

    def load_all_users(self):
        try:
            cursor = self.db.cursor(dictionary=True)
            cursor.execute("SELECT user_id, name, email, phone, role FROM Users")
            
            for item in self.users_tree.get_children():
                self.users_tree.delete(item)
                
            for user in cursor.fetchall():
                role = user['role'] if user['role'] else "admin"
                self.users_tree.insert('', tk.END, values=(
                    user['user_id'],
                    user['name'],
                    user['email'],
                    user['phone'],
                    role.capitalize()
                ))
        except Error as e:
            messagebox.showerror("Error", f"Could not load users: {e}")

    def create_admin_packages_ui(self, parent):
        ttk.Label(parent, text="Package Management", font=("Helvetica", 13, "bold")).pack(pady=10)
        
        columns = ("ID", "Title", "Description", "Price", "Guide")
        self.admin_packages_tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)

        for col in columns:
            self.admin_packages_tree.heading(col, text=col)
            self.admin_packages_tree.column(col, width=150)
        self.admin_packages_tree.pack(pady=10, padx=10, fill="both", expand=True)

        ttk.Button(parent, text="Refresh", command=self.load_all_packages).pack(pady=5)
        self.load_all_packages()

    def load_all_packages(self):
        try:
            cursor = self.db.cursor(dictionary=True)
            query = """
            SELECT p.package_id, p.title, p.description, p.price, u.name as guide_name 
            FROM Packages p
            JOIN Users u ON p.guide_id = u.user_id
            """
            cursor.execute(query)
            
            for item in self.admin_packages_tree.get_children():
                self.admin_packages_tree.delete(item)
                
            for package in cursor.fetchall():
                self.admin_packages_tree.insert('', tk.END, values=(
                    package['package_id'],
                    package['title'],
                    package['description'],
                    f"${package['price']:.2f}",
                    package['guide_name']
                ))
        except Error as e:
            messagebox.showerror("Error", f"Could not load packages: {e}")

    def create_admin_bookings_ui(self, parent):
        ttk.Label(parent, text="Booking Management", font=("Helvetica", 13, "bold")).pack(pady=10)
        
        columns = ("ID", "Traveler", "Package", "Guide", "Booking Date", "Status")
        self.admin_bookings_tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)

        for col in columns:
            self.admin_bookings_tree.heading(col, text=col)
            self.admin_bookings_tree.column(col, width=150)
        self.admin_bookings_tree.pack(pady=10, padx=10, fill="both", expand=True)

        status_frame = ttk.Frame(parent)
        status_frame.pack(pady=5)
        
        ttk.Label(status_frame, text="Update Status:").pack(side="left")
        self.admin_status_var = tk.StringVar()
        status_options = ttk.Combobox(status_frame, textvariable=self.admin_status_var, 
                                    values=["confirmed", "completed", "cancelled"], state="readonly")
        status_options.pack(side="left", padx=5)
        
        ttk.Button(status_frame, text="Update", command=self.admin_update_booking_status).pack(side="left")

        ttk.Button(parent, text="Refresh", command=self.load_all_bookings).pack(pady=5)
        self.load_all_bookings()

    def admin_update_booking_status(self):
        selected = self.admin_bookings_tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a booking to update")
            return

        new_status = self.admin_status_var.get()
        if not new_status:
            messagebox.showwarning("Warning", "Please select a status")
            return

        booking_id = self.admin_bookings_tree.item(selected)['values'][0]
        try:
            cursor = self.db.cursor()
            cursor.execute(
                "UPDATE Bookings SET status=%s WHERE booking_id=%s",
                (new_status, booking_id)
            )
            self.db.commit()
            messagebox.showinfo("Success", "Booking status updated successfully")
            self.load_all_bookings()
        except Error as e:
            messagebox.showerror("Error", f"Failed to update booking status: {e}")

    def load_all_bookings(self):
        try:
            cursor = self.db.cursor(dictionary=True)
            query = """
            SELECT b.booking_id, t.name as traveler_name, p.title as package_title, 
                   g.name as guide_name, b.booking_date, b.status
            FROM Bookings b
            JOIN Packages p ON b.package_id = p.package_id
            JOIN Users t ON b.traveler_id = t.user_id
            JOIN Users g ON p.guide_id = g.user_id
            ORDER BY b.booking_date DESC
            """
            cursor.execute(query)
            
            for item in self.admin_bookings_tree.get_children():
                self.admin_bookings_tree.delete(item)
                
            for booking in cursor.fetchall():
                self.admin_bookings_tree.insert('', tk.END, values=(
                    booking['booking_id'],
                    booking['traveler_name'],
                    booking['package_title'],
                    booking['guide_name'],
                    booking['booking_date'],
                    booking['status'].capitalize()
                ))
        except Error as e:
            messagebox.showerror("Error", f"Could not load bookings: {e}")

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = TravelSystem()
    app.run()
import os
import customtkinter as ctk
import sqlite3
import smtplib
import ssl
import json
from datetime import datetime, timedelta
from email.message import EmailMessage

# --- Configuration ---
# Email settings are loaded from environment variables.
# Set these in a .env file or your system environment:
#   FLEET_EMAIL_SENDER=your_email@gmail.com
#   FLEET_EMAIL_PASSWORD=your_google_app_password
#   FLEET_EMAIL_RECEIVER=receiver@company.com
EMAIL_SENDER = os.environ.get("FLEET_EMAIL_SENDER", "")
EMAIL_PASSWORD = os.environ.get("FLEET_EMAIL_PASSWORD", "")
EMAIL_RECEIVER = os.environ.get("FLEET_EMAIL_RECEIVER", "")

# Database path (stored next to the script, not the working directory)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fleet_data.db")

# --- App Settings ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")


class FleetApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("FleetWatch")
        self.geometry("1050x650")

        self.init_db()

        # --- Layout ---
        # Sidebar (Inputs)
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")

        self.add_sidebar_label("Adauga o masina")
        self.entry_name = self.create_entry("Tipul")
        self.entry_plate = self.create_entry("Nr Inmatriculare (ex B99ABC)")

        self.add_sidebar_label("Datele de tip zi-luna-an")
        self.entry_ins = self.create_entry("Data Asigurarii")
        self.entry_itp = self.create_entry("Verificare ITP")
        self.entry_vig = self.create_entry("Vigneta")

        self.btn_add = ctk.CTkButton(self.sidebar, text="Adauga Vehicul", command=self.add_vehicle)
        self.btn_add.pack(pady=20)

        self.btn_export = ctk.CTkButton(
            self.sidebar, text="Export JSON Backup",
            fg_color="#2d6a4f", hover_color="#1b4332",
            command=self.export_json,
        )
        self.btn_export.pack(pady=5)

        self.lbl_status = ctk.CTkLabel(self.sidebar, text="", text_color="yellow", wraplength=200)
        self.lbl_status.pack(pady=5)

        # Main List Area
        self.main_frame = ctk.CTkScrollableFrame(self, label_text="Status Masini")
        self.main_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        # Load data and check for email alerts
        self.load_vehicles()
        self.check_email_alerts()

    def add_sidebar_label(self, text):
        ctk.CTkLabel(self.sidebar, text=text, font=("Arial", 14, "bold")).pack(pady=(15, 5))

    def create_entry(self, placeholder):
        entry = ctk.CTkEntry(self.sidebar, placeholder_text=placeholder, width=220)
        entry.pack(pady=5)
        return entry

    def init_db(self):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS vehicles
                     (id INTEGER PRIMARY KEY, name TEXT, plate TEXT,
                      ins_date TEXT, itp_date TEXT, vig_date TEXT)''')
        conn.commit()
        conn.close()

    def format_date_for_db(self, user_date):
        """Converts DD-MM-YYYY (user input) to YYYY-MM-DD (database storage)."""
        try:
            dt_obj = datetime.strptime(user_date, '%d-%m-%Y')
            return dt_obj.strftime('%Y-%m-%d')
        except ValueError:
            return None

    def format_date_for_display(self, db_date):
        """Converts YYYY-MM-DD (database) to DD-MM-YYYY (display)."""
        try:
            dt_obj = datetime.strptime(db_date, '%Y-%m-%d')
            return dt_obj.strftime('%d-%m-%Y')
        except ValueError:
            return db_date

    def add_vehicle(self):
        name = self.entry_name.get()
        plate = self.entry_plate.get()

        d_ins = self.format_date_for_db(self.entry_ins.get())
        d_itp = self.format_date_for_db(self.entry_itp.get())
        d_vig = self.format_date_for_db(self.entry_vig.get())

        if not all([name, plate, d_ins, d_itp, d_vig]):
            self.lbl_status.configure(
                text="Eroare: Toate campurile sunt obligatorii & formatul trebuie sa fie ZZ-LL-AAAA",
                text_color="red",
            )
            return

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO vehicles (name, plate, ins_date, itp_date, vig_date) VALUES (?, ?, ?, ?, ?)",
            (name, plate, d_ins, d_itp, d_vig),
        )
        conn.commit()
        conn.close()

        for entry in [self.entry_name, self.entry_plate, self.entry_ins, self.entry_itp, self.entry_vig]:
            entry.delete(0, 'end')

        self.lbl_status.configure(text="Vehicul adaugat!", text_color="green")
        self.load_vehicles()

    def load_vehicles(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM vehicles ORDER BY ins_date ASC")
        rows = c.fetchall()
        conn.close()

        # Headers
        header = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        header.pack(fill="x")
        ctk.CTkLabel(header, text="Vehicul", width=120, anchor="w", font=("Arial", 12, "bold")).pack(side="left", padx=5)
        ctk.CTkLabel(header, text="Asigurare", width=100, font=("Arial", 12, "bold")).pack(side="left", padx=5)
        ctk.CTkLabel(header, text="ITP", width=100, font=("Arial", 12, "bold")).pack(side="left", padx=5)
        ctk.CTkLabel(header, text="Vigneta", width=100, font=("Arial", 12, "bold")).pack(side="left", padx=5)

        for row in rows:
            v_id, name, plate, ins, itp, vig = row

            card = ctk.CTkFrame(self.main_frame, fg_color="#2B2B2B")
            card.pack(fill="x", pady=5)

            # Name and Plate
            info_box = ctk.CTkFrame(card, fg_color="transparent", width=120)
            info_box.pack(side="left", padx=5)
            ctk.CTkLabel(info_box, text=name, font=("Arial", 14), anchor="w").pack(anchor="w")
            ctk.CTkLabel(info_box, text=plate, text_color="green").pack(anchor="w")

            # Date columns
            self.create_date_label(card, ins)
            self.create_date_label(card, itp)
            self.create_date_label(card, vig)

            # Delete Button
            ctk.CTkButton(
                card, text="X", width=30,
                fg_color="#400000", hover_color="red",
                command=lambda i=v_id: self.delete_vehicle(i),
            ).pack(side="right", padx=10)

    def create_date_label(self, parent, date_str):
        """Creates a colored label based on expiration urgency."""
        display_date = self.format_date_for_display(date_str)

        try:
            dt_obj = datetime.strptime(date_str, '%Y-%m-%d')
            days_left = (dt_obj - datetime.now()).days
        except ValueError:
            days_left = 999

        color = "white"
        if days_left < 0:
            color = "#ff5555"   # Red (Expired)
        elif days_left < 7:
            color = "#f1c40f"   # Yellow (Urgent)
        elif days_left < 30:
            color = "#3498db"   # Blue (Upcoming)

        ctk.CTkLabel(parent, text=display_date, text_color=color, width=100).pack(side="left", padx=5)

    def export_json(self):
        """Exports all vehicles to a JSON backup file."""
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT * FROM vehicles')
        rows = c.fetchall()
        conn.close()

        vehicles = []
        for row in rows:
            v_id, name, plate, ins, itp, vig = row
            vehicles.append({
                "id": v_id,
                "name": name,
                "plate": plate,
                "ins_date": self.format_date_for_display(ins),
                "itp_date": self.format_date_for_display(itp),
                "vig_date": self.format_date_for_display(vig),
            })

        backup_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fleet_backup.json")
        with open(backup_path, "w", encoding="utf-8") as f:
            json.dump(vehicles, f, indent=4, ensure_ascii=False)

        self.lbl_status.configure(text=f"Exportate {len(vehicles)} vehicule in fleet_backup.json!", text_color="green")

    def delete_vehicle(self, v_id):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("DELETE FROM vehicles WHERE id=?", (v_id,))
        conn.commit()
        conn.close()
        self.load_vehicles()

    def check_email_alerts(self):
        """Checks if any vehicle is within 7 days of expiry and sends an email alert."""
        if not all([EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECEIVER]):
            return

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM vehicles")
        rows = c.fetchall()
        conn.close()

        alerts = []
        for row in rows:
            name = row[1]
            dates = {"Asigurare": row[3], "ITP": row[4], "Vigneta": row[5]}

            for dtype, date_str in dates.items():
                try:
                    dt_obj = datetime.strptime(date_str, '%Y-%m-%d')
                    days_left = (dt_obj - datetime.now()).days
                    if 0 <= days_left <= 7:
                        alerts.append(
                            f"{name}: {dtype} expira in {days_left} zile ({self.format_date_for_display(date_str)})"
                        )
                except ValueError:
                    continue

        if alerts:
            self.send_email(alerts)

    def send_email(self, alert_list):
        msg_content = "\n".join(alert_list)
        msg = EmailMessage()
        msg.set_content(f"Atentie! Urmatoarele vehicule au documente ce expira curand:\n\n{msg_content}")
        msg['Subject'] = f"Fleet Alert: {len(alert_list)} expirari apropiate"
        msg['From'] = EMAIL_SENDER
        msg['To'] = EMAIL_RECEIVER

        try:
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
                server.login(EMAIL_SENDER, EMAIL_PASSWORD)
                server.send_message(msg)
            self.lbl_status.configure(text="Email de avertizare trimis!", text_color="orange")
        except Exception as e:
            print(f"Email Error: {e}")
            self.lbl_status.configure(text="Eroare email (verifica consola)", text_color="red")


if __name__ == "__main__":
    app = FleetApp()
    app.mainloop()

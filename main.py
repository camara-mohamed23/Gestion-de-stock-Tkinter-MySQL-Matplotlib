import tkinter as tk
from tkinter import messagebox
import db
from dashboard import DashboardView
from product_list_view import ProductListView
from add_product_view import AddProductView

# 🔐 Fenêtre de connexion
class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Page de connexion")
        self.root.configure(bg="#f5f6fa")

        # 📐 Dimensions
        width, height = 500, 400
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.resizable(False, False)

        # 🎨 Carte centrée
        container = tk.Frame(root, bg="white", padx=30, pady=20, relief="groove", bd=2)
        container.place(relx=0.5, rely=0.5, anchor="center")

        # 📝 Titre
        tk.Label(container, text="Bienvenue", bg="white", fg="#082552",
                 font=("Segoe UI", 24, "bold")).pack(pady=(0, 20))

        # 📧 Email
        tk.Label(container, text="Email", bg="white", fg="#082552",
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.email_entry = tk.Entry(container, fg="#000", bg="#f0f2f5", width=30)
        self.email_entry.pack(pady=5, ipady=5)

        # 🔑 Mot de passe
        tk.Label(container, text="Mot de passe", bg="white", fg="#082552",
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(10, 0))
        self.password_entry = tk.Entry(container, fg="#000", bg="#f0f2f5", width=30, show="*")
        self.password_entry.pack(pady=5, ipady=5)

        # 🔘 Bouton connexion
        tk.Button(container, text="Se connecter", width=25, height=2,
                  bg="#002761", fg="#021E49", font=("Segoe UI", 12, "bold"),
                  command=self.login).pack(pady=20)

    def login(self):
        email = self.email_entry.get()
        password = self.password_entry.get()

        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            self.root.destroy()
            launch_app(email)
        else:
            messagebox.showerror("Erreur", "Email ou mot de passe incorrect.")


# 📦 Application après connexion
class StockApp:
    def __init__(self, root, user_email):
        self.root = root
        self.root.title("📦 Application de Gestion de Stock")

        width, height = 1200, 700
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.configure(bg="#f0f2f5")

        # 📁 Sidebar
        self.sidebar = tk.Frame(self.root, bg="#2c3e50", width=200)
        self.sidebar.pack(side="left", fill="y")

        # 🖼️ Contenu principal
        self.main_content = tk.Frame(self.root, bg="#ecf0f1")
        self.main_content.pack(side="right", expand=True, fill="both")

        # 🔀 Vues
        self.views = {
            "dashboard": DashboardView(self.main_content),
            "products": ProductListView(self.main_content),
            "add": AddProductView(self.main_content)
        }

        # Barre latérale + Dashboard direct
        self.create_sidebar()
        self.show_view("dashboard")  # Affichage direct
        self.root.update_idletasks()  # Forcer le rendu immédiat

    def create_sidebar(self):
        buttons = [
            ("🏠 Dashboard", lambda: self.show_view("dashboard")),
            ("📦 Produits", lambda: self.show_view("products")),
            ("➕ Ajouter", lambda: self.show_view("add")),
            ("🚪 Quitter", self.root.quit)
        ]
        for text, command in buttons:
            btn = tk.Button(self.sidebar, text=text, command=command,
                            bg="#000000", fg="#000000", font=("Segoe UI", 14, "bold"),
                            bd=0, pady=15, activebackground="#1900FF", cursor="hand2")
            btn.pack(fill="x", pady=10)

    def show_view(self, name):
        for view in self.views.values():
            view.pack_forget()
        view_to_show = self.views[name]
        view_to_show.pack(expand=True, fill="both")
        view_to_show.update_idletasks()


# 🚀 Lancer après connexion
def launch_app(email):
    root = tk.Tk()
    app = StockApp(root, email)
    root.mainloop()


# 🟢 Main
if __name__ == "__main__":
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()

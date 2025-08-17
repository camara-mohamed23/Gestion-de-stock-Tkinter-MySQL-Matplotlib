# 📦 Bibliothèques nécessaires
import tkinter as tk                            # Interface utilisateur avec Tkinter
import db                                       # Module perso pour connexion MySQL
import matplotlib
matplotlib.use("TkAgg")                         # Intégration de Matplotlib avec Tkinter
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt                 # Création des graphiques

# 🎯 Classe principale du tableau de bord
class DashboardView(tk.Frame):
    def __init__(self, parent):
        # Création d'un Frame (conteneur) avec fond blanc
        super().__init__(parent, bg="#ffffff")

        # 🏷️ Titre de la page
        tk.Label(
            self, text="📊 Tableau de bord",
            font=("Segoe UI", 20, "bold"),
            bg="#ecf0f1", fg="#000000"
        ).pack(pady=20)

        # 📊 Conteneur pour les cartes de statistiques
        stats_frame = tk.Frame(self, bg="#ecf0f1")
        stats_frame.pack(pady=20)

        # 🔗 Connexion à la base pour récupérer les statistiques
        conn = db.get_connection()
        cursor = conn.cursor()

        # 🔢 Nombre total de produits
        cursor.execute("SELECT COUNT(*) FROM products")
        total_products = cursor.fetchone()[0]

        # 💰 Valeur totale du stock (somme quantité * prix)
        cursor.execute("SELECT SUM(quantity * price) FROM products")
        total_value = cursor.fetchone()[0] or 0  # 0 si résultat NULL

        conn.close()

        # 🧾 Création des cartes statistiques
        stat1 = self.create_stat_card(stats_frame, "Total Produits", total_products)
        stat2 = self.create_stat_card(stats_frame, "Valeur Stock (€)", f"{total_value:.2f}")

        # 📌 Placement côte à côte avec marges
        stat1.grid(row=0, column=0, padx=30)
        stat2.grid(row=0, column=1, padx=30)

        # 📈 Affichage des graphiques
        self.draw_bar_chart()   # Graphique en barres
        self.draw_pie_chart()   # Graphique en camembert

    # 📄 Création d'une carte statistique (titre + valeur)
    def create_stat_card(self, parent, label, value):
        card = tk.Frame(parent, bg="white", bd=1, relief="solid", width=200, height=100)
        card.pack_propagate(False)  # Empêche le redimensionnement auto

        # 🏷️ Titre
        tk.Label(card, text=label, font=("Segoe UI", 12), bg="white").pack(pady=(10, 0))
        # 🔢 Valeur
        tk.Label(card, text=value, font=("Segoe UI", 20, "bold"),
                 bg="white", fg="#00082a").pack()
        return card

    # 📊 Graphique en barres : nombre de produits par catégorie
    def draw_bar_chart(self):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT category, COUNT(*) FROM products GROUP BY category")
        data = cursor.fetchall()
        conn.close()

        if not data:
            return  # Pas de données à afficher

        categories = [row[0] for row in data]  # Liste catégories
        counts = [row[1] for row in data]      # Quantité par catégorie

        # Création du graphique
        fig, ax = plt.subplots(figsize=(6, 3))
        bars = ax.bar(categories, counts, color="#3498db")
        ax.set_title("Produits par catégorie")
        ax.set_ylabel("Nombre de produits")
        ax.set_xlabel("Catégorie")

        # 📌 Affichage du nombre sur chaque barre
        for bar in bars:
            height = bar.get_height()
            ax.annotate(
                f'{int(height)}',
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3), textcoords="offset points",
                ha='center', va='bottom'
            )

        # Intégration dans Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=10)

    # 🥧 Graphique en camembert : répartition des produits
    def draw_pie_chart(self):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT category, COUNT(*) FROM products GROUP BY category")
        data = cursor.fetchall()
        conn.close()

        if not data:
            return  # Pas de données à afficher

        categories = [row[0] for row in data]
        counts = [row[1] for row in data]

        # Création du graphique circulaire
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.pie(
            counts, labels=categories, autopct='%1.1f%%',
            startangle=140, colors=plt.cm.Paired.colors
        )
        ax.set_title("Répartition des produits")

        # Intégration dans Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=10)

import tkinter as tk
from tkinter import messagebox
import db  # Module db.py pour la connexion à MySQL

# Vue pour ajouter un produit
class AddProductView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#ecf0f1")  # Cadre principal avec fond gris clair

        # Titre de la page
        tk.Label(
            self,
            text="➕ Ajouter un produit",
            font=("Segoe UI", 18, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50"
        ).pack(pady=20)

        # Formulaire contenant les champs
        form = tk.Frame(self, bg="white", padx=20, pady=20)
        form.pack(pady=20)

        # Champs du formulaire
        self.entries = {}  # Dictionnaire pour stocker les entrées
        fields = ["Nom", "Catégorie", "Quantité", "Prix (€)"]

        for idx, label in enumerate(fields):
            tk.Label(form, text=label, font=("Segoe UI", 10), bg="white").grid(row=idx, column=0, sticky="e", pady=5)
            entry = tk.Entry(form, width=30)
            entry.grid(row=idx, column=1, pady=5, padx=10)
            self.entries[label] = entry  # Stocker l’entrée liée à ce champ

        # Bouton pour valider l'ajout du produit
        tk.Button(
            form,
            text="Ajouter",
            bg="#27ae60",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            command=self.ajouter_produit
        ).grid(row=len(fields), columnspan=2, pady=10)

    # Méthode d'ajout dans la base de données
    def ajouter_produit(self):
        try:
            # Récupération et conversion des valeurs
            name = self.entries["Nom"].get()
            category = self.entries["Catégorie"].get()
            quantity = int(self.entries["Quantité"].get())
            price = float(self.entries["Prix (€)"].get())

            # Connexion MySQL et insertion du produit
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO products (name, category, quantity, price) VALUES (%s, %s, %s, %s)",
                (name, category, quantity, price)
            )
            conn.commit()
            conn.close()

            # Message de succès
            messagebox.showinfo("Succès", "Produit ajouté avec succès !")

            # Réinitialisation du formulaire
            for entry in self.entries.values():
                entry.delete(0, tk.END)

        except Exception as e:
            # Affichage d’un message d’erreur
            messagebox.showerror("Erreur", f"Erreur: {e}")

# 📁 Interface de gestion des produits : recherche, filtre, tri, modification, suppression, export Excel (données filtrées)

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import db                  # Connexion à la base MySQL
import pandas as pd        # Pour exporter les données en Excel

class ProductListView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#ecf0f1")

        # === 🎨 Style ttk (Treeview plus moderne) ===
        style = ttk.Style()
        # Certains thèmes n'acceptent pas toutes les options — on ignore si ça ne s'applique pas
        try:
            style.theme_use(style.theme_use())  # garde le thème courant
            style.configure("Treeview",
                            background="white",
                            fieldbackground="white",
                            rowheight=28,
                            font=("Segoe UI", 10))
            style.configure("Treeview.Heading",
                            font=("Segoe UI", 10, "bold"))
        except Exception:
            pass

        # 🧾 Titre principal
        tk.Label(
            self,
            text="📦 Liste des produits",
            font=("Segoe UI", 18, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50"
        ).pack(pady=15)

        # 🔍 Zone de recherche + filtres
        self.create_search_filters()

        # 📊 Tableau des produits + scrollbars
        self.create_table()

        # 🛠️ Actions
        self.create_actions()

        # Données en mémoire pour export trié/filtré
        self.current_rows = []

        # 🔄 Chargement des données
        self.load_data()

    def create_search_filters(self):
        """🔍 Zone de recherche + filtre par date + reset"""
        search_frame = tk.Frame(self,bg="#ecf0f1")
        search_frame.pack(pady=10)

        # Recherche texte
        tk.Label(search_frame, text="🔍 Rechercher :", fg="#000000", bg="#ecf0f1", font=("Segoe UI", 10)).grid(row=0, column=0, padx=6, sticky="e")
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, fg="#000000", bg="#ecf0f1", textvariable=self.search_var, width=30)
        search_entry.grid(row=0, column=1, padx=(0, 8))
        search_entry.bind("<KeyRelease>", lambda e: self.load_data())

        # Date "De"
        tk.Label(search_frame, text="📆 De :",fg="#000000", bg="#ecf0f1", font=("Segoe UI", 10)).grid(row=0, column=2, padx=6, sticky="e")
        self.date_from = tk.Entry(search_frame,fg="#000000",  bg="#ecf0f1", width=12)
        self.date_from.insert(0, "YYYY-MM-DD")
        self.date_from.grid(row=0, column=3)

        # Date "À"
        tk.Label(search_frame, text="À :", bg="#ecf0f1", fg="#000000", font=("Segoe UI", 10)).grid(row=0, column=4, padx=6, sticky="e")
        self.date_to = tk.Entry(search_frame,fg="#000000", bg="#ecf0f1",  width=12)
        self.date_to.insert(0, "YYYY-MM-DD")
        self.date_to.grid(row=0, column=5)

        # Boutons
        tk.Button(search_frame, text="🔁 Filtrer",  bg="#ecf0f1",command=self.load_data).grid(row=0, column=6, padx=10)
        tk.Button(search_frame, text="🧹 Réinitialiser", bg="#ecf0f1", command=self.reset_filters).grid(row=0, column=7, padx=4)
        tk.Button(search_frame, text="📤 Export Excel",  bg="#ecf0f1", command=self.export_excel).grid(row=0, column=8, padx=10)

    def create_table(self):
        """📋 Table + scrollbars + tri sur en-têtes"""
        table_wrap = tk.Frame(self, bg="#ecf0f1")
        table_wrap.pack(padx=20, pady=10, fill="both", expand=True)

        # Scrollbars
        vsb = tk.Scrollbar(table_wrap, orient="vertical")
        hsb = tk.Scrollbar(table_wrap, orient="horizontal")

        self.tree = ttk.Treeview(
            table_wrap,
            columns=("ID", "Nom", "Catégorie", "Quantité", "Prix", "Date"),
            show="headings",
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set
        )

        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        # Entêtes + largeur colonnes + tri au clic
        headings = {
            "ID": 70,
            "Nom": 220,
            "Catégorie": 160,
            "Quantité": 100,
            "Prix": 100,
            "Date": 140
        }
        for col, width in headings.items():
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_by_column(c, False))
            self.tree.column(col, anchor="center", width=width, minwidth=60, stretch=True)

        # Placement
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        table_wrap.grid_rowconfigure(0, weight=1)
        table_wrap.grid_columnconfigure(0, weight=1)

        # Double-clic pour modifier
        self.tree.bind("<Double-1>", lambda e: self.modify_product())

    def create_actions(self):
        """🔧 Boutons d'action sous la table"""
        action_frame = tk.Frame(self, bg="#ecf0f1")
        action_frame.pack(pady=10)
        tk.Button(action_frame, text="✏️ Modifier", command=self.modify_product, width=14).pack(side="left", padx=8)
        tk.Button(action_frame, text="❌ Supprimer", command=self.delete_product, width=14).pack(side="left", padx=8)

    def reset_filters(self):
        """🧹 Réinitialise les filtres et recharge"""
        self.search_var.set("")
        self.date_from.delete(0, tk.END); self.date_from.insert(0, "YYYY-MM-DD")
        self.date_to.delete(0, tk.END); self.date_to.insert(0, "YYYY-MM-DD")
        self.load_data()

    def build_query(self):
        """Construit la requête SQL et paramètres depuis les filtres."""
        search = (self.search_var.get() or "").strip()
        date_from = (self.date_from.get() or "").strip()
        date_to = (self.date_to.get() or "").strip()

        query = "SELECT id, name, category, quantity, price, date_added FROM products WHERE 1=1"
        params = []

        if search:
            query += " AND (name LIKE %s OR category LIKE %s)"
            params.extend((f"%{search}%", f"%{search}%"))
        # ignore placeholders vides
        if date_from and date_from != "YYYY-MM-DD":
            query += " AND date_added >= %s"
            params.append(date_from)
        if date_to and date_to != "YYYY-MM-DD":
            query += " AND date_added <= %s"
            params.append(date_to)

        # tri par défaut
        query += " ORDER BY date_added DESC, id DESC"
        return query, params

    def load_data(self):
        """📥 Charge les données filtrées dans le Treeview (zébrage + mémorisation)"""
        # Nettoyage
        self.tree.delete(*self.tree.get_children())
        self.current_rows = []

        query, params = self.build_query()

        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, tuple(params))
            rows = cursor.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de charger les données : {e}")
            return

        # Insertion + zébrage
        for idx, row in enumerate(rows):
            tag = "oddrow" if idx % 2 else "evenrow"
            self.tree.insert("", "end", values=row, tags=(tag,))
            self.current_rows.append(row)

        # Styles zébrés
        self.tree.tag_configure("evenrow", background="#ffffff")
        self.tree.tag_configure("oddrow", background="#f7f9fc")

    def sort_by_column(self, col, descending):
        """↕️ Tri local (en mémoire) par colonne en cliquant sur l'en-tête"""
        if not self.current_rows:
            return

        # Dictionnaire: index par nom de colonne
        col_index = {"ID":0, "Nom":1, "Catégorie":2, "Quantité":3, "Prix":4, "Date":5}[col]

        def convert(val):
            try:
                # tri numérique si quantité/prix/id
                if col in ("ID", "Quantité", "Prix"):
                    return float(val)
            except Exception:
                pass
            return val

        sorted_rows = sorted(self.current_rows, key=lambda r: convert(r[col_index]), reverse=descending)

        # Réafficher
        self.tree.delete(*self.tree.get_children())
        for idx, row in enumerate(sorted_rows):
            tag = "oddrow" if idx % 2 else "evenrow"
            self.tree.insert("", "end", values=row, tags=(tag,))

        # Toggle pour clic suivant
        self.tree.heading(col, command=lambda: self.sort_by_column(col, not descending))

    def get_selected_product_id(self):
        """🔍 ID du produit sélectionné"""
        selected = self.tree.selection()
        if selected:
            return self.tree.item(selected[0])["values"][0]
        return None

    def delete_product(self):
        """❌ Supprimer"""
        product_id = self.get_selected_product_id()
        if not product_id:
            messagebox.showwarning("Aucun produit", "Veuillez sélectionner un produit.")
            return

        if not messagebox.askyesno("Confirmer", "Voulez-vous supprimer ce produit ?"):
            return

        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM products WHERE id = %s", (product_id,))
            conn.commit()
            conn.close()
            self.load_data()
            messagebox.showinfo("Supprimé", "Produit supprimé avec succès.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Suppression impossible : {e}")

    def modify_product(self):
        """✏️ Modifier via fenêtre dédiée (double-clic ou bouton)"""
        product_id = self.get_selected_product_id()
        if not product_id:
            messagebox.showwarning("Aucun produit", "Veuillez sélectionner un produit.")
            return

        # Récupération des infos
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name, category, quantity, price FROM products WHERE id = %s", (product_id,))
            product = cursor.fetchone()
            conn.close()
        except Exception as e:
            messagebox.showerror("Erreur", f"Lecture impossible : {e}")
            return

        if not product:
            messagebox.showerror("Erreur", "Produit introuvable.")
            return

        edit_win = tk.Toplevel(self)
        edit_win.title("✏️ Modifier le produit")
        edit_win.geometry("420x260")
        edit_win.resizable(False, False)

        labels = ["Nom", "Catégorie", "Quantité", "Prix"]
        entries = []

        for i, label in enumerate(labels):
            tk.Label(edit_win, text=label, font=("Segoe UI", 10, "bold")).grid(row=i, column=0, padx=10, pady=8, sticky="e")
            entry = tk.Entry(edit_win, width=28)
            entry.insert(0, product[i])
            entry.grid(row=i, column=1, padx=10, pady=8, sticky="w")
            entries.append(entry)

        def save_changes():
            new_name, new_cat, new_qty, new_price = [e.get().strip() for e in entries]

            # Validation numérique basique
            try:
                new_qty = int(new_qty)
                new_price = float(new_price)
            except ValueError:
                messagebox.showwarning("Validation", "Quantité doit être un entier et Prix un nombre.")
                return

            if not new_name or not new_cat:
                messagebox.showwarning("Validation", "Nom et Catégorie sont requis.")
                return

            try:
                conn = db.get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE products SET name=%s, category=%s, quantity=%s, price=%s WHERE id=%s",
                    (new_name, new_cat, new_qty, new_price, product_id)
                )
                conn.commit()
                conn.close()
                self.load_data()
                edit_win.destroy()
                messagebox.showinfo("Modifié", "Produit mis à jour.")
            except Exception as e:
                messagebox.showerror("Erreur", f"Mise à jour impossible : {e}")

        tk.Button(edit_win, text="Enregistrer", command=save_changes, width=16, bg="#2e7d32", fg="white").grid(row=5, column=0, columnspan=2, pady=14)

    def export_excel(self):
        """📤 Exporte les données **actuellement affichées** (filtrées/triées) vers Excel"""
        if not self.current_rows:
            messagebox.showinfo("Export", "Aucune donnée à exporter.")
            return

        df = pd.DataFrame(self.current_rows, columns=["ID", "Nom", "Catégorie", "Quantité", "Prix", "Date"])
        file_path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                                 filetypes=[("Excel Files", "*.xlsx")],
                                                 initialfile="produits_filtrés.xlsx")
        if not file_path:
            return
        try:
            df.to_excel(file_path, index=False)
            messagebox.showinfo("Exporté", f"Données exportées vers {file_path}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Export impossible : {e}")

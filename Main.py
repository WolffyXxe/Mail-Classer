import customtkinter as ctk
import imaplib
import email
from email.header import decode_header
import threading
import json
import os
import webbrowser
from tkinter import messagebox
from datetime import datetime
import hashlib

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class MailBot:
    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("MailBot")
        self.window.geometry("1200x700")
        
        self.users_file = "users.json"
        self.cats_file = "categories.json"
        
        self.load_data()
        
        self.current_user = None
        self.is_connected = False
        self.mail = None
        
        self.create_widgets()
        self.refresh_users()
        
        self.add_log("✅ Bot prêt ! (admin / admin123)")
        self.add_message("system", "✨ Bot prêt ! Connecte-toi avec admin/admin123")
    
    def load_data(self):
        # Charger utilisateurs
        if os.path.exists(self.users_file):
            with open(self.users_file, 'r') as f:
                self.users = json.load(f)
        else:
            self.users = {
                "admin": {
                    "password": hashlib.sha256("admin123".encode()).hexdigest(),
                    "email": "",
                    "gmail_pass": ""
                }
            }
            self.save_users()
        
        # Charger catégories
        if os.path.exists(self.cats_file):
            with open(self.cats_file, 'r') as f:
                self.categories = json.load(f)
        else:
            self.categories = {
                "Pub": ["newsletter", "promo", "publicite", "marketing", "pub", "offre", "reduction"],
                "Pro": ["facture", "devis", "travail", "client", "mission", "boulot", "professionnel"],
                "Voyage": ["vol", "hotel", "reservation", "voyage", "avion", "bagage", "vacances"],
                "Perso": ["famille", "amis", "personnel", "prive", "coucou", "maison"]
            }
            self.save_cats()
    
    def save_users(self):
        with open(self.users_file, 'w') as f:
            json.dump(self.users, f, indent=4)
    
    def save_cats(self):
        with open(self.cats_file, 'w') as f:
            json.dump(self.categories, f, indent=4)
    
    def create_widgets(self):
        main = ctk.CTkFrame(self.window)
        main.pack(fill="both", expand=True, padx=10, pady=10)
        
        # ===== PANEL GAUCHE =====
        left = ctk.CTkFrame(main, width=280, corner_radius=15)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)
        
        ctk.CTkLabel(left, text="📧 MAILBOT", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=15)
        
        # === COMPTES ===
        ctk.CTkLabel(left, text="👤 COMPTES", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=15)
        
        self.users_frame = ctk.CTkScrollableFrame(left, height=80)
        self.users_frame.pack(fill="x", padx=15, pady=5)
        
        btn_frame = ctk.CTkFrame(left)
        btn_frame.pack(fill="x", padx=15, pady=5)
        
        ctk.CTkButton(btn_frame, text="➕ Créer", command=self.create_user, width=70).pack(side="left", padx=2)
        ctk.CTkButton(btn_frame, text="🔑 Login", command=self.login_dialog, width=70, fg_color="green").pack(side="left", padx=2)
        ctk.CTkButton(btn_frame, text="🚪 Logout", command=self.logout, width=70, fg_color="red").pack(side="right", padx=2)
        
        self.user_label = ctk.CTkLabel(left, text="Non connecté", text_color="red")
        self.user_label.pack(pady=5)
        
        # === GMAIL ===
        ctk.CTkFrame(left, height=2).pack(fill="x", padx=15, pady=10)
        
        gmail_frame = ctk.CTkFrame(left)
        gmail_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(gmail_frame, text="📧 GMAIL", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w")
        
        self.email_entry = ctk.CTkEntry(gmail_frame, placeholder_text="Email Gmail", width=250)
        self.email_entry.pack(pady=5)
        
        self.pass_entry = ctk.CTkEntry(gmail_frame, placeholder_text="Mot de passe application", show="*", width=250)
        self.pass_entry.pack(pady=5)
        
        ctk.CTkButton(gmail_frame, text="🔑 Obtenir mot de passe", command=self.open_password, fg_color="gray", width=250).pack(pady=5)
        
        self.connect_btn = ctk.CTkButton(gmail_frame, text="🔌 SE CONNECTER", command=self.connect_gmail, fg_color="green", height=40, width=250)
        self.connect_btn.pack(pady=10)
        
        self.status_label = ctk.CTkLabel(gmail_frame, text="⚫ Déconnecté", text_color="red")
        self.status_label.pack()
        
        # === CATÉGORIES ===
        ctk.CTkFrame(left, height=2).pack(fill="x", padx=15, pady=10)
        
        cat_header = ctk.CTkFrame(left)
        cat_header.pack(fill="x", padx=15, pady=5)
        
        ctk.CTkLabel(cat_header, text="🏷️ CATÉGORIES", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        ctk.CTkButton(cat_header, text="➕", width=40, command=self.add_category).pack(side="right")
        
        self.cats_frame = ctk.CTkScrollableFrame(left, height=220)
        self.cats_frame.pack(fill="both", expand=True, padx=15, pady=5)
        
        self.refresh_cats()
        
        ctk.CTkButton(left, text="💾 SAUVEGARDER", command=self.save_categories, fg_color="blue", width=250).pack(pady=10)
        
        # ===== PANEL CENTRAL (CHAT) =====
        center = ctk.CTkFrame(main, corner_radius=15)
        center.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Zone de chat
        self.chat_area = ctk.CTkTextbox(center, wrap="word")
        self.chat_area.pack(fill="both", expand=True, padx=15, pady=15)
        self.chat_area.configure(state="disabled")
        
        self.add_message("system", "✨ Assistant MailBot prêt !")
        self.add_message("system", "📝 Commandes :")
        self.add_message("system", "   • analyse → voir les emails non lus")
        self.add_message("system", "   • classe → classer TOUS les emails")
        self.add_message("system", "   • aide → voir l'aide")
        
        # Entrée
        input_frame = ctk.CTkFrame(center)
        input_frame.pack(fill="x", padx=15, pady=15)
        
        self.input_entry = ctk.CTkEntry(input_frame, placeholder_text="Tape ta commande...", height=40)
        self.input_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(input_frame, text="📤 ENVOYER", command=self.send_command, height=40, width=100).pack(side="right")
        self.input_entry.bind("<Return>", lambda e: self.send_command())
        
        # ===== PANEL DROIT (LOGS) =====
        right = ctk.CTkFrame(main, width=300, corner_radius=15)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        
        ctk.CTkLabel(right, text="📝 LOGS", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)
        
        self.log_area = ctk.CTkTextbox(right, wrap="word")
        self.log_area.pack(fill="both", expand=True, padx=10, pady=10)
        self.log_area.configure(state="disabled")
        
        ctk.CTkButton(right, text="🗑️ Effacer", command=self.clear_logs, width=200).pack(pady=10)
    
    def refresh_cats(self):
        for w in self.cats_frame.winfo_children():
            w.destroy()
        
        self.cat_entries = {}
        for name, keywords in self.categories.items():
            frame = ctk.CTkFrame(self.cats_frame)
            frame.pack(fill="x", pady=3)
            
            name_e = ctk.CTkEntry(frame, width=90)
            name_e.insert(0, name)
            name_e.pack(side="left", padx=3)
            
            kw_e = ctk.CTkEntry(frame, width=140)
            kw_e.insert(0, ", ".join(keywords))
            kw_e.pack(side="left", padx=3, fill="x", expand=True)
            
            del_btn = ctk.CTkButton(frame, text="❌", width=30, fg_color="red", command=lambda n=name: self.delete_category(n))
            del_btn.pack(side="right", padx=3)
            
            self.cat_entries[name] = (name_e, kw_e)
    
    def add_category(self):
        dialog = ctk.CTkToplevel(self.window)
        dialog.title("Nouvelle catégorie")
        dialog.geometry("400x250")
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text="Nom :").pack(pady=10)
        name_e = ctk.CTkEntry(dialog, width=300)
        name_e.pack()
        
        ctk.CTkLabel(dialog, text="Mots-clés (virgules) :").pack(pady=10)
        kw_e = ctk.CTkEntry(dialog, width=300)
        kw_e.pack()
        
        def save():
            name = name_e.get().strip()
            keywords = [k.strip().lower() for k in kw_e.get().split(",") if k.strip()]
            if name and keywords:
                self.categories[name] = keywords
                self.save_cats()
                self.refresh_cats()
                self.add_log(f"➕ Catégorie ajoutée : {name}")
                dialog.destroy()
        
        ctk.CTkButton(dialog, text="AJOUTER", command=save, fg_color="green").pack(pady=20)
    
    def delete_category(self, name):
        if name in self.categories:
            del self.categories[name]
            self.save_cats()
            self.refresh_cats()
            self.add_log(f"🗑️ Catégorie supprimée : {name}")
    
    def save_categories(self):
        new_cats = {}
        for old, (name_e, kw_e) in self.cat_entries.items():
            new_name = name_e.get().strip()
            keywords = [k.strip().lower() for k in kw_e.get().split(",") if k.strip()]
            if new_name and keywords:
                new_cats[new_name] = keywords
        if new_cats:
            self.categories = new_cats
            self.save_cats()
            self.refresh_cats()
            self.add_log("💾 Catégories sauvegardées")
            messagebox.showinfo("Succès", "Catégories sauvegardées !")
    
    def refresh_users(self):
        for w in self.users_frame.winfo_children():
            w.destroy()
        for u in self.users:
            frame = ctk.CTkFrame(self.users_frame)
            frame.pack(fill="x", pady=2)
            ctk.CTkLabel(frame, text=f"👤 {u}").pack(side="left", padx=5)
    
    def create_user(self):
        dialog = ctk.CTkToplevel(self.window)
        dialog.title("Créer un compte")
        dialog.geometry("400x350")
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text="Nom :").pack(pady=10)
        u_e = ctk.CTkEntry(dialog, width=250)
        u_e.pack()
        
        ctk.CTkLabel(dialog, text="Mot de passe :").pack(pady=10)
        p_e = ctk.CTkEntry(dialog, width=250, show="*")
        p_e.pack()
        
        ctk.CTkLabel(dialog, text="Confirmer :").pack(pady=10)
        c_e = ctk.CTkEntry(dialog, width=250, show="*")
        c_e.pack()
        
        def create():
            u = u_e.get().strip()
            p = p_e.get()
            c = c_e.get()
            
            if not u or not p:
                messagebox.showerror("Erreur", "Champs requis")
                return
            if p != c:
                messagebox.showerror("Erreur", "Mots de passe différents")
                return
            if u in self.users:
                messagebox.showerror("Erreur", "Nom déjà pris")
                return
            
            self.users[u] = {
                "password": hashlib.sha256(p.encode()).hexdigest(),
                "email": "",
                "gmail_pass": ""
            }
            self.save_users()
            self.refresh_users()
            self.add_log(f"✅ Compte créé : {u}")
            messagebox.showinfo("Succès", f"Compte {u} créé !")
            dialog.destroy()
        
        ctk.CTkButton(dialog, text="CRÉER", command=create, fg_color="green").pack(pady=20)
    
    def login_dialog(self):
        dialog = ctk.CTkToplevel(self.window)
        dialog.title("Connexion")
        dialog.geometry("400x300")
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text="Nom :").pack(pady=10)
        u_e = ctk.CTkEntry(dialog, width=250)
        u_e.pack()
        
        ctk.CTkLabel(dialog, text="Mot de passe :").pack(pady=10)
        p_e = ctk.CTkEntry(dialog, width=250, show="*")
        p_e.pack()
        
        def login():
            u = u_e.get().strip()
            p = p_e.get()
            
            if u not in self.users:
                messagebox.showerror("Erreur", "Utilisateur inconnu")
                return
            if self.users[u]["password"] != hashlib.sha256(p.encode()).hexdigest():
                messagebox.showerror("Erreur", "Mot de passe incorrect")
                return
            
            self.current_user = u
            self.user_label.configure(text=f"✅ {u}", text_color="green")
            self.email_entry.delete(0, "end")
            self.email_entry.insert(0, self.users[u].get("email", ""))
            self.pass_entry.delete(0, "end")
            self.pass_entry.insert(0, self.users[u].get("gmail_pass", ""))
            self.add_log(f"✅ Connecté : {u}")
            self.add_message("system", f"✅ Bienvenue {u} !")
            messagebox.showinfo("Succès", f"Bienvenue {u} !")
            dialog.destroy()
        
        ctk.CTkButton(dialog, text="SE CONNECTER", command=login, fg_color="green").pack(pady=20)
    
    def logout(self):
        if messagebox.askyesno("Déconnexion", "Te déconnecter ?"):
            self.current_user = None
            self.user_label.configure(text="Non connecté", text_color="red")
            self.is_connected = False
            self.mail = None
            self.status_label.configure(text="⚫ Déconnecté", text_color="red")
            self.connect_btn.configure(text="🔌 SE CONNECTER", fg_color="green")
            self.add_log("🔴 Déconnecté")
            self.add_message("system", "🔴 Déconnecté")
    
    def open_password(self):
        webbrowser.open("https://myaccount.google.com/apppasswords")
        self.add_log("🔗 Page mot de passe ouverte")
    
    def connect_gmail(self):
        if not self.current_user:
            messagebox.showerror("Erreur", "Connecte-toi d'abord")
            return
        
        email = self.email_entry.get().strip()
        pwd = self.pass_entry.get().strip()
        
        if not email or not pwd:
            messagebox.showerror("Erreur", "Email et mot de passe requis")
            return
        
        self.users[self.current_user]["email"] = email
        self.users[self.current_user]["gmail_pass"] = pwd
        self.save_users()
        
        try:
            self.mail = imaplib.IMAP4_SSL("imap.gmail.com")
            self.mail.login(email, pwd)
            self.is_connected = True
            self.status_label.configure(text="✅ Connecté", text_color="green")
            self.connect_btn.configure(text="✅ CONNECTÉ", fg_color="gray")
            self.add_log("✅ Gmail connecté")
            self.add_message("system", "✅ Gmail connecté !")
            
            # Créer les libellés dans Gmail
            for label in self.categories:
                try:
                    self.mail.create(label)
                    self.add_log(f"📁 Libellé créé : {label}")
                except:
                    pass
        except Exception as e:
            self.add_log(f"❌ Erreur: {e}")
            messagebox.showerror("Erreur", str(e))
    
    def classify_email(self, sender, subject):
        """Classifie l'email selon les mots-clés"""
        text = f"{sender} {subject}".lower()
        
        for cat, keywords in self.categories.items():
            for kw in keywords:
                if kw.lower() in text:
                    return cat
        return None
    
    def send_command(self):
        if not self.current_user:
            self.add_message("bot", "❌ Connecte-toi d'abord !")
            return
        if not self.is_connected:
            self.add_message("bot", "❌ Connecte Gmail d'abord !")
            return
        
        cmd = self.input_entry.get().strip().lower()
        if not cmd:
            return
        
        self.add_message("user", cmd)
        self.input_entry.delete(0, "end")
        
        if "analyse" in cmd:
            self.analyze_emails()
        elif "classe" in cmd:
            self.classify_all()
        elif "aide" in cmd or "help" in cmd:
            self.show_help()
        else:
            self.add_message("bot", "❓ Commande inconnue. Tape 'aide'")
    
    def show_help(self):
        help_text = """📚 Commandes disponibles :

• analyse → Affiche les emails non lus
• classe → Classe TOUS les emails dans les catégories
• aide → Affiche cette aide

💡 Pour modifier les catégories, utilise le panneau de gauche !"""
        self.add_message("bot", help_text)
    
    def analyze_emails(self):
        self.add_message("bot", "📊 Analyse des emails non lus...")
        def run():
            try:
                self.mail.select("INBOX")
                r, d = self.mail.search(None, "UNSEEN")
                ids = d[0].split()
                if not ids:
                    self.add_message("bot", "📭 Aucun email non lu")
                    return
                self.add_message("bot", f"📧 {len(ids)} email(s) non lu(s)")
            except Exception as e:
                self.add_message("bot", f"❌ Erreur: {e}")
        threading.Thread(target=run, daemon=True).start()
    
    def classify_all(self):
        self.add_message("bot", "🏷️ Classement de TOUS les emails...")
        def run():
            try:
                self.mail.select("INBOX")
                r, d = self.mail.search(None, "ALL")
                ids = d[0].split()
                
                if not ids:
                    self.add_message("bot", "📭 Aucun email")
                    return
                
                total = len(ids)
                self.add_message("bot", f"📧 {total} emails à classer...")
                
                count = 0
                for email_id in ids:
                    try:
                        r, d = self.mail.fetch(email_id, "(RFC822)")
                        for part in d:
                            if isinstance(part, tuple):
                                msg = email.message_from_bytes(part[1])
                                subj = msg.get("Subject", "")
                                if isinstance(subj, bytes):
                                    subj = subj.decode(errors="ignore")
                                sender = msg.get("From", "")
                                
                                cat = self.classify_email(sender, subj)
                                
                                if cat:
                                    try:
                                        self.mail.copy(email_id, cat)
                                        count += 1
                                        if count % 100 == 0:
                                            self.add_log(f"📌 {count}/{total} classés")
                                    except:
                                        pass
                    except:
                        pass
                
                self.add_message("bot", f"✅ {count} email(s) classé(s) sur {total}")
                
            except Exception as e:
                self.add_message("bot", f"❌ Erreur: {e}")
                self.add_log(f"Erreur: {e}")
        threading.Thread(target=run, daemon=True).start()
    
    def add_message(self, sender, msg):
        self.chat_area.configure(state="normal")
        if sender == "system":
            self.chat_area.insert("end", f"ℹ️ {msg}\n\n")
        elif sender == "user":
            self.chat_area.insert("end", f"👤 Moi: {msg}\n\n")
        else:
            self.chat_area.insert("end", f"🤖 Bot: {msg}\n\n")
        self.chat_area.configure(state="disabled")
        self.chat_area.see("end")
    
    def add_log(self, msg):
        self.log_area.configure(state="normal")
        t = datetime.now().strftime("%H:%M:%S")
        self.log_area.insert("end", f"[{t}] {msg}\n")
        self.log_area.configure(state="disabled")
        self.log_area.see("end")
    
    def clear_logs(self):
        self.log_area.configure(state="normal")
        self.log_area.delete("1.0", "end")
        self.log_area.configure(state="disabled")
        self.add_log("🗑️ Logs effacés")
    
    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    app = MailBot()
    app.run()

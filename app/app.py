import os
import smtplib
from email.mime.text import MIMEText
from email.utils import formatdate, make_msgid
from flask import Flask, render_template, request, redirect, url_for, flash, session
from ldap3 import Server, Connection, ALL, SIMPLE

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "l2eni_super_secret_key_2026")

LDAP_HOST = os.environ.get("LDAP_HOST", "ldap.l2eni.mg")
LDAP_PORT = int(os.environ.get("LDAP_PORT", 389))
LDAP_BASE_DN = os.environ.get("LDAP_BASE_DN", "dc=l2eni,dc=mg")
SMTP_HOST = os.environ.get("SMTP_HOST", "mail.l2eni.mg")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 25))

def authenticate_ldap(username, password):
    user_dn = f"uid={username},ou=users,{LDAP_BASE_DN}"
    server = Server(LDAP_HOST, port=LDAP_PORT, get_info=ALL)
    try:
        conn = Connection(server, user=user_dn, password=password, authentication=SIMPLE, auto_bind=True)
        if conn.bound:
            conn.unbind()
            return True, "Authentification réussie"
    except Exception as e:
        return False, f"Échec d'authentification LDAP: {str(e)}"
    return False, "Identifiants invalides"

@app.route("/")
def index():
    if "user" in session:
        return redirect(url_for("send_mail"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Veuillez remplir tous les champs", "danger")
            return render_template("login.html")

        success, message = authenticate_ldap(username, password)
        if success:
            session["user"] = username
            session["email"] = f"{username}@l2eni.mg"
            flash(f"Bienvenue, {username} !", "success")
            return redirect(url_for("send_mail"))
        else:
            flash("Identifiant ou mot de passe incorrect (LDAP).", "danger")

    return render_template("login.html")

@app.route("/send-mail", methods=["GET", "POST"])
def send_mail():
    if "user" not in session:
        flash("Veuillez vous connecter pour accéder à cette page.", "warning")
        return redirect(url_for("login"))

    if request.method == "POST":
        recipient = request.form.get("recipient", "").strip()
        subject = request.form.get("subject", "").strip()
        body = request.form.get("body", "").strip()

        if not recipient or not subject or not body:
            flash("Tous les champs du formulaire sont obligatoires.", "danger")
            return render_template("send_mail.html", user=session["user"])

        # Auto-append @l2eni.mg if domain is missing
        if "@" not in recipient:
            recipient = f"{recipient}@l2eni.mg"

        sender_email = session.get("email", f"{session['user']}@l2eni.mg")

        # Conforme RFC 2822 avec Date et Message-ID obligatoires pour Amavis
        msg = MIMEText(body, "plain", "utf-8")
        msg["From"] = sender_email
        msg["To"] = recipient
        msg["Subject"] = subject
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid(domain="l2eni.mg")

        try:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
                server.sendmail(sender_email, [recipient], msg.as_string())
            flash(f"Email envoyé avec succès à {recipient} !", "success")
        except Exception as e:
            flash(f"Erreur lors de l'envoi de l'email : {str(e)}", "danger")

    return render_template("send_mail.html", user=session["user"])

@app.route("/logout")
def logout():
    session.clear()
    flash("Vous avez été déconnecté.", "info")
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

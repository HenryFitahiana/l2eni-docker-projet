


# Projet Infrastructure L2ENI.mg - Docker

Ce projet fournit une infrastructure complète virtualisée via **Docker Compose** sous le nom de domaine **L2ENI.mg**.

## 🌟 Vue d'ensemble des Services

| Service | Domaine / URL | Ports Hôte | Description |
| :--- | :--- | :--- | :--- |
| **Application Web** | `https://appli.l2eni.mg` | 80, 443 | App Flask (Authentification LDAP + Envoi de mail via SMTP) |
| **Webmail** | `https://webmail.l2eni.mg` | 80, 443 | Roundcube Webmail connecté au serveur Mail |
| **Supervision Grafana** | `https://monitoring.l2eni.mg` | 80, 443 | Dashboard de métriques (CPU, Mémoire, État Up/Down) |
| **Serveur DNS** | `ns1.l2eni.mg` | 53 (UDP/TCP) | Bind9 DNS pour le domaine `l2eni.mg` |
| **Annuaire LDAP** | `ldap.l2eni.mg` | Interne (389) | Base utilisateurs (`dc=l2eni,dc=mg`) |
| **Gestion LDAP** | `http://localhost:8081` | 8081 | phpLDAPadmin (Interface Web GUI) |
| **Serveur Mail** | `mail.l2eni.mg` | 25, 143, 587, 993 | Postfix + Dovecot (`docker-mailserver`) |
| **Prometheus** | Interne | 9090 | Collecteur de métriques |
| **Alertmanager** | Interne | 9093 | Envoi des alertes par mail |

---

## 🔑 Identifiants par Défaut

### Comptes Utilisateurs LDAP (Authentification App Web / Mail) :
- **Utilisateur 1** :
  - **UID** : `etudiant1`
  - **Email** : `etudiant1@l2eni.mg`
  - **Mot de passe** : `password123`
- **Utilisateur 2 (Admin)** :
  - **UID** : `adminuser`
  - **Email** : `adminuser@l2eni.mg`
  - **Mot de passe** : `password123`
- **Admin LDAP (phpLDAPadmin)** :
  - **DN** : `cn=admin,dc=l2eni,dc=mg`
  - **Mot de passe** : `adminpassword`

### Interface Grafana (`https://monitoring.l2eni.mg`) :
- **Utilisateur** : `admin`
- **Mot de passe** : `admin`

---

## 🚀 DémarrageRapide

### 1. Préréquis DNS local (sur votre machine hôte)
Pour accéder aux sous-domaines depuis votre navigateur hôte, ajoutez la ligne suivante dans votre fichier `/etc/hosts` :

```bash
127.0.0.1 appli.l2eni.mg webmail.l2eni.mg monitoring.l2eni.mg l2eni.mg mail.l2eni.mg
```

Ou configurez le serveur DNS de votre machine hôte pour qu'il pointe sur `127.0.0.1` (Conteneur Bind9).

### 2. Démarrer l'infrastructure Docker Compose

Dans le dossier du projet :

```bash
docker compose up -d --build
```

### 3. Créer un compte mail sur le serveur de messagerie (Pour test dans Roundcube)

Afin que Dovecot autorise la connexion dans Roundcube :

```bash
docker exec -it l2eni-mailserver setup email add etudiant1@l2eni.mg password123
docker exec -it l2eni-mailserver setup email add adminuser@l2eni.mg password123
```

---

## 🧪 Tests & Vérification

1. **Authentification & Envoi d'Email** :
   - Rendez-vous sur `https://appli.l2eni.mg`
   - Connectez-vous avec `etudiant1` / `password123`.
   - Envoyez un email à `adminuser@l2eni.mg`.

2. **Webmail Roundcube** :
   - Rendez-vous sur `https://webmail.l2eni.mg`
   - Connectez-vous avec `adminuser@l2eni.mg` / `password123`.
   - Vérifiez la réception de l'email envoyé depuis l'application Flask.

3. **Supervision & Alertes** :
   - Accédez à `https://monitoring.l2eni.mg` (login: `admin` / pass: `admin`).
   - Observez les métriques de CPU, mémoire et l'état HTTP (Up/Down).
   - Test d'alerte : Arrêtez l'application (`docker stop l2eni-app`), Prometheus détectera le statut **Down** et Alertmanager enverra un mail d'alerte à `adminuser@l2eni.mg`.

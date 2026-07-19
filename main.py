import imaplib
import email
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import re
import time

# --- CONFIGURATION DE VOS PARAMÈTRES ---
EMAIL_BOT = "youssoufdiarassouba51@gmail.com"
PASSWORD_APP = "ownx iulf elxl tutx"

def extraire_donnies_commande(corps_texte):
    donnees = {}
    lignes = corps_texte.split('\n')
    for ligne in lignes:
        if "Commandant :" in ligne:
            donnees['commandant'] = ligne.split(':')[1].strip()
        elif "Profil :" in ligne:
            donnees['profil'] = ligne.split(':')[1].strip()
        elif "Date :" in ligne:
            donnees['date'] = ligne.split(':')[1].strip()
        elif "Heure :" in ligne:
            donnees['heure'] = ligne.split(':')[1].strip()
        elif "Itinéraire :" in ligne:
            donnees['itineraire'] = ligne.split(':')[1].strip()
        elif "Formule choisie :" in ligne:
            donnees['formule'] = ligne.split(':')[1].strip()
        elif "Tarif indicatif :" in ligne:
            donnees['tarif'] = ligne.split(':')[1].strip()
    return donnees

def generer_html_validation(info):
    html = f"""
    <html>
    <head><meta charset="utf-8"></head>
    <body style="margin: 0; padding: 0; background-color: #121212; font-family: Arial, sans-serif; color: #ffffff;">
        <table align="center" border="0" cellpadding="0" cellspacing="0" width="600" style="background-color: #000000; margin-top: 30px; margin-bottom: 30px; border: 1px solid #222; border-collapse: collapse;">
            <tr>
                <td align="center" bgcolor="#000000" style="padding: 40px 0 20px 0; border-bottom: 3px solid #FFC107;">
                    <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: bold; letter-spacing: 2px;">AVIA PASSION</h1>
                    <p style="color: #FFC107; margin: 5px 0 0 0; font-size: 12px; text-transform: uppercase;">Simulation Aéronautique Professionnelle</p>
                </td>
            </tr>
            <tr>
                <td style="padding: 40px 30px 40px 30px;">
                    <h2 style="color: #FFC107; margin-top: 0; font-size: 20px;">👨‍✈️ Confirmation de votre session de vol</h2>
                    <p style="font-size: 14px; line-height: 22px; color: #e0e0e0;">
                        Bonjour <strong>{info.get('commandant', 'Commandant')}</strong>,<br><br>
                        Votre demande de réservation sur notre simulateur A320 a bien été enregistrée et validée. Préparez-vous à prendre les commandes !
                    </p>
                    <table border="0" cellpadding="10" cellspacing="0" width="100%" style="background-color: #1a1a1a; margin-top: 25px; border-left: 4px solid #FFC107;">
                        <tr><td style="color: #888888; font-size: 13px;">Profil :</td><td style="color: #ffffff; font-size: 13px; font-weight: bold;">{info.get('profil', 'N/A')}</td></tr>
                        <tr><td style="color: #888888; font-size: 13px;">Date :</td><td style="color: #ffffff; font-size: 13px; font-weight: bold;">{info.get('date', 'N/A')}</td></tr>
                        <tr><td style="color: #888888; font-size: 13px;">Heure :</td><td style="color: #ffffff; font-size: 13px; font-weight: bold;">{info.get('heure', 'N/A')}</td></tr>
                        <tr><td style="color: #888888; font-size: 13px;">Itinéraire :</td><td style="color: #ffffff; font-size: 13px; font-weight: bold; text-transform: uppercase;">{info.get('itineraire', 'N/A')}</td></tr>
                        <tr><td style="color: #888888; font-size: 13px;">Formule :</td><td style="color: #FFC107; font-size: 13px; font-weight: bold;">{info.get('formule', 'N/A')}</td></tr>
                        <tr><td style="color: #ffffff; font-size: 14px; font-weight: bold;">Total Indicatif :</td><td style="color: #FFC107; font-size: 16px; font-weight: bold;">{info.get('tarif', '110 €')}</td></tr>
                    </table>
                    <p style="font-size: 13px; color: #aaa; margin-top: 30px;"><em>Chaque bouton, chaque système complexe du Flight Management Computer est une étape vers l'excellence. À très bientôt dans le cockpit !</em></p>
                </td>
            </tr>
            <tr>
                <td bgcolor="#111111" style="padding: 20px 30px 20px 30px; text-align: center; border-top: 1px solid #222;">
                    <p style="margin: 0; color: #666666; font-size: 11px;">&copy; 2026 AVIA PASSION | Directeur Général : Youssouf Diarassouba</p>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """
    return html

def verifier_et_repondre():
    try:
        mail = imaplib.IMAP4_SSL('imap.gmail.com')
        mail.login(EMAIL_BOT, PASSWORD_APP)
        mail.select('inbox')
        status, data = mail.search(None, '(UNSEEN SUBJECT "AviaPassion")')

        for num in data[0].split():
            status, msg_data = mail.fetch(num, '(RFC822)')
            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)
            client_email = msg['From']
            client_email_clean = re.findall(r'[\w\.-]+@[\w\.-]+', client_email)[0]

            corps_texte = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        corps_texte = part.get_payload(decode=True).decode('utf-8', errors='ignore')
            else:
                corps_texte = msg.get_payload(decode=True).decode('utf-8', errors='ignore')

            infos = extraire_donnies_commande(corps_texte)
            if infos:
                print(f"Traitement pour {infos.get('commandant')}...")
                msg_retour = MIMEMultipart('alternative')
                msg_retour['Subject'] = f"[AviaPassion] Validation de votre Vol - {infos.get('commandant')}"
                msg_retour['From'] = f"AviaPassion <{EMAIL_BOT}>"
                msg_retour['To'] = client_email_clean
                html_content = generer_html_validation(infos)
                msg_retour.attach(MIMEText(html_content, 'html'))

                server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
                server.login(EMAIL_BOT, PASSWORD_APP)
                server.send_message(msg_retour)
                server.quit()
                print(f"Email envoyé à {client_email_clean}")
        mail.logout()
    except Exception as e:
        print(f"Erreur : {e}")

if __name__ == "__main__":
    print("Démarrage du robot d'automatisation AviaPassion (Fréquence : 1 seconde)...")
    
    while True:
        try:
            verifier_et_repondre()
        except Exception as e:
            print(f"Une erreur est survenue dans la boucle principale : {e}")
        
        # Pause de 1 seconde avant la prochaine vérification
        time.sleep(1)

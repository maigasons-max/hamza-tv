#!/usr/bin/env python3
"""Carte A5 avec QR code vers une boutique, pour le comptoir du commercant."""
import sys, json, io
import qrcode
from PIL import Image, ImageDraw, ImageFont

LARGEUR, HAUTEUR = 1480, 2100

def police(taille, gras=False):
    chemins = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if gras else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if gras else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for c in chemins:
        try:
            return ImageFont.truetype(c, taille)
        except Exception:
            continue
    return ImageFont.load_default()

def carte(cfg):
    or_ = (184, 134, 59)
    nuit = (20, 16, 12)
    creme = (245, 240, 230)

    im = Image.new("RGB", (LARGEUR, HAUTEUR), creme)
    d = ImageDraw.Draw(im)

    d.rectangle([0, 0, LARGEUR, 300], fill=nuit)
    d.rectangle([0, 300, LARGEUR, 312], fill=or_)

    f_nom = police(96, True)
    f_sous = police(44)
    f_petit = police(34)
    f_bas = police(38, True)

    nom = cfg.get("nom", "Boutique")
    l = d.textlength(nom, font=f_nom)
    while l > LARGEUR - 140 and f_nom.size > 48:
        f_nom = police(f_nom.size - 6, True)
        l = d.textlength(nom, font=f_nom)
    d.text((LARGEUR // 2, 150), nom, font=f_nom, fill=creme, anchor="mm")
    d.text((LARGEUR // 2, 250), "Boutique en ligne", font=f_sous, fill=or_, anchor="mm")

    d.text((LARGEUR // 2, 430), "Scannez, choisissez, commandez", font=police(52, True), fill=nuit, anchor="mm")

    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=12, border=2)
    qr.add_data(cfg["url"])
    qr.make(fit=True)
    img_qr = qr.make_image(fill_color=nuit, back_color="white").convert("RGB")
    taille = 820
    img_qr = img_qr.resize((taille, taille), Image.NEAREST)
    im.paste(img_qr, ((LARGEUR - taille) // 2, 520))
    d.rectangle([(LARGEUR - taille) // 2 - 8, 512, (LARGEUR + taille) // 2 + 8, 520 + taille + 8], outline=or_, width=6)

    d.text((LARGEUR // 2, 1450), cfg.get("baseline", "Commandez en un message"), font=f_sous, fill=nuit, anchor="mm")

    d.rectangle([80, 1560, LARGEUR - 80, 1780], fill=nuit)
    d.text((LARGEUR // 2, 1640), "Commande par WhatsApp", font=police(46, True), fill=creme, anchor="mm")
    d.text((LARGEUR // 2, 1712), cfg.get("tel", ""), font=police(46, True), fill=or_, anchor="mm")

    d.text((LARGEUR // 2, 1900), "Ouvert tous les jours", font=f_petit, fill=(110, 100, 88), anchor="mm")
    d.text((LARGEUR // 2, 1990), cfg.get("ville", "Ouagadougou"), font=f_bas, fill=or_, anchor="mm")

    sortie = cfg.get("sortie", "carte.png")
    im.save(sortie, optimize=True)
    return sortie

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    print("carte generee :", carte(cfg))

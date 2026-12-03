#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Usine a boutiques : genere une boutique en ligne complete pour un commercant.

Usage :
  python3 outils_boutique.py boutique.json

Le fichier JSON contient : nom, ville, whatsapp, accent, baseline, produits[].
Chaque produit : nom, prix, photo (URL ou chemin), description.
Sortie : boutique/<slug>.html, page autonome, commande par WhatsApp.
"""
import json
import os
import sys
import unicodedata

GABARIT = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{nom} · {ville}</title>
<meta name="description" content="{baseline}">
<style>
:root{{--accent:{accent};--ink:#14110c;--paper:#faf7f1;--line:rgba(20,17,12,.12)}}
*{{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}}
body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--paper);color:var(--ink);line-height:1.5}}
header{{padding:26px 20px 22px;background:var(--ink);color:var(--paper)}}
.marque{{font-size:12px;letter-spacing:.22em;text-transform:uppercase;color:var(--accent)}}
h1{{font-family:Georgia,serif;font-size:30px;line-height:1.15;margin:8px 0 6px;font-weight:600}}
.sous{{font-size:14px;opacity:.72;max-width:34ch}}
.ville{{margin-top:14px;font-size:12px;letter-spacing:.14em;text-transform:uppercase;opacity:.6}}
main{{padding:20px 16px 110px}}
.titre{{display:flex;align-items:baseline;justify-content:space-between;margin:6px 4px 14px}}
.titre h2{{font-family:Georgia,serif;font-size:19px;font-weight:600}}
.titre span{{font-size:12px;color:#8a8175}}
.grille{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.carte{{background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}}
.photo{{aspect-ratio:1;background:#efe9de;overflow:hidden}}
.photo img{{width:100%;height:100%;object-fit:cover;display:block}}
.corps{{padding:10px 12px 12px;display:flex;flex-direction:column;gap:4px;flex:1}}
.nom{{font-size:14px;font-weight:600;line-height:1.25}}
.prix{{font-size:15px;font-weight:700;color:var(--accent)}}
.prix small{{font-size:11px;font-weight:500;opacity:.7}}
.desc{{font-size:12px;color:#7d7468;line-height:1.35}}
.commander{{margin-top:8px;border:0;border-radius:9px;padding:10px;background:var(--ink);color:#fff;font-size:13px;font-weight:600;text-decoration:none;text-align:center}}
footer{{position:fixed;left:0;right:0;bottom:0;padding:12px 16px calc(12px + env(safe-area-inset-bottom));background:#fff;border-top:1px solid var(--line);display:flex;gap:10px;align-items:center}}
footer .qui{{flex:1;font-size:12px;color:#7d7468}}
footer a{{background:#25D366;color:#08331a;text-decoration:none;font-weight:700;font-size:14px;padding:12px 18px;border-radius:11px}}
.vide{{text-align:center;color:#8a8175;font-size:13px;padding:30px 0}}
</style>
</head>
<body>
<header>
  <div class="marque">{nom}</div>
  <h1>{baseline}</h1>
  <p class="sous">Commande directe sur WhatsApp, paiement a la livraison a {ville}.</p>
  <div class="ville">{ville} · Burkina Faso</div>
</header>
<main>
  <div class="titre"><h2>Nos articles</h2><span>{nb} disponibles</span></div>
  <div class="grille">{cartes}</div>
</main>
<footer>
  <div class="qui">Une question ? Ecrivez-nous, on repond vite.</div>
  <a href="https://wa.me/{tel}?text={message}">Commander</a>
</footer>
</body>
</html>
"""

CARTE = """<article class="carte">
  <div class="photo">{img}</div>
  <div class="corps">
    <div class="nom">{nom}</div>
    <div class="prix">{prix} <small>FCFA</small></div>
    <div class="desc">{desc}</div>
    <a class="commander" href="https://wa.me/{tel}?text={lien}">Commander</a>
  </div>
</article>"""


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return "".join(c if c.isalnum() else "-" for c in t.lower()).strip("-")[:40]


def fcfa(n):
    return f"{int(n):,}".replace(",", " ")


def construire(cfg):
    tel = "".join(c for c in str(cfg.get("whatsapp", "")) if c.isdigit())
    cartes = []
    for p in cfg.get("produits", []):
        photo = p.get("photo") or ""
        img = f'<img src="{photo}" alt="{p.get("nom","")}" loading="lazy">' if photo else ""
        texte = f"Bonjour {cfg['nom']}, je veux commander : {p['nom']} a {fcfa(p['prix'])} FCFA"
        lien = texte.replace(" ", "%20").replace("'", "%27")
        cartes.append(CARTE.format(
            img=img, nom=p.get("nom", ""), prix=fcfa(p.get("prix", 0)),
            desc=p.get("description", ""), tel=tel, lien=lien))
    if not cartes:
        cartes.append('<div class="vide">Les articles arrivent bientot.</div>')
    message = f"Bonjour%20{cfg['nom']}%2C%20je%20viens%20de%20votre%20boutique"
    return GABARIT.format(
        nom=cfg["nom"], ville=cfg.get("ville", "Ouagadougou"),
        accent=cfg.get("accent", "#C9A227"), baseline=cfg.get("baseline", "Nos articles, nos prix"),
        cartes="\n".join(cartes), nb=len(cfg.get("produits", [])), tel=tel, message=message)


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "boutique.json"
    cfg = json.load(open(src, encoding="utf-8"))
    os.makedirs("boutique", exist_ok=True)
    nom_fichier = f"boutique/{cfg.get('slug') or slug(cfg['nom'])}.html"
    open(nom_fichier, "w", encoding="utf-8").write(construire(cfg))
    print("boutique generee :", nom_fichier)

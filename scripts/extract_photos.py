Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#!/usr/bin/env python3
"""Estrae fotografie già pubblicate nel Bilancio sociale Angoli di Mondo 2025.

Manteniamo i file pubblicati nel repository, così la landing page non dipende
dal PDF o da siti esterni a ogni caricamento.
"""
from io import BytesIO
from pathlib import Path
import fitz
import requests
from PIL import Image, ImageOps

SOURCE = "https://www.angolidimondo.it/wp-content/uploads/2026/06/BILANCIO-SOCIALE-ADM-2026-su-fiscale-25-_compressed.pdf"
OUT = Path("assets")
OUT.mkdir(exist_ok=True)
reply = requests.get(SOURCE, headers={"User-Agent": "Mozilla/5.0 (compatible; AngoliDiMondoSite/1.0)"}, timeout=90)
reply.raise_for_status()
doc = fitz.open(stream=reply.content, filetype="pdf")
# Riferimenti delle immagini incorporati nel PDF pubblico. I ritagli sono stati
# controllati visivamente; mantenere indicazione della pagina di origine.
photos = [
    ("volontarie-riuso.jpg", 22, 242, None),
    ("riuso-mercato.jpg", 56, 377, (0, 0, 490, 260)),
    ("commercio-equo.jpg", 44, 335, (0, 0, 490, 260)),
    ("persone-lavoro.jpg", 16, 220, (0, 0, 1000, 260)),
    ("recupero-usato.jpg", 52, 371, None),
    ("equo-relazioni.jpg", 43, 328, None),
    ("educazione-padova-insegna.jpg", 58, 392, None),
]
for filename, page, xref, crop in photos:
    images_on_page = {entry[0] for entry in doc[page - 1].get_images(full=True)}
    if xref not in images_on_page:
        raise RuntimeError(f"Fotografia non trovata a pagina {page}: xref {xref}")
    item = doc.extract_image(xref)
    photo = Image.open(BytesIO(item["image"])).convert("RGB")
    if crop is not None:
        photo = photo.crop(crop)
    photo.save(OUT / filename, "JPEG", quality=82, optimize=True, progressive=True)
    print(f"{OUT / filename} <- Bilancio sociale 2025, pagina {page}, {photo.size}")
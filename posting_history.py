"""Private, human-maintained publishing records, separate from MP4 exports."""
from pathlib import Path

TEMPLATES = {
    "Historique-Instagram.csv": (
        "jour,fichier,statut,date_dublin,heure_dublin,compte,titre,id_instagram\n"
    ),
    "Historique-RedNote.md": (
        "# Historique RedNote\n\n"
        "| Jour | Fichier | Statut | Date (Dublin) | Heure | Titre |\n"
        "|---|---|---|---|---|---|\n"
    ),
    "Historique-TikTok.csv": (
        "jour,fichier,statut,date_dublin,heure_dublin,titre_anglais,titre_chinois,id_tiktok\n"
    ),
}


def ensure_histories(root):
    folder = Path(root) / "Suivi"
    folder.mkdir(mode=0o700, exist_ok=True)
    for name, header in TEMPLATES.items():
        try:
            with (folder / name).open("x", encoding="utf-8") as file:
                file.write(header)
        except FileExistsError:
            continue

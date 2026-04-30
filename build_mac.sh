#!/usr/bin/env bash
# Construction de "Juste le son" pour macOS

set -e

echo ""
echo "  ╔══════════════════════════════════════════════════════╗"
echo "  ║      Construction de \"Juste le son\" — macOS        ║"
echo "  ╚══════════════════════════════════════════════════════╝"
echo ""

# ── Vérifier Python 3 ────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo "  ERREUR : Python 3 est introuvable."
    echo "  Téléchargez-le sur https://python.org puis relancez ce script."
    exit 1
fi
echo "  [1/4] Python 3 détecté."

# ── Installer les dépendances ─────────────────────────────────
echo "  [2/4] Installation des dépendances (customtkinter, pyinstaller)..."
pip3 install --quiet customtkinter pyinstaller

# ── Vérifier le binaire ffmpeg ────────────────────────────────
echo "  [3/4] Vérification de ffmpeg..."
if [ ! -f "ffmpeg" ]; then
    echo ""
    echo "  ATTENTION : le binaire ffmpeg est introuvable dans ce dossier."
    echo ""
    echo "  Suivez ces étapes :"
    echo "    1. Allez sur :  https://evermeet.cx/ffmpeg/"
    echo "    2. Téléchargez la dernière version de ffmpeg"
    echo "    3. Copiez le binaire 'ffmpeg' dans ce dossier"
    echo "    4. Relancez ce script"
    echo ""
    exit 1
fi
chmod +x ffmpeg
echo "  ffmpeg trouvé."

# ── Construire l'application ──────────────────────────────────
echo "  [4/4] Construction de l'application..."
echo ""

pyinstaller \
    --onefile \
    --windowed \
    --name "Juste le son" \
    --add-binary "ffmpeg:." \
    juste_le_son.py

echo ""
echo "  ╔══════════════════════════════════════════════════════╗"
echo "  ║  TERMINÉ !                                          ║"
echo "  ║  L'application se trouve dans :  dist/              ║"
echo "  ╚══════════════════════════════════════════════════════╝"
echo ""
echo "  NOTE IMPORTANTE pour les collègues Mac :"
echo "  Au premier lancement, macOS bloquera l'app car elle n'est"
echo "  pas signée. Dites-leur de faire :"
echo "  Clic droit sur l'app → Ouvrir → Ouvrir quand même"
echo ""

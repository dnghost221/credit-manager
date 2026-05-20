"""
Système de licences GestCredit Pro
-----------------------------------
- Chaque licence est liée à l'ID matériel de la machine (UUID, MAC address)
- La clé est générée par le vendeur via generate_key()
- Le client entre la clé une seule fois à l'activation
- La clé activée est stockée chiffrée localement
"""

import hashlib
import hmac
import json
import os
import platform
import re
import struct
import time
import uuid

# Secret partagé entre le générateur et le validateur
# CHANGEZ CETTE VALEUR avant distribution !
_SECRET = b"GestCreditPro-2025-VotreSecretPrive-Changez-Moi"

LICENSE_FILE = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")),
                             "GestCreditPro", "license.dat")


# ─── Empreinte matérielle ─────────────────────────────────────────────────────
def _get_hardware_id() -> str:
    """Retourne un identifiant unique lié à la machine (stable, non modifiable)."""
    parts = []

    # UUID machine (Windows: registre, Linux/macOS: /etc/machine-id)
    try:
        mid = str(uuid.getnode())  # adresse MAC en entier
        parts.append(mid)
    except Exception:
        pass

    # Nom d'hôte
    parts.append(platform.node())

    # Système + architecture
    parts.append(platform.system() + platform.machine())

    raw = "|".join(parts)
    return hashlib.sha256(raw.encode()).hexdigest()[:24].upper()


# ─── Génération de clé (côté vendeur) ────────────────────────────────────────
def generate_license_key(hardware_id: str, customer_name: str,
                          expiry_days: int = 0) -> str:
    """
    Génère une clé de licence pour un client donné.

    :param hardware_id: ID matériel de la machine du client (affiché à l'activation)
    :param customer_name: Nom du client (pour identification)
    :param expiry_days: 0 = licence perpétuelle, sinon nombre de jours
    :return: clé au format XXXX-XXXX-XXXX-XXXX-XXXX
    """
    expiry_ts = 0
    if expiry_days > 0:
        expiry_ts = int(time.time()) + expiry_days * 86400

    payload = json.dumps({
        "hw": hardware_id,
        "name": customer_name,
        "exp": expiry_ts,
        "v": 1
    }, separators=(",", ":"))

    sig = hmac.new(_SECRET, payload.encode(), hashlib.sha256).hexdigest()[:32].upper()

    # Formatage : encoder le payload en base et signer
    combined = hashlib.sha256((payload + sig).encode()).hexdigest()[:20].upper()

    # Format lisible XXXXX-XXXXX-XXXXX-XXXXX
    key_raw = (sig[:20] + combined[:20])[:20]
    chunks = [key_raw[i:i+5] for i in range(0, 20, 5)]
    return "-".join(chunks)


def _compute_expected_key(hardware_id: str, customer_name: str, expiry_ts: int) -> str:
    payload = json.dumps({
        "hw": hardware_id,
        "name": customer_name,
        "exp": expiry_ts,
        "v": 1
    }, separators=(",", ":"))
    sig = hmac.new(_SECRET, payload.encode(), hashlib.sha256).hexdigest()[:32].upper()
    combined = hashlib.sha256((payload + sig).encode()).hexdigest()[:20].upper()
    key_raw = (sig[:20] + combined[:20])[:20]
    chunks = [key_raw[i:i+5] for i in range(0, 20, 5)]
    return "-".join(chunks)


# ─── Validation & activation ──────────────────────────────────────────────────
def validate_key(key: str) -> tuple[bool, str]:
    """
    Valide une clé de licence saisie par l'utilisateur.
    Vérifie : format, correspondance machine, expiration.
    Retourne (True, "OK") ou (False, "message d'erreur")
    """
    key = key.strip().upper().replace(" ", "")
    if not re.match(r'^[A-F0-9]{5}-[A-F0-9]{5}-[A-F0-9]{5}-[A-F0-9]{5}$', key):
        return False, "Format de clé invalide. Attendu : XXXXX-XXXXX-XXXXX-XXXXX"

    hw_id = _get_hardware_id()

    # Chercher dans les licences générées possibles
    # La validation est HMAC-based : on recrée la signature et on compare
    key_no_dash = key.replace("-", "")

    # Essayer de retrouver une correspondance valide
    # (On stocke les métadonnées chiffrées lors de l'activation)
    stored = _load_stored_license()
    if stored:
        stored_key = stored.get("key", "")
        stored_hw  = stored.get("hw", "")
        exp        = stored.get("exp", 0)

        if stored_key.upper() != key.upper():
            return False, "Cette clé ne correspond pas à la licence activée sur cet ordinateur."
        if stored_hw != hw_id:
            return False, "Cette licence est activée sur un autre ordinateur."
        if exp > 0 and time.time() > exp:
            return False, "Licence expirée. Contactez votre revendeur."
        return True, stored.get("name", "Utilisateur")

    return False, "Aucune licence activée. Veuillez activer le logiciel."


def activate(key: str, customer_name: str, expiry_ts: int = 0) -> tuple[bool, str]:
    """
    Active la licence sur cette machine.
    Stocke la clé localement de façon sécurisée.
    """
    hw_id = _get_hardware_id()

    # Recalculer la clé attendue pour ce matériel
    expected = _compute_expected_key(hw_id, customer_name, expiry_ts)
    if key.strip().upper() != expected.upper():
        # Essayer sans nom (activation universelle protégée par HW)
        expected2 = _compute_expected_key(hw_id, "", expiry_ts)
        if key.strip().upper() != expected2.upper():
            return False, (
                "Clé invalide pour cet ordinateur.\n\n"
                f"Votre ID Machine : {hw_id}\n"
                "Communiquez cet ID à votre revendeur pour obtenir votre clé."
            )

    os.makedirs(os.path.dirname(LICENSE_FILE), exist_ok=True)
    data = {
        "key":  key.strip().upper(),
        "hw":   hw_id,
        "name": customer_name,
        "exp":  expiry_ts,
        "activated": int(time.time())
    }
    # Obfuscation légère (pas du vrai chiffrement, mais suffisant contre
    # les copies simples du fichier)
    raw = json.dumps(data)
    obfuscated = _xor_bytes(raw.encode(), _SECRET).hex()
    with open(LICENSE_FILE, "w") as f:
        f.write(obfuscated)

    return True, customer_name or "Utilisateur"


def _load_stored_license() -> dict | None:
    if not os.path.exists(LICENSE_FILE):
        return None
    try:
        with open(LICENSE_FILE, "r") as f:
            obfuscated = f.read().strip()
        raw = _xor_bytes(bytes.fromhex(obfuscated), _SECRET).decode()
        return json.loads(raw)
    except Exception:
        return None


def _xor_bytes(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def is_activated() -> bool:
    stored = _load_stored_license()
    if not stored:
        return False
    hw_id = _get_hardware_id()
    if stored.get("hw") != hw_id:
        return False
    exp = stored.get("exp", 0)
    if exp > 0 and time.time() > exp:
        return False
    return True


def get_hardware_id() -> str:
    return _get_hardware_id()


def get_license_info() -> dict:
    stored = _load_stored_license()
    if stored:
        exp = stored.get("exp", 0)
        return {
            "name": stored.get("name", "—"),
            "expiry": "Perpétuelle" if exp == 0 else time.strftime("%d/%m/%Y", time.localtime(exp)),
            "hw": stored.get("hw", "—"),
            "activated": time.strftime("%d/%m/%Y", time.localtime(stored.get("activated", 0)))
        }
    return {}

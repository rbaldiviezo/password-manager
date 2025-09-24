import base64
import os
from typing import Dict, Optional, List
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import sqlite3

class PasswordManager:
    def __init__(self, db_path: str = "passwords.db", master_password: str = ""):
        self.db_path = db_path
        self._init_database()

        salt = self._get_or_create_salt()
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=390000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(master_password.encode()))
        self.fernet = Fernet(key)

        self._verify_or_initialize_master()

    def _init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service TEXT NOT NULL,
                username TEXT NOT NULL,
                encrypted_password BLOB NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS meta (
                k TEXT PRIMARY KEY,
                v BLOB
            )
        ''')

        conn.commit()
        conn.close()

    def _get_or_create_salt(self) -> bytes:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT v FROM meta WHERE k = 'salt'")
        row = cursor.fetchone()
        if row is not None and row[0] is not None:
            salt = row[0]
            conn.close()
            return salt
        salt = os.urandom(16)
        cursor.execute("INSERT OR REPLACE INTO meta (k, v) VALUES ('salt', ?)", (salt,))
        conn.commit()
        conn.close()
        return salt

    def _verify_or_initialize_master(self) -> None:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT v FROM meta WHERE k = 'verifier'")
        row = cursor.fetchone()
        if row is None:
            sentinel_plain = b"password-manager-verifier-1"
            encrypted = self.fernet.encrypt(sentinel_plain)
            cursor.execute("INSERT INTO meta (k, v) VALUES ('verifier', ?)", (encrypted,))
            conn.commit()
            conn.close()
            return
        encrypted = row[0]
        conn.close()
        try:
            decrypted = self.fernet.decrypt(encrypted)
            if decrypted != b"password-manager-verifier-1":
                raise ValueError("Master password incorrecta")
        except Exception as exc:
            raise ValueError("Master password incorrecta") from exc

    def add_password(self, service: str, username: str, password: str) -> bool:
        try:
            encrypted_password = self.fernet.encrypt(password.encode())

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO passwords (service, username, encrypted_password) VALUES (?, ?, ?)",
                (service, username, encrypted_password)
            )

            conn.commit()
            conn.close()

            print(f"Contraseña para {service} guardada correctamente.")
            return True

        except Exception as e:
            print(f"Error al guardar contraseña: {e}")
            return False

    def get_password(self, service: str) -> Optional[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT username, encrypted_password FROM passwords WHERE service = ?",
            (service,)
        )
        result = cursor.fetchone()
        conn.close()

        if not result:
            print(f"No se encontró contraseña para {service}.")
            return None

        username, encrypted_password = result

        try:
            decrypted_password = self.fernet.decrypt(encrypted_password).decode()
            return {
                'service': service,
                'username': username,
                'password': decrypted_password
            }
        except Exception as e:
            print(f"Error al desencriptar contraseña: {e}")
            return None

    def list_services(self) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT service, username, created_at FROM passwords ORDER BY service")
        results = cursor.fetchall()
        conn.close()

        services = []
        for service, username, created_at in results:
            services.append({
                'service': service,
                'username': username,
                'created_at': created_at
            })

        return services

    def delete_password(self, service: str) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM passwords WHERE service = ?", (service,))
        if cursor.fetchone()[0] == 0:
            print(f"No se encontró {service} en el gestor.")
            conn.close()
            return False

        cursor.execute("DELETE FROM passwords WHERE service = ?", (service,))
        conn.commit()
        conn.close()

        print(f"Contraseña de {service} eliminada correctamente.")
        return True
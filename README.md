# Password Manager (Consola)

Gestor de contraseñas simple en Python con cifrado simétrico usando `cryptography.Fernet`.

## Requisitos

- Python 3.10+
- Dependencias: ver `requirements.txt`

Instalación de dependencias:

```bash
pip install -r requirements.txt
```

## Uso

Ejecuta la aplicación de consola:

```bash
python main.py
```

Se te pedirá una master password. Esta contraseña se usa para derivar la clave de cifrado (PBKDF2-HMAC-SHA256 con `salt` persistido en la base de datos). Necesitarás la misma master password para acceder a los datos en el futuro.

Funciones disponibles:

- Agregar nueva contraseña (se cifra y guarda en SQLite)
- Buscar contraseña por servicio (se descifra y muestra)
- Listar servicios almacenados
- Eliminar contraseña

### Comportamiento y flujo de master password

- Primer uso: si la base de datos no tiene inicializado el verificador, se crea automáticamente un "verificador" cifrado que permitirá validar la master password en futuras ejecuciones.
- Verificación: en cada inicio se valida la master password intentando descifrar el verificador.
- Reintentos: si la master password es incorrecta, el programa permite hasta 3 intentos antes de salir.

## Detalles de seguridad

- Cifrado simétrico mediante `Fernet`.
- Clave derivada desde la master password con PBKDF2 (390,000 iteraciones) y `salt` almacenado en la tabla `meta`.
- Las contraseñas nunca se guardan en texto plano.

Recomendaciones:
- Usa una master password fuerte.
- Haz respaldo del archivo `passwords.db` (incluye la `salt`).

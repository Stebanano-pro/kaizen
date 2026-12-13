# Configuración de MySQL/MariaDB con XAMPP

Esta guía deja Kaizen listo para ejecutarse contra la base de datos local de XAMPP. La carpeta `xampp/` no se versiona porque es una instalación portátil completa; el repositorio solo contiene el código de la aplicación y las migraciones.

## 1. Rutas de este equipo

```text
XAMPP:  E:\Kaizen\xampp
MySQL:  E:\Kaizen\xampp\mysql\bin
Apache: E:\Kaizen\xampp\apache\bin
```

Si el proyecto se copia a otra ruta, ajusta `E:/Kaizen/xampp` en:

- `xampp\mysql\bin\my.ini`
- `xampp\apache\conf\httpd.conf`
- `.env` (ruta de la base de datos no aplica, pero sí la URL de conexión)

## 2. Arrancar los servicios

### MySQL/MariaDB

```powershell
& 'E:\Kaizen\xampp\mysql\bin\mysqld.exe' --defaults-file='E:\Kaizen\xampp\mysql\bin\my.ini' --standalone --console
```

La ventana debe permanecer abierta. Es normal que el comando no devuelva el prompt.

### Apache (solo para phpMyAdmin)

```powershell
Start-Process 'E:\Kaizen\xampp\apache\bin\httpd.exe' -WorkingDirectory 'E:\Kaizen\xampp'
```

Kaizen no necesita Apache. Apache solo se usa para abrir `http://127.0.0.1/phpmyadmin`.

### Kaizen

```powershell
cd E:\Kaizen
.\.venv\Scripts\python.exe -m app.main
```

Interfaz: `http://127.0.0.1:8080`

## 3. Crear la base y el usuario

XAMPP trae `root` sin contraseña por defecto.

```powershell
$MYSQL = 'E:\Kaizen\xampp\mysql\bin'

& "$MYSQL\mysql.exe" -u root -h 127.0.0.1 -e "CREATE DATABASE IF NOT EXISTS kaizen CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

& "$MYSQL\mysql.exe" -u root -h 127.0.0.1 -e "CREATE USER IF NOT EXISTS 'kaizen_app'@'localhost' IDENTIFIED BY 'TU_CLAVE_LOCAL'; CREATE USER IF NOT EXISTS 'kaizen_app'@'127.0.0.1' IDENTIFIED BY 'TU_CLAVE_LOCAL';"

& "$MYSQL\mysql.exe" -u root -h 127.0.0.1 -e "GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES, DROP ON kaizen.* TO 'kaizen_app'@'localhost'; GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES, DROP ON kaizen.* TO 'kaizen_app'@'127.0.0.1'; FLUSH PRIVILEGES;"
```

## 4. Configurar `.env`

```dotenv
KAIZEN_ENVIRONMENT=development
KAIZEN_DATABASE_URL=mysql+pymysql://kaizen_app:TU_CLAVE_LOCAL@127.0.0.1:3306/kaizen?charset=utf8mb4
```

Mantén la `KAIZEN_SECRET_KEY` existente. Si usas otra contraseña con caracteres especiales, codifícala:

```powershell
.\.venv\Scripts\python.exe -c "from urllib.parse import quote_plus; print(quote_plus('TU_CLAVE'))"
```

## 5. Crear el esquema vacío

```powershell
cd E:\Kaizen
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic check
```

Resultado esperado:

```text
0003_privacy_consent (head)
No new upgrade operations detected.
```

La base queda con las tablas y sin usuarios ni movimientos:

```powershell
& 'E:\Kaizen\xampp\mysql\bin\mysql.exe' -u kaizen_app -p -h 127.0.0.1 kaizen -e "SHOW TABLES; SELECT COUNT(*) FROM users;"
```

## 6. Dejar la base vacía de nuevo

Si necesitas reiniciar la demostración sin datos:

```powershell
& 'E:\Kaizen\xampp\mysql\bin\mysql.exe' -u root -h 127.0.0.1 -e "DROP DATABASE IF EXISTS kaizen; CREATE DATABASE kaizen CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
cd E:\Kaizen
.\.venv\Scripts\python.exe -m alembic upgrade head
```

## 7. Verificar datos

Después de registrar un usuario y movimientos en la interfaz:

```powershell
& 'E:\Kaizen\xampp\mysql\bin\mysql.exe' -u kaizen_app -p -h 127.0.0.1 kaizen -e "SELECT id, email FROM users; SELECT id, description, amount, occurred_on FROM transactions;"
```

## 8. Detener los servicios

```powershell
Get-NetTCPConnection -LocalPort 8080 -State Listen | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
Stop-Process -Name httpd -Force
& 'E:\Kaizen\xampp\mysql\bin\mysqladmin.exe' -u root -h 127.0.0.1 shutdown
```

## 9. Problemas conocidos

### `Can't change dir to 'c:\xampp\mysql\data'`

Existe un `my.ini` viejo en `xampp\mysql\data` que apunta a la ruta anterior. Renómbralo:

```powershell
Rename-Item 'E:\Kaizen\xampp\mysql\data\my.ini' 'E:\Kaizen\xampp\mysql\data\my.ini.bak' -Force
```

### `Aria recovery failed`

Ocurre si MySQL se cierra de golpe. Con MySQL detenido:

```powershell
$ARIA = 'E:\Kaizen\xampp\mysql\bin\aria_chk.exe'
Get-ChildItem 'E:\Kaizen\xampp\mysql\data' -Recurse -Filter '*.MAI' | ForEach-Object {
    & $ARIA -r $_.FullName
}
Remove-Item 'E:\Kaizen\xampp\mysql\data\aria_log.*' -Force -ErrorAction SilentlyContinue
```

Luego vuelve a arrancar MySQL. Si el usuario `kaizen_app` desaparece tras la recuperación, vuelve a ejecutar el paso 3.

### `Access denied for user 'kaizen_app'`

Vuelve a ejecutar el paso 3 y confirma que `.env` usa la misma contraseña.

## 10. Presentar desde otro equipo

El repositorio no incluye `xampp/`. Para presentar desde otro PC tienes dos opciones:

1. **Copiar la carpeta completa `E:\Kaizen`** (incluyendo `xampp/` y `.env`) al mismo path `E:\Kaizen` del otro equipo. Así la base vacía ya viaja con XAMPP y solo hay que arrancar los servicios.
2. **Instalar XAMPP en el otro PC** y ejecutar una vez los pasos 2 a 5. Después, en la presentación, solo se arrancan MySQL, Apache (si se usa phpMyAdmin) y Kaizen.

Si otro equipo va a abrir Kaizen por red, cambia en `.env`:

```dotenv
KAIZEN_HOST=0.0.0.0
```

y permite el puerto `8080` en el firewall de Windows. Luego abre `http://IP_DEL_EQUIPO:8080` desde el otro PC.

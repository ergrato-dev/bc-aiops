# Preparar el entorno

Instalas cinco herramientas y compruebas cada una. Reserva 45 minutos.

| Herramienta | ¿Para qué la usas? |
|---|---|
| Ubuntu 24.04 | Sistema donde ejecutas todos los comandos |
| Git | Descargar el bootcamp y guardar la historia de tu proyecto |
| curl y jq | Hacer peticiones HTTP y leer respuestas JSON |
| uv | Instalar Python y las librerías de cada proyecto |
| Docker | Ejecutar bases de datos y servicios sin instalarlos en tu sistema |

**Requisitos:** 16 GB de RAM, 60 GB libres en disco y permisos de administrador.

## 1. Tener una terminal de Ubuntu 24.04

**Si usas Ubuntu 24.04**, abre la aplicación *Terminal* y pasa al paso 2.

**Si usas Windows 10 u 11**, instala WSL, que ejecuta Ubuntu dentro de Windows:

1. Abre *PowerShell* como administrador: menú Inicio, escribe `PowerShell`, clic derecho, **Ejecutar como administrador**.
2. Ejecuta:

   ```powershell
   wsl --install -d Ubuntu-24.04
   ```

3. Reinicia si te lo pide. Al abrirse Ubuntu, crea un usuario y una contraseña. Al escribir la contraseña no se ve nada en pantalla: es normal.
4. WSL usa por defecto la mitad de la RAM. Para darle 12 GB, ejecuta `notepad "$env:USERPROFILE\.wslconfig"` en PowerShell, acepta crear el archivo y escribe:

   ```ini
   [wsl2]
   memory=12GB
   ```

5. Guarda, ejecuta `wsl --shutdown` en PowerShell y vuelve a abrir Ubuntu.

Desde aquí, **todos los comandos se ejecutan en la terminal de Ubuntu**.

Comprueba la versión:

```bash
grep PRETTY_NAME /etc/os-release
```

La salida empieza por `PRETTY_NAME="Ubuntu 24.04`.

## 2. Git, curl y jq

`sudo` ejecuta un comando como administrador; te pedirá tu contraseña. `apt-get update` actualiza la lista de programas disponibles y `apt-get install` los instala.

```bash
sudo apt-get update
sudo apt-get install -y git curl jq ca-certificates
```

Dile a Git quién eres. Cambia los dos valores por los tuyos; quedan escritos en cada versión que guardes:

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tu-correo@example.com"
```

## 3. uv

`uv` instala Python y gestiona las librerías de cada proyecto por separado. No necesitas instalar Python por tu cuenta. Descargas una versión exacta y compruebas su huella `sha256`: si el archivo se alteró en el camino, la huella no coincide.

```bash
cd ~
UV_FILE="uv-$(uname -m)-unknown-linux-gnu"
curl -fLO "https://github.com/astral-sh/uv/releases/download/0.13.14/$UV_FILE.tar.gz"
curl -fLO "https://github.com/astral-sh/uv/releases/download/0.13.14/$UV_FILE.tar.gz.sha256"
sha256sum -c "$UV_FILE.tar.gz.sha256"
```

La última línea tiene que terminar en `OK`. Si termina en `FAILED`, borra los dos archivos y descárgalos otra vez. Con `OK`, instálalo:

```bash
tar -xzf "$UV_FILE.tar.gz"
mkdir -p ~/.local/bin
mv "$UV_FILE/uv" "$UV_FILE/uvx" ~/.local/bin/
rm -r "$UV_FILE" "$UV_FILE.tar.gz" "$UV_FILE.tar.gz.sha256"
```

Cierra la terminal, abre otra y comprueba:

```bash
uv --version
```

La salida empieza por `uv 0.13.14`. Si aparece `command not found`, ejecuta esta línea, que añade la carpeta a las rutas donde la terminal busca programas, y abre otra terminal:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
```

## 4. Docker

Instalas Docker desde su repositorio oficial. El primer bloque guarda la clave con la que Docker firma sus paquetes y registra el repositorio:

```bash
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu noble stable" | sudo tee /etc/apt/sources.list.d/docker.list
sudo apt-get update
```

El segundo instala el motor, el cliente y el plugin Compose:

```bash
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Por defecto solo el administrador puede usar Docker. Añade tu usuario al grupo `docker`:

```bash
sudo usermod -aG docker "$USER"
```

> [!WARNING]
> Pertenecer al grupo `docker` equivale a ser administrador del equipo. Hazlo solo en tu equipo personal.

Cierra la sesión y vuelve a entrar. En WSL, ejecuta `wsl --shutdown` en PowerShell y abre Ubuntu otra vez. Comprueba:

```bash
docker version --format '{{.Server.Version}}'
docker compose version
```

La primera línea muestra la versión del motor (29 o superior) y la segunda la de Compose. Si dice `permission denied`, todavía no has reiniciado la sesión. Si dice `Cannot connect to the Docker daemon`, arráncalo con `sudo systemctl start docker`.

## 5. Descargar el bootcamp

```bash
cd ~
git clone https://github.com/ergrato-dev/bc-aiops.git
cd ~/bc-aiops
./scripts/verificar-semana.sh --doctor
```

El último comando revisa todo lo anterior. Termina en `Tu equipo está listo.` Cada línea `FALTA` dice qué paso repetir.

Para recibir las semanas nuevas:

```bash
cd ~/bc-aiops
git pull
```

## Dónde trabajas

| Carpeta | Contenido | ¿La modificas? |
|---|---|---|
| `~/bc-aiops` | El bootcamp | No: solo lees y copias |
| `~/aiops-biblioteca` | Las prácticas guiadas, con el dominio de ejemplo | Sí |
| `~/aiops-tu-dominio` | Tu proyecto, el que entregas | Sí |

El símbolo `~` es tu carpeta personal, por ejemplo `/home/ana`.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Documentación general](README.md) | [Proyecto hilo conductor →](proyecto-hilo-conductor.md) |

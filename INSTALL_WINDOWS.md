# Guía de Instalación para Windows

Esta guía proporciona instrucciones paso a paso para instalar y configurar el servidor MCP Voice-to-Text en Windows.

## Paso 1: Instalar Python

1. Descarga Python 3.10 o superior desde [python.org](https://www.python.org/downloads/)
2. Durante la instalación:
   - ✅ Marca "Add Python to PATH"
   - ✅ Selecciona "Install for all users" (opcional)
3. Verifica la instalación:
   ```cmd
   python --version
   ```

## Paso 2: Instalar Visual C++ Build Tools (Requerido)

Algunas dependencias de Python necesitan compilarse en Windows.

1. Descarga [Build Tools for Visual Studio](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
2. Ejecuta el instalador
3. Selecciona "Desktop development with C++"
4. Instala (puede tardar varios minutos)

## Paso 3: Instalar FFmpeg (Opcional pero Recomendado)

FFmpeg mejora la compatibilidad de audio.

### Opción A: Con Chocolatey (Recomendado)

1. Instala Chocolatey desde [chocolatey.org](https://chocolatey.org/install)
2. Abre PowerShell como Administrador:
   ```powershell
   choco install ffmpeg -y
   ```

### Opción B: Manual

1. Descarga FFmpeg desde [ffmpeg.org](https://ffmpeg.org/download.html)
2. Extrae el ZIP en `C:\ffmpeg`
3. Añade `C:\ffmpeg\bin` al PATH del sistema:
   - Inicio → "variables de entorno"
   - Variables del sistema → Path → Editar
   - Añadir `C:\ffmpeg\bin`

## Paso 4: Clonar el Repositorio

```cmd
cd C:\
git clone https://github.com/yeagob/mcp-voice-to-text-server.git
cd mcp-voice-to-text-server
```

## Paso 5: Crear Entorno Virtual

```cmd
python -m venv venv
venv\Scripts\activate.bat
```

Tu prompt debería cambiar para mostrar `(venv)`.

## Paso 6: Instalar Dependencias

```cmd
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Nota**: Esta instalación puede tardar varios minutos, especialmente PyTorch (~1-2 GB).

### Si hay problemas con PyTorch:

Instala la versión CPU específica:
```cmd
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

## Paso 7: Configurar Claude Desktop

1. Ubica tu instalación Python y el servidor:
   ```cmd
   echo %CD%
   where python
   ```

   Anota estas rutas. Por ejemplo:
   - Servidor: `C:\mcp-voice-to-text-server\src\server.py`
   - Python: `C:\mcp-voice-to-text-server\venv\Scripts\python.exe`

2. Abre el archivo de configuración de Claude Desktop:
   - Presiona `Win + R`
   - Escribe: `%APPDATA%\Claude`
   - Abre o crea `claude_desktop_config.json`

3. Añade esta configuración (ajusta las rutas):

```json
{
  "mcpServers": {
    "voice-to-text": {
      "command": "C:\\mcp-voice-to-text-server\\venv\\Scripts\\python.exe",
      "args": [
        "C:\\mcp-voice-to-text-server\\src\\server.py"
      ]
    }
  }
}
```

**Importante**:
- Usa `\\` (doble barra invertida) en las rutas JSON
- Usa rutas absolutas completas
- No uses rutas con espacios si es posible

## Paso 8: Configurar Permisos de Micrófono

1. Inicio → Configuración → Privacidad → Micrófono
2. Activa "Permitir que las aplicaciones accedan al micrófono"
3. Asegúrate de que Python tenga permiso

## Paso 9: Probar el Servidor (Opcional)

Antes de usarlo con Claude, prueba que funcione:

```cmd
cd C:\mcp-voice-to-text-server
venv\Scripts\activate.bat
python src\server.py
```

El servidor debería iniciar y mostrar:
```
INFO - Loading Whisper model...
INFO - Whisper model loaded successfully
INFO - Starting MCP Voice-to-Text Server...
```

Presiona `Ctrl+C` para detener.

## Paso 10: Reiniciar Claude Desktop

1. Cierra completamente Claude Desktop:
   - Click derecho en la bandeja del sistema
   - Salir
2. Abre Claude Desktop nuevamente
3. El servidor debería cargarse automáticamente

## Verificación

En Claude Desktop, intenta:

```
"Por favor usa la herramienta voice_to_prompt"
```

Deberías ver que Claude invoca la herramienta y comienza a grabar.

## Solución de Problemas Comunes en Windows

### Error: "python no se reconoce como comando"

- Python no está en el PATH
- Reinstala Python marcando "Add to PATH"
- O usa la ruta completa: `C:\Python310\python.exe`

### Error: "Microsoft Visual C++ 14.0 is required"

- Instala Visual C++ Build Tools (Paso 2)

### Error: "No se puede acceder al micrófono"

1. Verifica permisos (Paso 8)
2. Cierra otras aplicaciones que usen el micrófono
3. Prueba con otro micrófono

### Error: "Cannot connect to MCP server"

1. Verifica que las rutas en `claude_desktop_config.json` sean correctas
2. Usa `\\` en lugar de `\` en las rutas JSON
3. Verifica que el archivo `server.py` exista en la ruta especificada

### Whisper muy lento

- Usa el modelo "tiny" o "base" (edita `src/server.py`)
- Considera usar GPU si tienes una NVIDIA:
  ```cmd
  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
  ```

### El servidor se cierra inmediatamente

- Revisa los logs en Claude Desktop
- Verifica que todas las dependencias estén instaladas
- Intenta ejecutar el servidor manualmente (Paso 9) para ver errores

## Actualizar el Servidor

Para obtener nuevas versiones:

```cmd
cd C:\mcp-voice-to-text-server
git pull
venv\Scripts\activate.bat
pip install -r requirements.txt --upgrade
```

Luego reinicia Claude Desktop.

## Desinstalación

1. Elimina la configuración de `%APPDATA%\Claude\claude_desktop_config.json`
2. Reinicia Claude Desktop
3. Elimina la carpeta `C:\mcp-voice-to-text-server`

---

**¿Necesitas ayuda?** Abre un issue en [GitHub](https://github.com/yeagob/mcp-voice-to-text-server/issues)

# MCP Voice-to-Text Server 🎤

Servidor MCP (Model Context Protocol) que proporciona herramientas de conversión de voz a texto utilizando OpenAI Whisper. Permite a los modelos de IA capturar entrada de voz del usuario para consultas o dictado.

## 🌟 Características

- **Conversión de voz a texto local** usando Whisper de OpenAI
- **Detección automática de pausas** para finalizar la grabación
- **Dos herramientas disponibles**:
  - `voice_to_prompt`: Captura voz y la convierte en texto para usar como prompt
  - `voice_to_clipboard`: Captura voz con marcador "punto y final" y copia al portapapeles
- **Compatible con Windows** (y otros sistemas operativos)
- **Procesamiento completamente local** - no envía datos a servicios externos

## 📋 Requisitos Previos

- **Python 3.10 o superior**
- **Micrófono** configurado y funcionando
- **Git** (para clonar el repositorio)

### Windows

En Windows necesitarás también:
- [Microsoft Visual C++ 14.0 o superior](https://visualstudio.microsoft.com/visual-cpp-build-tools/) (para compilar algunas dependencias)
- **ffmpeg** (opcional, para mejor compatibilidad de audio):
  ```bash
  # Con Chocolatey:
  choco install ffmpeg

  # O descarga desde: https://ffmpeg.org/download.html
  ```

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/yeagob/mcp-voice-to-text-server.git
cd mcp-voice-to-text-server
```

### 2. Crear entorno virtual (recomendado)

```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Windows (CMD)
python -m venv venv
venv\Scripts\activate.bat

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Nota**: La primera vez que ejecutes el servidor, Whisper descargará el modelo base (~140 MB). Esto puede tardar unos minutos dependiendo de tu conexión.

## ⚙️ Configuración con Claude Desktop

### Windows

1. Edita el archivo de configuración de Claude Desktop:
   ```
   %APPDATA%\Claude\claude_desktop_config.json
   ```

2. Añade la configuración del servidor MCP:

```json
{
  "mcpServers": {
    "voice-to-text": {
      "command": "C:\\ruta\\a\\tu\\venv\\Scripts\\python.exe",
      "args": [
        "C:\\ruta\\a\\mcp-voice-to-text-server\\src\\server.py"
      ]
    }
  }
}
```

**Importante**: Reemplaza las rutas con las rutas absolutas reales de tu sistema.

### Linux/Mac

1. Edita el archivo de configuración:
   ```bash
   # Mac
   ~/Library/Application Support/Claude/claude_desktop_config.json

   # Linux
   ~/.config/Claude/claude_desktop_config.json
   ```

2. Añade la configuración:

```json
{
  "mcpServers": {
    "voice-to-text": {
      "command": "/ruta/a/tu/venv/bin/python",
      "args": [
        "/ruta/a/mcp-voice-to-text-server/src/server.py"
      ]
    }
  }
}
```

### 3. Reiniciar Claude Desktop

Cierra completamente Claude Desktop y vuelve a abrirlo para que cargue la nueva configuración.

## 🎯 Uso

Una vez configurado, puedes pedirle a Claude que use las herramientas de voz:

### Herramienta 1: `voice_to_prompt`

Para hacer una consulta por voz:

```
Usuario: "Usa voice_to_prompt para escuchar mi pregunta"

Claude: [Invoca la herramienta, comienza a grabar]
🎤 Recording started... Speak now!

Usuario: [Habla por el micrófono] "¿Cuál es la capital de Francia?"
[Pausa de 2 segundos]

Claude: [Recibe el texto] "He recibido tu pregunta: ¿Cuál es la capital de Francia?
        La capital de Francia es París..."
```

### Herramienta 2: `voice_to_clipboard`

Para dictar texto al portapapeles:

```
Usuario: "Usa voice_to_clipboard para que pueda dictar un email"

Claude: [Invoca la herramienta, comienza a grabar]
🎤 Recording started... Speak now!

Usuario: [Habla] "Estimado cliente, nos complace informarle que su pedido
         ha sido procesado exitosamente. punto y final"
[Pausa de 2 segundos]

Claude: ✅ Texto copiado al portapapeles exitosamente

        Texto copiado:
        Estimado cliente, nos complace informarle que su pedido
        ha sido procesado exitosamente.
```

**Importante**: Para usar `voice_to_clipboard`, debes decir "**punto y final**" al terminar tu dictado. El texto (sin el marcador) se copiará automáticamente al portapapeles.

## 🔧 Configuración Avanzada

### Cambiar el modelo de Whisper

En `src/server.py`, línea 29, puedes cambiar el modelo:

```python
# Modelos disponibles (de menor a mayor precisión/recursos):
# "tiny", "base", "small", "medium", "large"
whisper_model = whisper.load_model("base")  # Cambia "base" por otro modelo
```

**Recomendaciones**:
- `tiny` o `base`: Para hardware limitado, más rápido
- `small`: Buen balance precisión/velocidad
- `medium` o `large`: Mejor precisión, más lento y requiere más RAM

### Ajustar detección de silencio

En `src/server.py`, líneas 20-23:

```python
SILENCE_THRESHOLD = 0.01  # Umbral de detección (aumentar si hay mucho ruido)
SILENCE_DURATION = 2.0    # Segundos de silencio para detener (ajustar según necesidad)
MAX_RECORDING_TIME = 60.0 # Tiempo máximo de grabación en segundos
```

### Cambiar idioma de transcripción

Por defecto está configurado en español. Para cambiar el idioma, edita `src/server.py`, línea 152:

```python
result = whisper_model.transcribe(
    audio_data,
    language="es",  # Cambia a "en" para inglés, "fr" para francés, etc.
    fp16=False,
)
```

## 🐛 Solución de Problemas

### El servidor no arranca

1. Verifica que Python 3.10+ esté instalado:
   ```bash
   python --version
   ```

2. Asegúrate de tener todas las dependencias instaladas:
   ```bash
   pip install -r requirements.txt
   ```

### Error de micrófono / No se detecta audio

1. **Windows**: Verifica que el micrófono esté habilitado en Configuración > Privacidad > Micrófono
2. Prueba tu micrófono con otra aplicación
3. Verifica los permisos de la aplicación para acceder al micrófono

### Whisper descarga modelo muy lento

El modelo se descarga la primera vez que ejecutas el servidor. Si la descarga falla:

1. Descarga manualmente el modelo desde: https://github.com/openai/whisper/discussions/63
2. Colócalo en el directorio cache de Whisper:
   - Windows: `%USERPROFILE%\.cache\whisper`
   - Linux/Mac: `~/.cache/whisper`

### Error con PyTorch en Windows

Si tienes problemas con PyTorch, instala la versión CPU específica:

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### El portapapeles no funciona

En algunos sistemas Linux, `pyperclip` requiere herramientas adicionales:

```bash
# Debian/Ubuntu
sudo apt-get install xclip

# Fedora
sudo dnf install xclip
```

## 📝 Notas Técnicas

- **Formato de audio**: 16kHz mono (requerido por Whisper)
- **Detección de silencio**: Basada en RMS (Root Mean Square)
- **Procesamiento**: Todo el procesamiento es local, sin envío de datos externos
- **Marcadores aceptados** para `voice_to_clipboard`:
  - "punto y final"
  - "punto i final" (variación de reconocimiento)
  - "punto final"
  - ". y final"

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el repositorio
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Añadir nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crea un Pull Request

## 📄 Licencia

Este proyecto está bajo la licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 🙏 Reconocimientos

- [OpenAI Whisper](https://github.com/openai/whisper) - Motor de reconocimiento de voz
- [Model Context Protocol](https://modelcontextprotocol.io/) - Protocolo de comunicación con modelos IA
- [sounddevice](https://python-sounddevice.readthedocs.io/) - Captura de audio

## 📧 Soporte

Si encuentras problemas o tienes preguntas:

1. Revisa la sección de [Solución de Problemas](#-solución-de-problemas)
2. Busca en [Issues](https://github.com/yeagob/mcp-voice-to-text-server/issues) existentes
3. Crea un nuevo Issue con detalles del problema

---

**Nota**: Este servidor está diseñado para uso local. Asegúrate de tener un micrófono configurado y funcionando antes de usar las herramientas de voz.

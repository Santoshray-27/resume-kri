# ResumeForge Pro Backend

AI-powered resume optimization and document generation service.

## WeasyPrint / PDF Generation Setup

ResumeForge Pro uses **WeasyPrint** for PDF generation. WeasyPrint requires **GTK3 runtime** to be installed on your system to function correctly, especially on Windows.

### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install -y libpango-1.0-0 libpangoft2-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info
```

### macOS
GTK3 is usually handled by Homebrew dependencies of WeasyPrint.
```bash
# Usually works out of the box if installed via pip in a standard env
# If issues occur:
brew install pango gdk-pixbuf libffi
```

### Windows

**Option 1: Using GTK3 Installer (Recommended)**
1. Download the GTK3 runtime from: [GTK-for-Windows-Runtime-Environment-Installer](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer)
2. Run the installer (selecting all components is recommended).
3. Ensure the GTK `bin` directory is in your system PATH (e.g., `C:\Program Files\GTK3-Runtime Win64\bin`).
4. Restart your terminal or IDE to pick up the PATH changes.

**Option 2: Using MSYS2**
```bash
# Install MSYS2 from https://www.msys2.org/
# Then run in MSYS2 terminal:
pacman -S mingw-w64-x86_64-gtk3
```

**Option 3: Docker (Easiest for Development)**
The provided `Dockerfile` in the backend directory already includes all necessary GTK3 dependencies.

### Verifying Installation

You can test if WeasyPrint is working correctly by running this simple snippet:
```python
from weasyprint import HTML
HTML(string="<h1>Test</h1>").write_pdf("test.pdf")
```

### Fallback: DOCX-Only Mode

If you cannot or do not want to install GTK3, the application will detect this on startup and gracefully disable PDF generation. 
- The server will still start successfully.
- `/api/health` will report `pdf_engine: unavailable`.
- DOCX generation via `/api/generate-docx` will still work perfectly as it doesn't require GTK3.

## Audio Processing / Speech-to-Text Setup

ResumeForge Pro uses **pydub** for audio processing. For full functionality, 
**ffmpeg** must be installed on your system.

### What works without ffmpeg:
- Basic audio validation (file size, format check)
- WAV file transcription (WAV doesn't need conversion)
- MP3 transcription on most systems

### What requires ffmpeg:
- Audio duration validation
- Format conversion (M4A, WebM, OGG, FLAC → WAV)
- Audio normalization (sample rate, channels)

### Installing ffmpeg

#### Windows
**Option 1: Winget (Recommended)**
```bash
winget install ffmpeg
```

**Option 2: Manual**
1. Download from https://ffmpeg.org/download.html
2. Extract to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to PATH environment variable
4. Restart terminal

**Option 3: Chocolatey**
```bash
choco install ffmpeg
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install ffmpeg
```

#### macOS
```bash
brew install ffmpeg
```

### Verifying Installation
```bash
ffmpeg -version
# Should show ffmpeg version info
```

### Fallback Behavior
If ffmpeg is NOT installed:
- Server starts normally (no crash)
- Basic audio validation works
- Duration check skipped (logged as warning)
- Format conversion unavailable (provider receives original format)
- WAV and MP3 files work directly with providers
- A warning appears in startup logs

This is the same graceful degradation pattern used for WeasyPrint/GTK3.

# ResumeForge Pro: Windows Setup & Troubleshooting Guide

If you are running ResumeForge Pro on Windows (PowerShell or Command Prompt), follow this guide to avoid encoding and environment issues.

## 1. Quick One-Click Fix
We have provided a specialized Windows runner that handles character encoding automatically.
1. Open a Command Prompt or PowerShell in the `backend/` directory.
2. Run:
   ```cmd
   .\run_fixes.bat
   ```

## 2. Resolving Encoding Errors (Unicode/Emoji)
Windows PowerShell often uses a default encoding that cannot display the "Premium" emojis used in the standard logic.
- **Fix**: Run `chcp 65001` before executing any python scripts.
- **Alternative**: Use the provided `windows_fix_everything.py` which has all emojis removed for stability.

## 3. PowerShell Execution Policy
If `Fix-ResumeForge.ps1` fails to run, you may need to set your execution policy:
1. Open PowerShell **as Administrator**.
2. Run:
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

## 4. Environment Variables on Windows
To set environment variables permanently on Windows:
1. Search for "Edit the system environment variables" in the Start menu.
2. Click **Environment Variables**.
3. Add `GEMINI_API_KEY` and other credentials here.
4. **Restart your terminal** for changes to take effect.

## 5. Troubleshooting Common Errors

### `UnicodeEncodeError: 'charmap' codec...`
This happens when Python tries to print an emoji to a Windows console that doesn't support it.
- **Solution**: Use `run_fixes.bat` or use the `windows_` prefixed scripts.

### `Command not found: python`
- **Solution**: Ensure Python is added to your Windows PATH. You can also try using `py` or `python3` depending on your installation.

### `npm install` errors
- Ensure **Node.js** is installed.
- Run `npm install --global windows-build-tools` from an Administrator terminal if you encounter native node-gyp compilation issues.

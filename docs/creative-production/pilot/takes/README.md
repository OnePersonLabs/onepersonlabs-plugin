# Folio take notebook

Run from the repository root in Windows PowerShell with the .NET 11 SDK.

```powershell
dotnet run --project docs/creative-production/pilot/takes --artifacts-path "$env:LOCALAPPDATA/FolioBuild"
```

Press **R** to record up to five seconds of simulated wind noise. Press **R** again to stop early. Select a take and press **Space** to play. Set two different takes as **A** and **B**, then press either letter to switch playback. **Esc** stops playback. Use **Tab** to move between controls.

Save listening notes with **Ctrl+S**. Switching takes or closing also saves notes. After an interruption, Folio restores the last saved quarter-second of recording progress. Unsaved note edits can be lost. Export WAV creates a new 16-bit mono file at 16 kHz. Folio uses generated audio only.

One window owns the notebook in `%LOCALAPPDATA%\FolioTakes`. Set `$env:FOLIO_TAKES_HOME` to a separate folder for an isolated session.

The self-test opens and closes a window with disposable data.

```powershell
dotnet run --project docs/creative-production/pilot/takes --artifacts-path "$env:LOCALAPPDATA/FolioBuild" -- --self-test
```

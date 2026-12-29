# Folio take notebook

Run from the repository root in Windows PowerShell with the .NET 11 SDK.

```powershell
dotnet run --project docs/creative-production/pilot/takes --artifacts-path "$env:LOCALAPPDATA/FolioBuild"
```

Press **R** to record up to five seconds of simulated wind noise. Press **R** again to stop early. Select a take and press **Space** to play. Set two different takes as **A** and **B**, then press either letter to switch playback. **Esc** stops playback. Use **Tab** to move between controls.

Select a take and use **Set A** or **Set B** beside the corresponding playback button. Switching sides opens that take’s waveform and notes and plays from the current position. Shorter takes start at their last available quarter-second if the position exceeds their length. Moving the slider stops playback and saves the new position. Playback checkpoints use elapsed time in quarter-second steps. Finishing playback resets the position to zero.

Folio saves notes as you type. **Ctrl+S** retries a failed save. Reopening restores both assignments, the selected take, its notes and the last saved position. Press **Space** to resume outside the editor and buttons. Interrupted recordings retain the last saved quarter-second. Export WAV creates a new 16-bit mono file at 16 kHz. Folio uses generated audio only.

One window owns the notebook in `%LOCALAPPDATA%\FolioTakes`. Set `$env:FOLIO_TAKES_HOME` to a separate folder for an isolated session.

The self-test opens and closes a window with disposable data.

```powershell
dotnet run --project docs/creative-production/pilot/takes --artifacts-path "$env:LOCALAPPDATA/FolioBuild" -- --self-test
```

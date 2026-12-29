# Stormwatch

Open [index.html](index.html) in a browser. The game runs offline without installation. Keep the tab visible during the watch.

Select **Start watch**. After two silent seconds, the Beacon relay starts clicking and flashing irregularly. You have six seconds to reroute the circuit marked **⚠ Fault**. Select Beacon with a mouse or touch, press **2**, or focus the button and press Enter or Space. The other shortcuts are **1** for Radar and **3** for Radio.

The fault marker stays visible between flashes. **Sound on** toggles the clicks. With reduced motion enabled in your system settings, the weather holds still and the faulty lamp stays lit.

## Check a full run

1. Start a watch with sound enabled. Wait through the warning. The countdown reaches zero, the beacon goes dark and the console reports **Lost**.
2. Select **Replay watch**. When the warning appears, press **1**. The console reports a wrong circuit and the beacon goes dark.
3. Replay again. Press **2** during the warning. Look for **Restored**, **On bypass** and a lit beacon.
4. Mute the sound, enable reduced motion and replay. Tap the circuit marked **⚠ Fault**. Check that the beacon stays lit and the console reports **Restored**.

## Timing and limits

The fixed fault and strike schedule make retries comparable. The uneven clicks share a trigger with the lamp. The persistent label identifies the circuit even when a flash is missed.

Run `watchTrace()` in the browser console to inspect the current run. Each strike records its scheduled time and actual trigger time in milliseconds from the start of the warning. `audioStarted` means the browser started a sound source. It cannot confirm audible playback.

The game uses a single scenario. The clock continues in a background tab. A slow frame can delay a strike or combine several overdue strikes into one. The noise waveform varies between clicks. The sky, rain and sea use seeded positions and elapsed time.

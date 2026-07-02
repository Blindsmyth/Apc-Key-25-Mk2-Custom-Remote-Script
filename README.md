# APC Key 25 mk2 Custom Remote Script

Custom Ableton Live control surface for the Akai APC Key 25 mk2, based on the official `APC_Key_25_mk2` script with modified lower-row and shift-encoder behavior.

## Install

**Important:** The script folder name must be exactly `APC_Key_25_mk2_Custom` — no spaces, no `copy` suffix. If Finder duplicates the folder as `APC_Key_25_mk2_Custom copy`, Live cannot load it (`SyntaxError: invalid syntax`).

Install in your **User Library** under a `Remote Scripts` folder. The path depends on where Live’s User Library lives:

**Default Mac location:**
```
~/Music/Ableton/User Library/Remote Scripts/APC_Key_25_mk2_Custom/
```

**If your User Library is elsewhere** (check Live → Settings → Library), use:
```
<Your User Library folder>/Remote Scripts/APC_Key_25_mk2_Custom/
```

Example when User Library is `/Users/simon/Dropbox/Last Projectss`:
```
/Users/simon/Dropbox/Last Projectss/User Library/Remote Scripts/APC_Key_25_mk2_Custom/
```

**Not** directly under the User Library parent (e.g. `Last Projectss/Remote Scripts/` — Live does not scan that).

Do not copy into the Live app bundle — duplicate copies cause unstable loading.

Redeploy after edits:

```bash
rsync -a --delete APC_Key_25_mk2_Custom/ \
  "$HOME/Music/Ableton/User Library/Remote Scripts/APC_Key_25_mk2_Custom/"
```

2. Restart Ableton Live.

3. Open **Preferences → Link/Tempo/MIDI → Control Surface** and select **APC Key 25 mk2 Custom**.

4. Enable the APC Key 25 mk2 **Input** and **Output** MIDI ports.

The built-in **APC Key 25 mk2** surface remains available if you want to switch back.

## Custom behavior

Compared to the stock script, the lower row and K4 encoder behave as follows:

| Control | Default (no Shift) | Shift held |
|---------|-------------------|------------|
| Track buttons 0–3 (notes 64–67) | Session grid ↑ ↓ ← → | Track mixer (clip stop / solo / mute / arm / select) |
| Track buttons 4–7 (notes 68–71) | Encoder mode V / P / S / D | Track mixer |
| K4 encoder (CC 51) | Send (track 4, default mode) | Tempo ±1 BPM |
| Other encoders | Send A by default (press send mode button to cycle A/B/C…) | Same, finer resolution |
| Shift + Sustain | — | Reset send A and send B to minimum on all tracks (hold Shift, then Sustain) |

Sustain is MIDI **CC 64** on the **Keys** port (not the Control port). The script listens on both APC MIDI ports automatically; hold **Shift first**, then press **Sustain**.

Unchanged from stock:

- Clip launch grid
- Scene launch buttons (notes 82–86)
- Shift + pad → clip slot select
- Shift + scene buttons → select track-button mode (clip stop / solo / mute / arm / select)

## Test checklist

- [ ] Without Shift: lower row 0–3 moves the 8×5 session ring
- [ ] Without Shift: lower row 4–7 switch encoder modes (volume / pan / send / device)
- [ ] With Shift: lower row controls track functions for the active track-button mode
- [ ] With Shift: K4 adjusts project tempo ±1 BPM
- [ ] With Shift: other encoders still control mixer/device as before
- [ ] Scene buttons, clip grid, and Shift+pad clip select work as expected

If the script fails to load, check **Log.txt** in the same Ableton preferences folder as User Remote Scripts. A common symptom is the clip grid doing nothing — look for `RemoteScriptError` / `Script could not be loaded`.

**Recommended install location** (survives Live updates):

```
~/Music/Ableton/User Library/Remote Scripts/APC_Key_25_mk2_Custom/
```

## Future shift-encoder mods

Add entries to `SHIFT_ENCODER_LAYERS` in `mappings.py`. Each dict becomes a high-priority layer active while Shift is held.

## Development

Source lives in `APC_Key_25_mk2_Custom/` in this repo. Reconstructed from the official Live 12 `APC_Key_25_mk2` script (v3 control surface framework).

To redeploy after edits:

Restart Live after redeploying.

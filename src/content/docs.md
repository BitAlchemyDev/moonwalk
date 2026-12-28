## Library search

Open the **Search** tile on the main page. It is in first place, and you can move or hide it like the other tiles.

Choose Artist, Album or Song (Artist is the default) and type. Matches open in Sony's own screens, best match first, and **Back** returns to the search. Case, accents, spaces and punctuation don't matter, and close misspellings are found too.

## Bluetooth AAC

AAC is off until you turn it on.

1. Open **Audio Device Connection Settings** and turn AAC on.
2. Under **AAC Replaces**, choose the codec that makes way for it: LDAC (the default), aptX HD or aptX.
3. Turn Bluetooth off and on again.

SBC is always offered. A headphone's **Device Information** page shows the codec in use.

## Sound Signatures

Signatures are text files in the `SOUND` folder, next to `MUSIC` on the player's internal storage. The SD card is not read. The player creates the folder with `Warm.txt`, `Bright.txt` and a `README.txt`.

Pick one under **Settings › Sound › Sound Signature**. It applies at once. **Neutral** is Sony's own sound.

A signature looks like this:

    name Warm
    preamp    -1.0
    lowshelf  200   3.0
    highshelf 5000 -2.5

| Line | Meaning |
|---|---|
| `name TEXT` | The name shown in the menu |
| `preamp GAIN` | Overall level |
| `lowshelf FREQ GAIN` | Raise or lower everything below a frequency |
| `highshelf FREQ GAIN` | Raise or lower everything above a frequency |
| `peak FREQ GAIN [Q]` | Raise or lower around a frequency |

A file can have up to four filters. Signatures apply to the headphone jack.

## Library updates

Under **Settings › Library Settings**, turn off **Automatic Library Update** to skip the scan at startup and after USB transfers. Use **Update Library Now** when you want one.

## Bluetooth audio codec fixes

MoonWalk corrects a timing fault in the stock SBC audio stream that left some headphones, AirPods among them, silent. There is nothing to turn on.

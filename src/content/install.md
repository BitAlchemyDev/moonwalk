> **Downloads aren't available yet.** This is how installing will work, so you can check your player now.

## Compatibility

| | |
|---|---|
| Player | Sony NW-A55 |
| Stock firmware | 1.02. On any other version the installer changes nothing. |

> **Install at your own risk.** Writing firmware can leave a player unable to start, and may affect your warranty.

## Steps

1. Check that your player is an NW-A55 on firmware 1.02, under **Device information** in Settings.
2. Back up your music.
3. Connect the player to your computer and turn on USB mass storage.
4. Check the install package with the MoonWalk Firmware Tool. This writes nothing to the player.

        walkman flash moonwalk-<version>-install.UPG

5. Write it to the player. On Windows, leave out `sudo` and use an Administrator terminal.

        sudo walkman flash moonwalk-<version>-install.UPG --yes

Flashing with the tool has only been tried on macOS. The package and the tool will be published with the downloads.

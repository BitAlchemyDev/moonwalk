## How do I go back to stock?

Choose **Settings › Device settings › Reset/Format › Remove MoonWalk**. The player restarts into Sony's software and keeps your music and sound signatures. No computer needed.

If the player's interface can't be used, a restore package puts Sony's software back.

## Can I use the stock interface without removing MoonWalk?

Yes. With the player connected by USB, create an empty file named `moonwalk_off` at the top level of its storage, then restart it. Delete the file to get MoonWalk back.

## Why isn't MoonWalk there after the player restarted?

The installer changes nothing on any firmware other than 1.02. The reason is in `LOGS/moonwalk_install.log` on the player's storage.

## Why did the player go back to the stock interface by itself?

MoonWalk does this after four unsuccessful starts. To try again, create an empty file named `moonwalk_clear` at the top level of the player's storage, then restart it.

## Why isn't AAC being used?

AAC is off until you turn it on under **Audio Device Connection Settings**. Turn Bluetooth off and on again to apply it.

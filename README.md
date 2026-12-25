# slotPlus art

Cart labels and logos for [Cart Studio+](https://nelynes.github.io/slotPlus-studio/) and
[EverFront](https://github.com/nelynes/everfront)'s Label Maker, hosted at
[nelynes.github.io/slotPlus-art](https://nelynes.github.io/slotPlus-art/). Cart Studio+ looks here
first, before slot's art set and libretro, so anything in this set is what a cart wears by default.

The set is laid out the way slot's own art set is:

- `<platform>/support-texture/<CRC32>.png`: a whole label, shown as the cart's **Real Label**.
- `<platform>/wheel/<CRC32>.png`: a logo with a transparent background, shown as **Logo Only**, on a
  colour taken from the game's box art.
- `index.json`: each rom checksum, upper case hex, with the files the set has for it.

`<platform>` is the card folder slotPlus files the game under: `GBA`, `GB`, `GBC`, `WS`, `Lynx`,
`PokeMini`, `GG`, `NGP`, `TG16` or `NDS`, plus `NES`, `SNES`, `N64`, `SMS` (Master System), `Genesis` and `32X` (harvested, not published) for the GKD build and EverFront. An NES game is
filed under the checksum of its dump with the 16-byte iNES header, as roms are kept on a card. `NES` also holds the
Famicom's cartridges and (from 2026-12-12) the Famicom Disk System's disks; a disk is filed under the checksum of its
`.fds` *without* the 16-byte fwNES header some copies carry. A
file is named by checksum rather than by game, so it reaches every
copy of the game, whatever the rom is called on someone's card. An N64 cart is filed under the
checksum of its dump in the console's own byte order (`.z64`), as No-Intro lists it; slotPlus
hashes a byte-swapped `.v64` or `.n64` dump in that order too.

## Adding art

Name the image after the game, as slotPlus names a label on the card, and run:

    tools/add.py GBA "Oriental Blue - Ao no Tengai (Japan).png"

It finds the game in libretro's No-Intro database, files the image under the checksum of every
dump of it, and updates `index.json`. `--game` gives the database name when the file's own is not
it, and `--crc` files it under a checksum directly. An image with transparency is taken as a
logo, an opaque one as a whole label; `--logo` or `--label` overrides that. It needs Python 3 with
Pillow.

## From slot

The mirror workflow runs `tools/mirror_slot.py`, which copies [slot](https://slot-cfw.fyi)'s own art
set from art.slot-cfw.fyi: its Game Boy, Game Boy Color and Game Boy Advance labels and logos, the
colours it read for them, and its named entries for hacks and GBA Video paks, which list the
checksum of every dump they cover. slot's host doesn't let a page on another site read it, so Cart
Studio+ reads this copy instead. It is copied with slot's author's blessing. Art already in this
set is never replaced, box art is left out, and the workflow runs again each week for slot's new
art.

## From ScreenScraper

Once a day the harvest workflow runs `tools/harvest.py`, which asks
[ScreenScraper](https://www.screenscraper.fr/) for the label and logo of every dump libretro's
No-Intro databases list for the WonderSwan, Lynx, Pokémon mini, Game Gear, NeoGeo Pocket, TurboGrafx-16, NES,
SNES, Nintendo 64, Master System, Genesis, 32X and Nintendo DS. It spends a share of the day's quota, commits what it found and publishes the set; the
next day's run carries on. Art already in the set is never replaced, and a dump ScreenScraper has nothing for is
asked about again a month later. Scans are shrunk to 600 pixels on their longest side.

It needs these repository secrets: `SS_DEVID` and `SS_DEVPASSWORD` (the developer account), and
`SS_SSID` and `SS_SSPASSWORD` (a ScreenScraper user account, which carries the quota). The workflow
can also be run by hand from the Actions tab, for chosen systems or a set number of calls.

## License

The tools in this repository are GPL-3.0-or-later, as slotPlus is. See [LICENSE](LICENSE). The
licence covers the code, not the label art, which belongs to each game's publisher.

## Credits

Labels and logos here were made or scanned by slotPlus's contributors, except the files listed in
`screenscraper.json`, which come from [ScreenScraper](https://www.screenscraper.fr/) under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) and are shared under the same
licence. Game names and checksums
come from [libretro-database](https://github.com/libretro/libretro-database) (CC BY-SA 4.0).
Game names, logos and label art belong to their publishers; they are here so players can label
the carts of games they own. slotPlus is not affiliated with any of them.

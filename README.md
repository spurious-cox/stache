# Stache

Clipboard history for macOS.

### [⬇︎ Download the latest release](https://github.com/spurious-cox/stache/releases/latest)

Notarized and stapled by Apple — open the DMG and drag Stache to
Applications. No Gatekeeper warning, no permissions to grant.

**Updating: quit Stache first** (menu bar S → Quit). Force-quitting counts as
a crash, and the LaunchAgent will bring the old copy straight back.

A background agent records everything you copy, text and images alike, with
the time and the app it came from. A global hotkey raises a grid of what it
has kept; picking one puts it back on the clipboard.

A `stache` command-line tool comes with it, for reading and recalling your
history from Terminal (see **The stache command** below).

Stache is short for mustache and rhymes with stash, so we went with it: a *stache* is where you *stash* things.

![the picker, open as a strip above the Dock](docs/screenshot.png)

    ⌃⌥⌘Space        open the picker

## New in 2

* **Drag a clipping to a new place** (2.27). Press on a card and move: it lifts and follows the pointer, and a blue bar shows where it will land. Pause and the other cards slide apart to leave a space, as the Dock does (2.28). Hold it at the end of the strip, column or grid and the list keeps scrolling under it until you let go. The new place is kept; copying something new still goes to the front, and recalling, pinning, hiding or editing a clipping brings it forward again. A click now picks on release, so a press that becomes a drag moves the card instead.
* **A background colour of your choice** (2.24–2.28). Preferences has a 3 × 3 block of colours (black, white, grey, red, orange, yellow, green, blue), a red ✕ in the middle for a fully transparent picker, a System color button, and a *Shade* slider from darker to lighter. The slider starts at zero each time Preferences opens and the shade you chose is kept as the colour itself.
* **Preferences shows its changes as you make them** (2.25–2.26). Layout, card size, strip width, background and shade apply immediately to the picker behind the panel, which Preferences now brings up if it is closed; Cancel puts everything back. To open Preferences, click the **S** in the menu bar or the **name and icon in the picker's title bar**: both open the same menu, which has Preferences….
* **Each layout starts from a default and then remembers you** (2.27). The first time a layout opens it takes its default place and size: the strip above the Dock, the column down the left edge, the grid centred on the screen you are working on. Size, colours and every other preference start at their defaults too. After that, whatever you drag, resize or change in Preferences is kept for next time, per layout. ⌘0 puts the current layout back at its default place.
* **Drag the strip taller or the column wider** (2.23). The strip's height and the column's width follow the mouse, up to the screen's edges, and the cards grow or shrink with them. The size is kept per Mac; ⌘0 or choosing a card size in Preferences goes back to the preset.
* **Open With and Save Finder location** (2.22). Stache now appears in
  Finder's Open With list for images and text, and a second hotkey (⌃⌥⌘L)
  saves the front Finder window's folder into `~/.go_locations` for `go`.
* **Reading order** (2.13). Tick Show oldest first and the latest clipping is
  on the right instead of the left, and recalled clippings stop jumping to
  the front.
* **Share a clipping to anywhere macOS can send it** (2.11.2). A Share
  submenu on the clipping's menu, carrying whatever the system offers for
  that content — AirDrop, Mail, Messages, Notes, Freeform, Journal,
  Reminders, and Add to Reading List when the clipping is a link. AirDrop
  gets a named file rather than raw text, so it arrives with its name
  intact. A hidden clipping asks for Touch ID first: sealing one out of
  every list would mean little if sending it off the Mac did not ask.
* **The Help button says "Help"** instead of "?", and the help text has a
  section on sending a clipping somewhere.

* **⌘V, ⌘C, ⌘X and ⌘A now work in every text field** (2.5.1). A background app
  owns no menu bar, and without a main menu there was nothing for macOS to
  match those keystrokes against — so a note could be typed into but not
  pasted into.
* **⌘Z undoes an edit in a note or clipping** (2.5.2), and ⌘⇧Z redoes it.
  The single-line fields — the search box, the Preferences fields — have no
  undo: they are edited by a text view the window lends them, and switching
  undo on for that view is not enough to make it register anything.

* **Notes** — reference text you type, kept as a clipping (⌘N).
* **Filters made on the fly** — a search you like becomes a filter of its
  own, appended after the built-in ones (⌘⇧F).
* **Hidden clippings** — sealed out of every list, behind Touch ID (⌘H).
* **Newest first, everywhere.** Pinned clippings no longer jump the queue, so
  the picker opens on what you just copied. Pinning or hiding one counts as
  activity, so it goes to the front of its own list.
* **The menu bar menu no longer lists clippings.** It opens with one click and
  no authentication, which is the wrong place for the history now that
  clippings can be hidden.
* **The pointer crossing another window no longer closes the picker** — only a
  real click does.
* The **column** layout hangs from the top of the screen instead of standing
  on the Dock.
* Preferences, Help and the editor no longer vanish when Stache stops being
  the active application.

## Using it

No Dock icon and no window of its own — Stache lives in the menu bar. That
menu holds **no clippings**: it opens with one click and no authentication,
which is the wrong place for the history when hidden clippings exist. It is
About, Preferences, Help, Check for Updates, Open, Pause Capturing and Quit,
with an "Update available" line on top when there is a newer release.

Three layouts, set in Preferences, each remembering its own size and place:

* **Strip** — one row above the Dock, scrolling sideways. The default.
* **Column** — one column up the left edge, scrolling vertically.
* **Grid** — a centred window, for looking through the whole history.

| | |
|---|---|
| click a card | copy it — the picker stays up and says so |
| ⌥-click | select without copying |
| ⇧-click | extend the selection |
| ⌘-click | add or remove one card |
| right-click | Quick Look · Copy · Open · Open With ▸ · Reveal in Finder · Pin · Label… · Delete |
| arrows | move the selection |
| Return | copy the selected card |
| Space | Quick Look — text or image, follows the arrow keys |
| ⌫ | delete for good — refused while pinned; asks once for more than one |
| type anything | jumps into the search field |
| ⌘0 | put the panel back where it belongs |
| ⌘N | write a note |
| ⌘H | hide the selection — or reveal it, under the Hidden filter |
| ⌘⇧F | keep the current search as a filter, or remove the filter you are on |
| ⌘/ | the full help |
| Esc | close, clipboard untouched |
| [ ALL ] / Pinned / Notes / Images / Text / URL / Hidden | the seven built-in filters; each count is exact, and [ ALL ] shows none |

Picking does not close the picker and does not hand back the keyboard, so the
sequence is **pick, Esc, ⌘V**.

Clicking away closes it; the pointer merely crossing another window does not.
That distinction matters if you use Terminal's *FocusFollowsMouse*, which
makes a window key on hover — the picker stays put until you actually click.

Closing the picker leaves you on the Space you are on. The keyboard goes back
to the app that had it if that app has a window here, otherwise to the
frontmost app on this Space.

Drag the panel anywhere and resize it; the frame is saved per layout. One
dimension is fixed by the card — a strip's height, a column's width. ⌘0
forgets a dragged position, which matters if it was dragged to a display you
no longer have.

Search covers the text, the source app and the capture date. Dates can be
typed the way you say them: `today`, `last week`, `august`, `thursday`,
`8/28`, `2026`, `12:55 pm`. A **URL** is a text clipping whose whole body is
one link, and is not also counted as text.

## Opening and changing a clipping

A link opens in your browser; anything else is written to a real file and
opened by whatever handles it.

**Edit…** rewrites a pinned text clipping in place, and **Update From
Clipboard** replaces a pinned image. Both are pinned-only: an unpinned
clipping is subject to the retention limits, so the edit would not last.
A changed card shows **edited** beside its date.

## Pinning

**Pin and Unpin work on the whole selection.** Select several cards (⇧click,
⌘click), right-click one of them and choose **Pin 23 Clippings**; the card you
click decides the direction, so on a pinned card the same menu unpins all of
them.

A pinned clipping is exempt from the item limit, the age
limit. **It cannot be deleted while pinned** — unpin it
first. Deleting a mixed selection deletes the unpinned ones and says how many
it kept.

## Labels

Right-click a clipping and choose **Label…** to put a few words under its
date — "tax portal", "Hannah's address", anything. The label is searched
with the clipping, shows in `stache list`, and is never copied: Copy, Edit and
`stache get` give the clipping alone. Labelling pins the clipping, and a
labelled clipping stays exempt from the item and age limits even if you unpin
it. **Edit Label…** with an empty field removes the label.

## The stache command

Stache's history is reachable from Terminal. Choose **Install Command-Line
Tool…** from the menu bar menu; it links `stache` into `/usr/local/bin` (one
administrator prompt if that folder needs it), and it updates with the app.
Then `stache` lists the newest clippings, `stache 3` prints clipping 3,
`stache copy 3` puts it on the clipboard, `stache list safari` searches,
`stache list 30` shows the 30 newest and `stache list 30-40` a range, and
`stache cat url` lists only URLs (also `image`, `text`, `note`, `pinned`, with
the same count or range; add `-c url` to `get`, `copy`, `path` or `rm` to
number within a category). `stache -h` shows the rest. It needs `python3` (the Command Line Tools provide
it).

## Notes

⌘N writes one. A note is an ordinary clipping you typed rather than copied, so
it searches, pins, filters and previews like any other — and it is editable
without pinning first.

Notes are exempt from the item limit and the age limit, and never show an
expiry countdown.

## Filters made on the fly

Seven filters are built in and always present, in this order:

    [ ALL ] · Pinned · Notes · Images · Text · URL · Hidden

⌘⇧F keeps whatever is in the search field as a filter of its own, under a name
you choose. **It is appended after those seven**, and so is every filter you
add after it, in the order you made them — the built-in filters never move.
Selecting your filter and typing searches **within** it. To remove one: empty
the field, select the filter, ⌘⇧F again — the clippings stay.

Every filter but **[ ALL ]** carries a count of what it holds, exact and
unaffected by what you type — how many the search left is in the status line
instead. **[ ALL ] shows no number**: counting the hidden clippings would
contradict the list under it, and leaving them out would not be all.

Saved filters live in preferences, not the database. When the filters no longer
fit the width of the panel, the whole row becomes a popup menu carrying the
same choices and counts — the room decides, not the number, so a wide strip
holds far more of them than a column.

## Hidden clippings

⌘H seals the selection. Hidden clippings leave every list, every count and
every search — absent, not greyed out. The **Hidden** filter shows them after
Touch ID, and locks again when the picker closes. ⌘H there puts them back.

Sealed means the body, the preview and any image are encrypted (AES-256-CBC
with an HMAC over the ciphertext), the thumbnail is deleted, the source app is
cleared and the digest randomised. Copying the database gets an attacker
nothing.

**What it does not do:** the key is a 0600 file in Application Support, so
Touch ID guards the window and not the key — anything already running as you
could read it. The keychain that can hold a key behind biometry needs an
entitlement this app cannot have.

Unlock falls back to your login password, so a Mac without Touch ID works too.

## Preferences

From the menu bar S or the picker's title bar. Layout, card size,
strip size and the background apply as you choose them; Save keeps them and
Cancel puts them back.

![the Preferences panel](docs/preferences.png)

* **Card size** — Large (272 × 220), Medium (230 × 188), Small (190 × 158) or
  Custom: type your own width (120–400) and height (80–400) in points. Each
  entry in the menu shows its dimensions, and Custom starts at 160 × 100.
  Custom leaves out the source application's icon, since the line under each
  card already names the app. Thumbnails are rebuilt as needed.
* **Layout** — Strip, Column or Grid.
* **Strip size** — a percentage of the screen: a strip's width, a column's
  height.
* **Hotkey** — click the button and press the chord. At least one modifier.
* **Save location** — the chord for saving a Finder location (below); same rules, and it must differ from the Hotkey.
* **Background** — a 3 × 3 block of colours; the red ✕ in the middle makes the
  picker transparent, and **System color** goes back to the default. **Shade**
  lightens or darkens the chosen colour, from zero each time you open
  Preferences.
* **Keep at most** *n* items (0 = no limit).
* **Delete after** *n* days (0 = never), counted from the last time you used
  a clipping. A card in the last tenth of its life says so in red.
* **Capture images as well as text.**
* **Show oldest first (reading order)** — which end the newest clipping is on.
  **Unchecked** (the default): the latest is on the **left**, and older
  clippings follow to the right. **Checked**: the latest is on the **right**,
  with the oldest on the left, and in a grid the rows fill left to right and
  then downwards, so the newest is at the bottom right. Checked, the order is
  the capture time alone, so a clipping you recall, edit, pin or hide stays
  where it was collected; the picker opens on the newest one, scrolled into
  view. `stache` in the shell follows it.
* **Open Stache at login** — installs a LaunchAgent, which launchd restarts
  if it dies.

There is deliberately no Clear History: one click from deleting everything
that is not pinned was too close. **To delete clippings, select them in the
picker and press ⌫** (⇧click selects a range, ⌘click adds or removes one),
or right-click and choose **Delete**. A pinned clipping must be unpinned
first, and deleting a mixed selection deletes the unpinned ones and says how
many it kept. To trim the history in bulk, lower **Keep at most** or **Delete
after**.

Defaults: large cards, strip at 60%, ⌃⌥⌘Space, 500 items, 30 days, images on,
newest first.

These are the starting values, used until you change them. Once you save a
change in Preferences, or drag or resize the picker, Stache keeps your choice
and uses it from then on; each layout keeps its own place and size.

## Where the data lives

    ~/Library/Application Support/Stache/
        stache.sqlite3     the index and the text of every clipping
        blobs/             one PNG per image clipping
        thumbs/            its thumbnail

    exports/           text written out so other apps can open it

Image clippings are ordinary PNGs, so Open and Reveal in Finder work straight
from the picker. Nothing leaves the Mac, and — apart from hidden clippings —
nothing is encrypted: the database is readable by anything running as you.

**Deleting a clipping deletes what it left on disk**: its PNG, its thumbnail
and any exported copy of its text, and the database is vacuumed so the row's
bytes are not left in a freed page. Hiding one deletes its export too, since
that copy is the plaintext. Exports with no clipping behind them are cleared
at launch.

## What is not recorded

* Anything a password manager copies (the `org.nspasteboard.ConcealedType`
  marker, along with `TransientType` and `AutoGeneratedType`).
* Whatever arrives while **Pause Capturing** is on.
* Stache's own writes when you pick something.

Copying the same thing twice moves the existing entry back to the top rather
than making a second one.

## Open With

Stache is in Finder's **Open With** list for **images and text files only**,
never as anyone's default. Opening a file with it adds the file to the history
and puts it on the clipboard — the image itself for an image, the text for a
text file — ready to paste. Files that are empty, binary or over 5 MB are left
alone.

## Save Finder location (2.22.0)

Press **⌃⌥⌘L** with a Finder window in front (or choose *Save Finder
Location…* from the menu bar item). Stache reads that window's folder, asks for
a short name, and appends a line to `~/.go_locations` in goclaude's format:
`name 'path' yymmdd.hhmmss d`. That is the one file read by both the `go` tool
in Terminal and the gobrowser.app window, so the folder is a `go name` away in
either. A name already in the file (parked `#names` included) is refused; the
other lines are never rewritten, and the file is replaced atomically.

* **Change the chord:** Preferences → *Save location*, click the button and
  press a chord (at least one modifier, and different from the main Hotkey).
* **Needs Automation permission:** the first time, macOS asks whether Stache
  may control Finder. Allow it; it can be changed later in System Settings →
  Privacy & Security → Automation.
* **If denied:** nothing is saved, and Stache says it is not allowed to control
  Finder and where to turn that on. The hotkey and everything else in Stache
  keep working.
* With no Finder window open, nothing is saved and Stache says so.

## Permissions

The hotkeys are Carbon hot keys, and writing to the pasteboard is
unprivileged. The one exception is Save Finder location, which asks Finder for
its front window: macOS asks once whether Stache may control Finder (System
Settings → Privacy & Security → Automation). That is why picking a clipping copies rather than pressing ⌘V
for you — synthesising a keystroke would have required Accessibility.

## Updates

When Stache starts it asks GitHub whether a newer release exists — at most
once a day, giving up after three seconds — and says nothing if you are up to
date or offline. If there is a newer one, the top of the menu bar menu says:

    Update available: X.Y.Z  —  brew upgrade --cask stache

and choosing it opens the release page. **Check for Updates…** asks on demand.
It only ever reports: nothing is downloaded and nothing replaces itself.

## Building

    ./venv/bin/python test_stache.py      headless checks + test_render*.png
    ./build.sh                            build and sign into dist/
    ./build.sh --install                  also install to /Applications
    STACHE2_PUBLISH=yes ./release.sh      notarize + DMG (refuses without it)

The version lives in one place — `APP_VERSION` in `stache.py`.

## Files

    stache.py           the whole app
    test_stache.py      headless checks and the panel render
    make_icon.py        builds icon/Stache.icns from the artwork
    icon/stache.pxd     the icon artwork (Pixelmator Pro master)
    setup.py            py2app bundle
    build.sh            build, sign, install
    release.sh          notarize and staple app + DMG
    stache.entitlements hardened-runtime entitlements

© 2026 Tim McCoy.

## Problems or suggestions

Open an issue: https://github.com/spurious-cox/stache/issues

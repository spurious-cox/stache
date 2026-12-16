#!/usr/bin/env python3
"""
Stache - clipboard history for macOS
Version: 2.30.3

A background (LSUIElement) agent that watches the general pasteboard and
records everything copied to it - plain text and images alike - with the date
and time of the capture and the name of the app it was copied from.  A global
hotkey raises a floating picker: a grid of thumbnails and text cards, newest
first (or, by preference, in the order they were collected), searchable and
filterable.  Choosing a card puts that item back on the
pasteboard, so the next Cmd-V (or `pbpaste`) hands it over.

Behaviour:
  * Capture: an NSTimer polls NSPasteboard.changeCount() several times a
    second.  There is no notification for pasteboard changes on macOS -
    polling the change count is the only route, and it is cheap because the
    count is an integer read, not a data read.
  * Images are stored as PNG files under Application Support with a PNG
    thumbnail beside them; text is stored in the database.  A SQLite index
    holds the metadata for both.
  * Password managers mark their pasteboard writes with the community
    org.nspasteboard.ConcealedType flag; those are never recorded.
  * Recall: the picker copies the chosen item and KEEPS focus, so the next
    pick or search needs no click.  Focus returns to the app that had it
    when the picker closes, so the sequence is pick, Esc, Cmd-V.
  * Retention prunes to a maximum item count and a maximum age.  Pinned
    items are exempt.

Requires no special permissions: the global hotkey is a Carbon hot key, which
the window server delivers without Accessibility, and putting data on the
pasteboard needs no grant at all.  That is why the picker copies rather than
typing Cmd-V for you - synthesising a keystroke is the one thing here that
would have demanded Accessibility.

History:
  2.30.3 The App Store package leaves the bundled OpenSSL out (libssl, libcrypto,
         _ssl, _hashlib).  AES is Apple's CommonCrypto; SHA-256 and HMAC use
         Python's built-in implementations, so the test suite passes without
         the OpenSSL modules.  No change to the normal build.
  2.30.2 A grid picker with no saved frame no longer fails to build: plannedWidth
         asked for the panel before it existed.  It now answers with the width
         a new grid panel is created at (PANEL_W), which first-time use of the
         Grid layout, and every fresh install, would have hit.
  2.30.1 The App Store edition keeps Open Stache at login: the switch registers
         the app with the system's login items (SMAppService) instead of a
         LaunchAgent, which the sandbox does not allow.
  2.30.0 Mac App Store edition: the Info.plist key StacheAppStore (set only by
         the App Store build) hides what the App Sandbox cannot do - Check for
         Updates, Install Command-Line Tool, Save Finder Location (menu, hotkey,
         Preferences row and Help) and the launch-time update check.  Every other build is unchanged.
  2.29.7 README explains the name.
  2.29.6 The hint bar adds: click panel Stache icon or the menu bar "S" for help.
  2.29.5 Started by the login agent, Stache no longer reports "could not use
         Stache": a path inside its own bundle is ignored as an Open With file.
  2.29.4 Open at login writes the launch agent with the bundle's real launcher
         (Contents/MacOS/Stache); it used to name a file under Resources that
         does not exist, so the agent never started Stache.
  2.29.3 The menu bar icon shows the tooltip "Stache".
  2.29.2 The stache command (v1.6.3): `stache -h` and each `stache <command> -h`
         end with usage examples (including -n for more than the default 20);
         the long option names are gone, leaving only -n, -c, -f and -h.
  2.29.1 The stache command (v1.6.0): `stache list 30` shows the 30 newest and
         `stache list 30-40` a range; `stache cat url` (or image, text, note,
         pinned) lists one kind of clipping, with the same count or range; and
         get, copy, path and rm take -c <category> to number within it.
  2.29.0 A clipping can carry a LABEL: right-click, Label..., type a few
         words.  The label shows on its own dim line under the date, is searched
         with the clipping, and is never part of what is copied - Copy, Edit
         and the stache command's get and copy all use the clipping alone.
         Labelling pins the clipping, and a labelled clipping is exempt from the
         item limit and the age limit even after it is unpinned.  An empty
         label removes it.  `stache list` shows labels too.  The stache
         command now travels inside the app: Install Command-Line Tool... in
         the menu bar menu links it into /usr/local/bin (one administrator
         prompt if that folder needs it).
  2.21.0 When both Pixelmator Pro builds are installed (3.x and Creator Studio
         4.x) the image context menu offers an Open in item for each, instead
         of only the one macOS prefers.  Open With listed both already; this
         puts the choice one click away.  Creator Studio comes first in both the
         menu and Open With, and each build's name carries its version.
  2.20.0 Stache checks for a newer release once, quietly, when it starts - at
         most once a day, giving up after three seconds, saying nothing when
         it is current or the network is away.  When there is one, the top of
         the menu bar menu says "Update available: X.Y.Z  -  brew upgrade
         --cask stache" and choosing it opens the release page.  This is the
         same check every PixPro app makes; Check for Updates... stays for
         asking on demand.  The app also carries its Read Me inside the
         bundle as Stache-README.txt, which is what Flache opens as its Help.
  2.19.0 Smallest is replaced by Custom: you choose the card's width and
         height.  Every entry in the Card size menu now shows its dimensions
         ("Large (272 x 220)"), and Custom starts at 160 x 100, which is what
         Smallest was.  Width runs 120-400 and height 80-400.  Like Smallest,
         Custom leaves out the source application's icon, since the line
         under each card names the app.  A saved "smallest" becomes Custom.
  2.18.1 Smallest is 100pt tall, down from 132: about four lines of text or a
         55pt thumbnail between the date and the source line.
  2.18.0 A fourth card size, Smallest, for a narrow strip or column.  It leaves
         out the source application's icon: the line under each card already
         names the app ("Safari · 259 chars"), so the icon only took room from
         the text.  The other three sizes keep their icons.
  2.17.1 In a very narrow strip the filter popup took the whole row and the
         search field was left as a magnifier and one letter underneath it.
         The popup now never overlaps the search field: below the room a
         usable search needs (110pt beside the popup) the search field is
         hidden and the popup takes the width - unless something is typed in
         it, in which case it stays, because a hidden search that is still
         narrowing the list would be a trap.
  2.17.0 The header copes with a narrow strip.  The filter row is a popup
         once it no longer fits - and now changes over WHILE you resize, not
         only when the picker is built, so shrinking a strip no longer leaves
         a row of filters running off the edge.  In a strip the popup sits
         on the same single row as the search field; as the width shrinks,
         the status line goes first, then the Help button, then the search
         field narrows.  (Help is still on ⌘/ and in the menu bar menu.)
         The title bar sheds its copyright, then its version, before they
         can run into the name or the traffic lights.
         Grid layout, which was handed the column's two-row header by
         mistake once its filters stopped fitting, gets the single row too.
  2.16.2 The filter row starts closer to the left edge of the strip: 190pt in,
         where it was 300.  The status line ("70 items · 1.1 MB") needs about
         110pt, so it keeps its place and the filters take the rest.
  2.16.1 Pin and Unpin in the right-click menu act on the whole selection when
         the card clicked is part of one, as Delete already did, and say how
         many ("Pin 23 Clippings").  The card clicked decides which way it
         goes: on a pinned card every selected clipping is unpinned, on an
         unpinned card every one is pinned.
  2.16.0 Clear History is gone - the button in Preferences and the item in the
         menu bar menu.  One click away from deleting everything that is not
         pinned was too close, whatever the confirmation said.  Deleting is
         now always a choice of clippings: select them in the picker and
         press ⌫ (⇧click or ⌘click to select several), or right-click and
         choose Delete.  Retention - Keep at most, Delete after - still
         trims the history by itself.  Preferences and the help say so.
  2.15.1 Clear History says what it will do before it does it: how many
         clippings go (text, images, notes and hidden ones), that pinned
         ones stay, that saved filters stay but lose the deleted clippings,
         and that it cannot be undone.  The button names the count, and
         Cancel is the default, so a stray Return deletes nothing.
  2.15.0 Right-click a clipping: Add to Filter lists the saved filters and
         puts the clipping (or the whole selection) into one, with a tick
         beside any that already hold it - choosing a ticked one takes it
         out again.  Inside a filter made from a search there is also
         Remove from "<name>".  A filter saved by an earlier version, which
         still runs its search, becomes a fixed list the first time a
         clipping is added to it.  Right-click the filter row to delete a
         saved filter; the clippings stay.
  2.14.1 A filter made from a search holds the clippings that search found,
         and no others.  It used to keep the search words and run them again
         on every look, so a filter named for a day or an app swallowed
         everything copied afterwards - a screenshot pasted into this
         conversation turned up in an insurance filter because both matched
         "today".  The search field is cleared when the filter is made, as
         before.  Filters saved by an earlier version still run their search.
  2.14.0 Preferences has Save and Cancel.  Nothing takes effect while you
         adjust the controls: Save applies every change at once (return
         does the same), Cancel or Esc or the close button throws them away.
         A change to layout or card size used to rebuild the picker the
         moment the popup closed, once per control; now it happens once.
  2.13.1 Preferences: the new "Show oldest first" row pushed "Open Stache at
         login" down onto the Clear History button.  The panel is one row
         taller, and the layout test now checks that the last row clears
         the button.
  2.13.0 "Show oldest first" in Preferences lays the picker out in reading
         order: the first clipping collected at the top left, the newest
         last, filling left to right and then downwards.  The order is the
         capture time and nothing else, so recalling, editing, pinning or
         hiding a clipping no longer carries it to the front - it stays
         where it was collected.  The picker opens on the newest clipping,
         scrolled into view at the far end.  Off by default.
  2.12.0 Check for Updates… in the menu bar menu asks GitHub for the newest
         release and offers its download page when it is newer than the
         running copy.
  2.11.4 Closing the picker no longer drags you to another Space.  Focus
         goes back to the app that had it only when that app has a window
         on the Space you are on; otherwise to the frontmost app on this
         Space.  The close button now does everything Esc does: it saves
         the panel's place and relocks hidden clippings.
  2.11.3 The icon is also an Icon Composer icon, so macOS 26 and later draw it
         full size with the system's own shape, not shrunk onto a plate.
  1.17.2 Says to quit before updating. The LaunchAgent already distinguishes
         a clean quit (not relaunched) from a crash (relaunched) — but
         nothing told anyone, and replacing a LIVE bundle is unreliable: on
         Deb's Mac 1.9.0 survived three installs of 1.17.1 and kept running.
         Killing the process instead of quitting counts as a crash, so the
         old copy comes straight back, which is what made it look as though
         the DMG were at fault.
  1.17.1 Documentation caught up with Quick Look: the help still described
         Space as "open an image in Preview", the hint bar still said
         "Space preview", and neither the help nor the README listed Quick
         Look in the context menu.
  1.17.0 Quick Look previews the SELECTED clipping and nothing else.

         Handing it the whole visible list was the mistake behind both of
         the last two versions' problems. The panel asks its data source
         repeatedly, and preparing a text clipping WRITES a file, so every
         query rewrote every text file in the history — and showing the list
         meant it opened on item 0 and jumped. 1.16.2 papered over both with
         a cache and a second index assignment; neither was needed once the
         work was scoped to the one clipping being looked at, which is also
         what the Finder does. 20 queries now cost 0.0004s.

         Arrow keys still work: they go back to the grid and Quick Look
         follows the selection, rather than navigating its own copy of the
         list.
  1.16.2 Quick Look is fast, and opens on the right clipping.

         It was crawling because the data source rebuilt its file list on
         every query, and building that list WRITES a .txt for every text
         clipping — so the panel rewrote every text file on the machine
         continuously while it was open. Measured at 20 clippings: 0.526s
         for twenty rebuilds against 0.0002s cached, about three thousand
         times. The list is now built once when the panel opens and thrown
         away when it closes, and a rebuilt grid invalidates it.

         And it briefly showed the FIRST clipping on the strip before
         landing on the selected one, because the panel was ordered front
         and only then told which item to show. The index is set before as
         well as after.
  1.16.1 Quick Look no longer dismisses the picker, and comes up with the
         keyboard. Two faults with one cause: the picker hides when it loses
         key, which is what makes clicking away close it, and Quick Look
         takes key — so most of the time Stache vanished behind it. It is
         now told to hold its ground, as it already was for Preferences and
         the help, and released when Quick Look gives control back.

         The panel also had to be CLICKED before Space or Esc would close
         it. An accessory app's Quick Look panel comes up without key unless
         the app is activated first, so the activation now happens before
         the panel is ordered front.
  1.16.0 Quick Look, on any clipping, at the top of the context menu and on
         Space. It gets the whole visible list rather than one card, so the
         arrow keys walk the clippings inside it exactly as they do in the
         grid — and it follows the filter, so a Quick Look through Images
         steps only through images. Text and images alike, because
         openable_path already produces a real file for both.

         Quartz is bundled as a PACKAGE, not an include: py2app compiles an
         include into python314.zip where codesign cannot reach it, which is
         how a bundle can ship unsigned dylibs and have the archive
         rejected. Checked after building — nothing unsignable left in the
         zip, ten Quartz extensions extracted, none unsigned.
  1.15.0 Three things a clipping could not do.

         A LINK opens as a link. Every text clipping was written to a .txt
         and that file opened, so a URL reached the browser as a file:// page
         with the address printed on it, and Open With offered Emacs and Word
         for a web page. A clipping whose whole body is one http(s) URL now
         goes to the browser, and Open With asks the system what opens URLs.

         A PINNED TEXT clipping can be edited in place. Pinned only, and the
         restriction is the point: pinning is what exempts a clipping from
         the item cap, the age cap and Clear History, so it is the only kind
         where an edit is not work the retention sweep deletes later.

         A PINNED IMAGE can be replaced from the clipboard. This is the other
         half of "Open in Pixelmator": copying the edit back is an ordinary
         pasteboard write, so it made a SECOND clipping and left the pinned
         original alone — and at card size a crop of a few pixels looks
         identical, so it appeared to have worked when it had not.

         Everything derived from the content moves with it: the preview, the
         byte count, and the DIGEST — without that last one, re-copying the
         original text would have been swallowed as a recall of the row that
         no longer holds it. Editing counts as a use, so the clipping goes to
         the front and its retention clock restarts, and the card shows
         "edited" beside the date rather than claiming to be a verbatim
         capture.
  1.14.1 Documentation made true. The README claimed filter counts follow the
         search and that the hint bar is always present, both false since
         1.13, and the in-app help had never mentioned Cmd-0 or the three
         layouts. The test suite stopped leaving DEF_LAYOUT set, which had
         been silently changing the running app's layout, and the card-size
         test stopped hard-coding "large" — it passed only while that
         happened to be the preference in force.
  1.14.0 The name and copyright are back in column layout, as ordinary text
         above the search field. The title bar could not hold them — at
         230pt the traffic lights, version, centred name and copyright
         overlapped into an unreadable pile, which is why 1.13.1 dropped
         them — but the header has a row to spare.
  1.13.3 The status line stopped being truncated — in the STRIP as well,
         where it had been since 1.10.0 moved the search field right and
         left it 155pt for 247pt of text, unnoticed because the end that
         fell off was the least interesting. The reopen chord is now a
         tooltip rather than something paid for on every view.
  1.13.2 "2 visible" fits in a column. The status field was given whatever
         was left after a fixed 132pt popup, which at the small card size —
         a 230pt column — was 40pt, so the text truncated to "2". The popup
         is now sized to its own title and the status takes the rest, and
         the phrase drops its "of N", since the All filter beside it already
         carries the total.
  1.13.1 Filter counts stop moving when you type. They answered under the
         search in force, so every number changed as the search narrowed —
         which defeats the point of a number on a filter, which is to decide
         where to look before you look. They now count what EXISTS, and how
         many the search left is reported by the status line, which says
         "2 visible of 6" rather than "2 of 6".

         And the title bar drops the version and copyright in column
         layout. At 312pt the traffic lights, version, centred name and
         copyright overlapped into an unreadable pile.
  1.13.0 The column header is two rows, so nothing is truncated. One row of
         status, five filters and a search field needs about 700pt; a column
         is around 270. The search field now spans the full width on top,
         and below it the five kinds become a single popup carrying the same
         counts, with the item count beside it and help on the right. The
         longer status line — size on disk and the reopen chord — becomes a
         tooltip there, since a truncated line says less than a short one.

         An ellipsis opening the help was the other option and would have
         cost the filters entirely in column layout.
  1.12.5 A replaced picker is retired properly rather than merely hidden.
         rebuildPicker ordered the old panel out but left the old controller
         as its delegate and the window alive, so anything still holding
         that controller could put it back on screen — which is how two
         pickers, in two different layouts, can be up at once.
  1.12.4 Opening Preferences or the help no longer dismisses the picker.
         The panel hides when it loses key, which is what makes clicking
         away dismiss it — but losing key to one of Stache's OWN windows is
         not clicking away. The obvious fix, asking NSApp.keyWindow() which
         window took over, does not work: at the moment a resign is
         delivered the replacement may not be key yet, and it reads as
         nothing at all. So the picker is TOLD to hold its ground, the same
         flag an alert already sets, and the hold is released when that
         window closes.
  1.12.3 Changing a preference no longer makes the picker disappear.
         rebuildPicker ordered the old panel out and built a replacement
         that nobody ever showed, so every change in Preferences looked like
         a crash, most convincingly in column layout. It now comes straight
         back, carrying the search text
         and filter that were in force, so the change is visible as it is
         made. It is ordered FRONT rather than made key: the change came
         from the Preferences window and focus belongs there.
  1.12.2 Two faults in the new column layout. Its WIDTH is derived from the
         card size, and apply_card_size did not recompute it — so choosing a
         smaller card left a 190px card sitting in a 312px column, since the
         width kept whatever was in force at import.

         And the hint bar is gone in column layout. It is one line about
         700pt wide and a column is roughly 310, so it could only ever
         appear truncated, which is worse than absent: a legend you cannot
         read is furniture. The keys are all in the help (⌘/), and the space
         goes to the cards.
  1.12.1 The help window answers ⌘+, ⌘− and ⌘0. Its text was a fixed size,
         which is a poor joke in a window that exists to be read. The body
         is rebuilt at the new size rather than scaled as a view, so the
         monospaced key names stay crisp, and the size is remembered.
  1.12.0 A COLUMN arrangement: the strip stood on end. One card wide,
         growing downwards, parked up the left edge clear of the Dock, and
         the exact mirror of the horizontal strip — there the height is
         dictated by the card and the width is yours to drag, here the width
         is dictated and the height is yours. Arrow keys step by one in
         either, as they always did in a single row.

         Each arrangement now remembers its OWN frame. Sharing one key made
         switching a fight: a column's tall narrow frame is nonsense applied
         to a strip.

         And Cmd-0 puts the panel back where it calculated it belonged,
         forgetting where it was dragged. Remembering the position is what
         makes dragging useful and is also what makes it a trap — a strip
         dragged onto a screen that is no longer attached is remembered
         just as faithfully as one dragged somewhere sensible.
  1.11.3 The name in the title bar is not clipped. _bar_label sizes the field
         to its text, but the centre piece then switched to 13pt bold without
         re-measuring, so the frame was still the width 11pt regular needed.
  1.11.2 Delete is the default button on the batch confirmation.  Return now
         deletes; Escape still cancels.
  1.11.1 Unpinning no longer loses the card.  It re-sorts out of the front
         the instant it is unpinned, and under the Pinned filter it left the
         list entirely - at which point the selection fell back to card 0
         without saying so, and the next ⌫ deleted a clipping nobody had
         chosen.  Unpinning under that filter now switches to All, the
         selection is scrolled into view after every rebuild, and a
         selection whose clipping is gone becomes NO selection rather than
         a different one.
  1.11.0 Several cards can be selected at once - Shift-click for a range,
         Cmd-click to add or remove one - and Delete acts on all of them,
         asking once when there is more than one.  Neither modifier copies:
         building a selection is not choosing from it.  A rebuilt list
         collapses the selection back to the cursor, because after a delete
         the indices mean different clippings and carrying them over would
         put the next delete on the wrong cards.

         A pinned clipping can no longer be deleted at all.  It used to be
         deletable behind a confirmation, but a confirmation puts the
         decision in the same keystroke as the mistake; unpinning is now the
         deliberate act that makes a clipping deletable.  Deleting a mixed
         selection deletes the loose ones and says how many pinned ones it
         kept.  The "Confirm before deleting a pinned clipping" preference
         went with it - there is nothing left for it to confirm.
  1.10.0 Picking a clipping no longer hands focus back.  It used to, so that
         Cmd-V worked without a click, but the panel then went quiet under
         the cursor while still on screen and a second pick needed a click
         to wake it.  Focus stays until the picker closes, and closing still
         restores it, so the sequence is pick, Esc, Cmd-V.

         The filter is five filters carrying their own counts - All, Pinned,
         Images, Text, URL - and the search field has moved to the far
         right.  URL is derived in SQL rather than stored (a text clipping
         whose whole body is one link), so there is no schema change and
         nothing to migrate; a URL is NOT also counted as text, so the four
         kinds sum to the total.  The header now lays itself out by
         measurement: the filters are as wide as their labels, which changes
         with the counts, and fixed columns collided in the 820pt grid.

         Title bar carries the version on the left, the name and icon in
         the centre, and the copyright on the right.  The centre is a view
         dropped into the titlebar container rather than an accessory,
         because an accessory can only sit left or right and a represented
         URL would put the icon before the name instead of after it.

         Each card shows the icon of the application it came from, bottom
         right, on the line that already names it.
  1.9.0  Using a clipping keeps it alive.  The age limit now counts from the
         last recall rather than from the capture, so something reached for
         regularly never ages out, and the item-count cap keeps the most
         recently USED rather than the most recently captured.  A clipping
         inside the last tenth of its life says so in red on the card, so
         the limit never takes something away without warning.
  1.8.0  When a clipping was captured and when it was last used are two
         different facts, and recalling one used to overwrite the first with
         the second.  `created` is now written once and never touched again;
         a `used` column records the last recall, and that is what the order
         is built on — so the most recently used clipping still comes to the
         front, but the card goes on saying when it was actually captured,
         with the recall alongside it.
  1.7.2  The cards no longer shuffle under the pointer after a pick.
         Picking bumps a clipping's timestamp so it sorts to the front —
         which was invisible while the picker closed on every pick, but from
         1.7.0 the flash timer rebuilt the list four seconds later and the
         card you had just clicked slid to the front while you were looking
         at it.  Clearing the message now only restores the status line; the
         order settles the next time the picker opens.
  1.7.1  ⌫ could delete a clipping other than the one you were looking at.
         Two causes, both introduced by keeping the picker open:
           * Rebuilding the list reset the selection to the first card, and
             the first card is whatever is pinned.  Four seconds after any
             pick the flash cleared, the list rebuilt, and the selection
             silently jumped to the pinned clipping — so ⌫ asked to delete
             that instead of whatever had been clicked.  The selection now
             follows the clipping it was on, by id, across a rebuild.
           * After handing focus back, the first click on the strip only
             reactivated the app and never reached the card, leaving the
             selection where it was.  The grid accepts that first click now.
  1.7.0  Picking a clipping no longer closes the picker.  It says so instead
         — a line to the right of the search field, in the accent colour,
         naming what went on the clipboard — and hands the keyboard back to
         the app you came from so ⌘V works straight away while the strip
         stays up.  The strip closes on the hotkey, on esc, or by clicking
         away from it.
  1.6.2  Badge every alert with the icon read straight off disk.  Setting
         applicationIconImage at launch (1.6.1) was not enough — the alert
         still wore a mark that is nowhere in this bundle — so the alerts
         now set their own icon and do not depend on the application's at
         all.
  1.6.1  Set the application icon explicitly at launch.  The alert badged
         itself with somebody else's mark: every size inside Stache.icns is
         correct and LaunchServices hands out the right icon, but launchd
         starts the app by running the executable directly rather than
         through LaunchServices, and applicationIconImage does not reliably
         pick the bundle's icon up that way.  Reading the icns and setting
         it does not depend on how the process was started.
  1.6.0  Deleting a PINNED clipping now asks first.  Pinning is the way to
         say "keep this", and ⌫ sat one keystroke away from undoing that
         with no way back.  The alert carries a Don't-ask-again switch, and
         Preferences has the same switch so it can be turned back on.  The
         shell client asks too, and takes --force instead.
  1.5.1  A remembered strip keeps its place and its width, but no longer its
         height.  The strip's height is not the user's to choose — it is
         whatever one card, the header and the hint bar need — so a frame
         saved before the hint bar existed came back 22pt short and clipped
         it.  Restoring now takes the saved origin and width and recomputes
         the height, which also covers changing the card size while a frame
         from the old size is remembered.
  1.5.0  Help, in two sizes.  A hint bar runs along the bottom of the picker
         the whole time it is open, so the keys are readable without
         remembering them, and a ? in the header opens the full usage —
         including where the name comes from.
  1.4.0  Dates are searchable, and any application can open a clipping.
         Every clipping now carries a `stamp` — the same moment written
         several ways ("2026-08-28", "Aug 28", "August", "Thursday",
         "12:55 PM", "2026") — which the search matches whenever the query
         looks like a date, so "aug", "8/28" and "2026" all find things
         without polluting ordinary word searches.  "today", "yesterday",
         "this week" and "last week" are resolved to real time ranges
         instead.  The context menu grew an Open With submenu listing every
         application that can handle the clipping, plus Other… to pick one
         from anywhere, and it now covers text clippings too: they are
         written out to a .txt beside the images first.
  1.3.1  "Open in Preview" was a lie: it called NSWorkspace.openURL_, which
         opens the user's DEFAULT application for the file — Pixelmator Pro
         on Tim's Mac, not Preview.  The item is now named after the
         application that will really open it, and Preview is offered as a
         second item whenever it is not already the default, so a quick look
         does not have to wake an image editor.  The menu bar mark is the
         Old English S from the app's own icon now, rather than a stock
         moustache symbol.  Space, which is
         meant to be exactly that quick look, goes to Preview now for the
         same reason.
  1.3.0  Card size is a preference, and Large is the default: 272x220, with
         a 260x175 thumbnail against the 178x113 of 1.2.0.  Small is the old
         card for when more of the history matters more than the picture.
         Stored thumbnails went up to 560x380 to stay sharp at Large, and a
         thumbnail that is too small for the card it has to fill is quietly
         regenerated from the full-resolution PNG the first time it is drawn,
         so clippings captured before this still look right.
         Also fixes a height bug that predates the strip: STRIP_H was used
         both as the panel's CONTENT height and as its window frame height,
         so the title bar ate about 24pt off the bottom and the source line
         under each thumbnail was clipped.  The window height is now the
         content height plus the panel's own measured chrome.
  1.2.0  Card rebuilt around the picture: the date is a line above the
         thumbnail, the source and size a line below it, and the thumbnail
         takes every point left over instead of sharing the card with a
         two-line footer.  113pt tall by 178 wide, against 100 by 174.
  1.1.1  Keep clear of a hidden Dock.  visibleFrame only excludes the Dock
         while the Dock is on screen; with autohide on it runs to the very
         edge, so "just above the Dock" put the strip exactly where the Dock
         slides up over it.  The reserve is now worked out from
         com.apple.dock (orientation, autohide, tilesize, magnification,
         largesize) and applied on whichever edge the Dock lives on: a
         Dock on the left or right insets the strip sideways and leaves it on
         the bottom edge, a Dock on the bottom lifts it clear.  All four
         arrangements are covered by test_stache.py.
  1.1.0  Strip layout, and it is now the default: one horizontally scrolling
         row of clippings across the bottom of the screen, sitting just above
         the Dock, which is where Tim wants to reach for them.  The grid is
         still there under Preferences > Layout for when the whole history
         needs looking at rather than the last few.
  1.0.2  The picker was opening where nobody could see it, and then hiding
         itself.  Two independent faults, both now fixed:
           * NSPanel's hidesOnDeactivate defaults to YES, so the picker
             vanished the moment Stache was not the active app - which for
             an accessory app is most of the time, and always during the
             instant between ordering the panel front and activating.  It is
             now explicitly NO.
           * setFrameAutosaveName_ persists the window's CURRENT frame the
             moment it is called, so the frame saved at build time (the
             creation rect, 0,0) was always there to be restored and
             _centerOnActiveScreen() never ran.  The panel opened in the
             bottom-left corner under the Dock, 31pt off the bottom of the
             screen.  The frame is now saved and restored by hand, validated
             against the screens that actually exist, and centred whenever
             the saved one would not be properly visible.
         The panel is also a floating window now, and joins every Space, so
         it comes up over full-screen apps and wherever Tim happens to be.
  1.0.1  Tim's own artwork as the app icon - three moustaches on yellow
         behind a translucent S - and the menu bar mark changed to match it.
  1.0.0  First release.
"""

APP_VERSION = "2.30.3"
COPYRIGHT = "© 2026 Tim McCoy"
APP_NAME = "Stache"
BUNDLE_ID = "com.timmccoy.stache"

import base64
import ctypes
import hashlib
import hmac
import json
import os
import sqlite3
import subprocess
import sys
import threading
import time
from datetime import datetime

import shutil
import tempfile
import re
import objc
from AppKit import (
    NSAlert,
    NSSharingService,
    NSSharingServiceNameSendViaAirDrop,
    NSSharingServiceNameComposeMessage,
    NSOpenPanel,
    NSTextView,
    NSWorkspaceOpenConfiguration,
    NSApplication,
    NSApp,
    NSBackingStoreBuffered,
    NSBezierPath,
    NSBitmapImageRep,
    NSBitmapImageFileTypePNG,
    NSButton,
    NSColor,
    NSSlider,
    NSCompositingOperationSourceOver,
    NSDeviceRGBColorSpace,
    NSEvent,
    NSEventModifierFlagCommand,
    NSEventModifierFlagControl,
    NSEventModifierFlagOption,
    NSEventModifierFlagShift,
    NSEventMaskKeyDown,
    NSFont,
    NSFontAttributeName,
    NSForegroundColorAttributeName,
    NSGraphicsContext,
    NSShadow,
    NSImage,
    NSImageScaleProportionallyUpOrDown,
    NSImageView,
    NSLineBreakByTruncatingTail,
    NSMakeRect,
    NSPointInRect,
    NSMakeSize,
    NSMenu,
    NSMenuItem,
    NSMutableParagraphStyle,
    NSPanel,
    NSParagraphStyleAttributeName,
    NSPasteboard,
    NSPopUpButton,
    NSPasteboardTypePNG,
    NSPasteboardTypeString,
    NSPasteboardTypeTIFF,
    NSScreen,
    NSScrollView,
    NSSearchField,
    NSSegmentedControl,
    NSSegmentSwitchTrackingSelectOne,
    NSStatusBar,
    NSTextField,
    NSTrackingActiveInKeyWindow,
    NSTrackingArea,
    NSTrackingMouseEnteredAndExited,
    NSVariableStatusItemLength,
    NSView,
    NSViewHeightSizable,
    NSViewMaxXMargin,
    NSViewMinXMargin,
    NSLayoutAttributeLeft,
    NSLayoutAttributeRight,
    NSTitlebarAccessoryViewController,
    NSWindowCloseButton,
    NSWindowTitleHidden,
    NSViewMinYMargin,
    NSViewWidthSizable,
    NSFloatingWindowLevel,
    NSWindowCollectionBehaviorCanJoinAllSpaces,
    NSWindowCollectionBehaviorFullScreenAuxiliary,
    NSWindowStyleMaskClosable,
    NSWindowStyleMaskResizable,
    NSWindowStyleMaskTitled,
    NSWindowStyleMaskUtilityWindow,
    NSRunningApplication,
    NSWorkspace,
)
from Quartz import (
    CGWindowListCopyWindowInfo,
    QLPreviewPanel,
    kCGNullWindowID,
    kCGWindowListExcludeDesktopElements,
    kCGWindowListOptionOnScreenOnly,
)
from Foundation import (
    NSAppleScript,
    NSAttributedString,
    NSBundle,
    NSRectFromString,
    NSStringFromRect,
    NSData,
    NSDate,
    NSMakePoint,
    NSObject,
    NSRunLoop,
    NSRunLoopCommonModes,
    NSTimer,
    NSURL,
    NSString,
    NSUserDefaults,
    NSZeroRect,
)

# ---------------------------------------------------------------------------
# Paths and defaults
# ---------------------------------------------------------------------------

SUPPORT_DIR = os.path.expanduser("~/Library/Application Support/Stache")
BLOB_DIR = os.path.join(SUPPORT_DIR, "blobs")
THUMB_DIR = os.path.join(SUPPORT_DIR, "thumbs")
EXPORT_DIR = os.path.join(SUPPORT_DIR, "exports")   # text written out to open


def export_path(item_id):
    """Where a text clipping is written so another application can open it."""
    return os.path.join(EXPORT_DIR, "clipping-%d.txt" % int(item_id))
DB_PATH = os.path.join(SUPPORT_DIR, "stache.sqlite3")
AGENT_PLIST = os.path.expanduser(
    "~/Library/LaunchAgents/%s.plist" % BUNDLE_ID)

# The Mac App Store edition runs in the App Sandbox, which rules out a
# LaunchAgent, a link into /usr/local/bin, Apple events to Finder, writes to
# ~/.go_locations and a self-update check.  Its build sets the Info.plist key
# StacheAppStore; every other build leaves it out and keeps those features.
APP_STORE = bool(
    NSBundle.mainBundle().objectForInfoDictionaryKey_("StacheAppStore"))

POLL_SECONDS = 0.35

# NSUserDefaults keys.
DEF_HOTKEY_CODE = "StacheHotKeyCode"
DEF_HOTKEY_MODS = "StacheHotKeyMods"      # Carbon modifier mask
DEF_LOC_CODE = "StacheLocationKeyCode"   # Save Finder location chord
DEF_LOC_MODS = "StacheLocationKeyMods"
DEF_MAX_ITEMS = "StacheMaxItems"
DEF_MAX_DAYS = "StacheMaxDays"
DEF_CAPTURE_IMAGES = "StacheCaptureImages"
DEF_PANEL_FRAME = "StachePanelFrame"      # grid layout's saved frame
DEF_STRIP_FRAME = "StacheStripFrame"      # strip layout's saved frame
DEF_LAYOUT = "StacheLayout"               # "strip", "column" or "grid"
DEF_COLUMN_FRAME = "StacheColumnFrame"    # column layout's saved frame
DEF_HELP_SCALE = "StacheHelpTextScale"    # help window text size, x1.0
DEF_STRIP_PCT = "StacheStripWidthPercent"  # strip width, % of the screen
DEF_STRIP_H = "StacheStripHeight"         # strip window height, points; 0 = from card size
DEF_COLUMN_W = "StacheColumnWidth"        # column window width, points; 0 = from card size
DEF_CARD_SIZE = "StacheCardSize"          # "large", "medium", "small" or "custom"
DEF_CUSTOM_W = "StacheCustomCardW"        # Custom card size, in points
DEF_CUSTOM_H = "StacheCustomCardH"
DEF_BG = "StacheBackground"            # picker background: "" = system, "none", or a name in BG_COLORS
DEF_BG_SHADE = "StacheBackgroundShade"   # -100 darker .. 0 as chosen .. +100 lighter
DEF_FILTERS = "StacheFilters"             # saved searches, as a JSON list
DEF_OLDEST_FIRST = "StacheOldestFirst"    # reading order, by capture time
DEF_UPDATE_DAY = "StacheUpdateCheckedOn"  # the day the quiet check last asked
DEF_UPDATE_TAG = "StacheUpdateLatestTag"  # what it found

# Control-Option-Command-Space.  49 is the Space key.
DEFAULT_HOTKEY_CODE = 49
DEFAULT_HOTKEY_MODS = 0x1000 | 0x0800 | 0x0100      # control | option | command

# Control-Option-Command-L, for "location".
DEFAULT_LOC_CODE = 37
DEFAULT_LOC_MODS = DEFAULT_HOTKEY_MODS

DEFAULTS = {
    DEF_HOTKEY_CODE: DEFAULT_HOTKEY_CODE,
    DEF_HOTKEY_MODS: DEFAULT_HOTKEY_MODS,
    DEF_LOC_CODE: DEFAULT_LOC_CODE,
    DEF_LOC_MODS: DEFAULT_LOC_MODS,
    DEF_FILTERS: "[]",
    DEF_MAX_ITEMS: 500,
    DEF_MAX_DAYS: 30,
    DEF_CAPTURE_IMAGES: True,
    DEF_LAYOUT: "strip",
    DEF_STRIP_PCT: 60,
    DEF_STRIP_H: 0,
    DEF_COLUMN_W: 0,
    DEF_HELP_SCALE: 100,   # per cent, because prefs store ints cleanly
    DEF_CARD_SIZE: "large",
    DEF_CUSTOM_W: 160,
    DEF_CUSTOM_H: 100,
    DEF_OLDEST_FIRST: False,
    DEF_BG: "",
    DEF_BG_SHADE: 0,
}

# Pasteboard flags that mean "do not record this".  ConcealedType is what
# 1Password, LastPass, Keychain Access and the rest mark a copied password
# with; the other two mark machine-generated and throwaway content.
PRIVATE_TYPES = (
    "org.nspasteboard.ConcealedType",
    "org.nspasteboard.TransientType",
    "org.nspasteboard.AutoGeneratedType",
)

IMAGE_TYPES = (
    NSPasteboardTypePNG,
    NSPasteboardTypeTIFF,
    "public.jpeg",
    "com.compuserve.gif",
)


def defaults():
    return NSUserDefaults.standardUserDefaults()


def pref(key):
    """Read a preference, falling back to the built-in default."""
    d = defaults()
    if d.objectForKey_(key) is None:
        return DEFAULTS[key]
    fallback = DEFAULTS[key]
    if isinstance(fallback, bool):
        return bool(d.boolForKey_(key))
    if isinstance(fallback, int):
        return int(d.integerForKey_(key))
    return d.objectForKey_(key)


def set_pref(key, value):
    defaults().setObject_forKey_(value, key)


BG_COLORS = (
    ("black", "Black", (0.0, 0.0, 0.0)),
    ("white", "White", (1.0, 1.0, 1.0)),
    ("gray", "Gray", (0.5, 0.5, 0.5)),
    ("red", "Red", (0.85, 0.2, 0.2)),
    ("orange", "Orange", (0.95, 0.6, 0.15)),
    ("yellow", "Yellow", (0.98, 0.9, 0.3)),
    ("green", "Green", (0.25, 0.7, 0.3)),
    ("blue", "Blue", (0.2, 0.4, 0.85)),
)


def bg_is_clear():
    return str(pref(DEF_BG)) == "none"


def bg_base_rgb(name):
    """The (r, g, b) a background choice stands for, or None: a basic colour
    by name, or "rgb:r,g,b" for a colour that has been shaded and kept."""
    if name.startswith("rgb:"):
        try:
            r, g, b = [float(x) for x in name[4:].split(",")]
            return (r, g, b)
        except ValueError:
            return None
    for key, _label, rgb in BG_COLORS:
        if key == name:
            return rgb
    return None


def shade_rgb(rgb, shade):
    """Toward black for a negative shade, toward white for a positive one."""
    t = max(-100, min(100, int(shade))) / 100.0
    r, g, b = rgb
    if t < 0:
        return (r * (1 + t), g * (1 + t), b * (1 + t))
    return (r + (1 - r) * t, g + (1 - g) * t, b + (1 - b) * t)


def bg_color():
    """The picker's background: the chosen colour with its shade, clear for
    "none", else the system's."""
    name = str(pref(DEF_BG))
    if name == "none":
        return NSColor.clearColor()
    rgb = bg_base_rgb(name)
    if rgb is None:
        return NSColor.windowBackgroundColor()
    r, g, b = shade_rgb(rgb, pref(DEF_BG_SHADE))
    return NSColor.colorWithSRGBRed_green_blue_alpha_(r, g, b, 1.0)


# ---------------------------------------------------------------------------
# Vault
# ---------------------------------------------------------------------------

VAULT_KEY_PATH = os.path.join(SUPPORT_DIR, "vault.key")
VAULT_MAGIC = b"S2v1"

# CommonCrypto, reached through libSystem. CCCrypt is the one call needed:
# AES-256-CBC with PKCS#7 padding. The authentication is HMAC-SHA256 from
# hashlib on top, encrypt-then-MAC, so a tampered or truncated blob is
# refused rather than decrypted into rubbish.
_CC = ctypes.CDLL(None)
_CC_ENCRYPT, _CC_DECRYPT = 0, 1
_CC_AES = 0
_CC_PKCS7 = 0x0001


def _aes_cbc(key, iv, data, op):
    out = ctypes.create_string_buffer(len(data) + 32)
    moved = ctypes.c_size_t(0)
    status = _CC.CCCrypt(
        ctypes.c_uint32(op), ctypes.c_uint32(_CC_AES),
        ctypes.c_uint32(_CC_PKCS7), key, ctypes.c_size_t(len(key)),
        iv, data, ctypes.c_size_t(len(data)),
        out, ctypes.c_size_t(len(out)), ctypes.byref(moved))
    if status != 0:
        raise ValueError("CCCrypt failed with status %d" % status)
    return out.raw[:moved.value]


class Vault(object):
    """Encryption for hidden clippings, with Touch ID standing at the door.

    WHAT THIS PROTECTS AGAINST, precisely, because the difference matters:
    the clippings are real ciphertext, so copying stache.sqlite3 — off a
    backup, out of a synced folder, over someone's shoulder — yields
    nothing. Thumbnails and blobs of hidden images are encrypted too, and
    the row's digest is replaced with random bytes so the content cannot
    even be matched against a known file.

    WHAT IT DOES NOT PROTECT AGAINST: the key is a file in Application
    Support, mode 0600. Anything running as this user can read it, this app
    included, and Touch ID is a gate on the interface rather than on the
    key. That was a deliberate choice — the keychain that CAN hold a key
    behind biometry needs an entitlement authorised by a provisioning
    profile, and the app has none. Said plainly here so nobody reads more
    into the padlock than it deserves.
    """

    def __init__(self, path=VAULT_KEY_PATH):
        self.path = path
        self._unlocked_until = 0.0

    # -- the key ----------------------------------------------------------

    def _master(self):
        """The 32 bytes everything derives from, made on first use."""
        if os.path.exists(self.path):
            with open(self.path, "rb") as fh:
                key = fh.read()
            if len(key) == 32:
                return key
        key = os.urandom(32)
        # Written 0600 from the start rather than chmod-ed afterwards: a
        # world-readable instant is still an instant.
        fd = os.open(self.path, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "wb") as fh:
            fh.write(key)
        return key

    def _subkeys(self):
        master = self._master()
        enc = hmac.new(master, b"stache-encrypt", hashlib.sha256).digest()
        mac = hmac.new(master, b"stache-mac", hashlib.sha256).digest()
        return enc, mac

    def exists(self):
        return os.path.exists(self.path)

    # -- sealing ----------------------------------------------------------

    def seal(self, data):
        """bytes -> magic | iv | mac | ciphertext."""
        if isinstance(data, str):
            data = data.encode("utf-8")
        enc, mac = self._subkeys()
        iv = os.urandom(16)
        body = _aes_cbc(enc, iv, data, _CC_ENCRYPT)
        tag = hmac.new(mac, iv + body, hashlib.sha256).digest()
        return VAULT_MAGIC + iv + tag + body

    def unseal(self, blob):
        """The reverse, refusing anything that fails its MAC."""
        if not blob or len(blob) < 4 + 16 + 32 or blob[:4] != VAULT_MAGIC:
            raise ValueError("not a sealed value")
        iv = blob[4:20]
        tag = blob[20:52]
        body = blob[52:]
        enc, mac = self._subkeys()
        if not hmac.compare_digest(
                tag, hmac.new(mac, iv + body, hashlib.sha256).digest()):
            raise ValueError("sealed value failed its MAC")
        return _aes_cbc(enc, iv, body, _CC_DECRYPT)

    def seal_text(self, text):
        return base64.b64encode(self.seal(text or "")).decode("ascii")

    def unseal_text(self, blob):
        return self.unseal(base64.b64decode(blob)).decode("utf-8", "replace")

    # -- the door ---------------------------------------------------------

    def biometrics_available(self):
        try:
            import LocalAuthentication as LA
        except ImportError:
            return False
        ctx = LA.LAContext.alloc().init()
        ok, _err = ctx.canEvaluatePolicy_error_(
            LA.LAPolicyDeviceOwnerAuthentication, None)
        return bool(ok)

    def unlocked(self):
        return time.time() < self._unlocked_until

    def lock(self):
        self._unlocked_until = 0.0

    def unlock(self, reason="show your hidden clippings", minutes=5):
        """Ask for Touch ID, and hold the answer for a few minutes.

        DeviceOwnerAuthentication rather than the biometrics-only policy, so
        a sleeping keyboard or a failed finger falls back to the login
        password instead of locking Tim out of his own clippings.

        evaluatePolicy is asynchronous; the answer arrives on a callback.
        The run loop is pumped rather than blocked, because blocking the
        main thread here means the Touch ID sheet never draws.
        """
        if self.unlocked():
            return True
        try:
            import LocalAuthentication as LA
            from Foundation import NSRunLoop, NSDate
        except ImportError:
            return False
        ctx = LA.LAContext.alloc().init()
        state = {}
        ctx.evaluatePolicy_localizedReason_reply_(
            LA.LAPolicyDeviceOwnerAuthentication, reason,
            lambda ok, err: state.update(ok=bool(ok)))
        loop = NSRunLoop.currentRunLoop()
        deadline = NSDate.dateWithTimeIntervalSinceNow_(60)
        while "ok" not in state and NSDate.date().compare_(deadline) < 0:
            loop.runMode_beforeDate_(
                "kCFRunLoopDefaultMode",
                NSDate.dateWithTimeIntervalSinceNow_(0.05))
        if state.get("ok"):
            self._unlocked_until = time.time() + minutes * 60
            return True
        return False


# ---------------------------------------------------------------------------
# Store
# ---------------------------------------------------------------------------

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    kind     TEXT    NOT NULL,          -- 'text' or 'image'
    created  REAL    NOT NULL,          -- unix time of the capture
    digest   TEXT    NOT NULL,          -- sha256 of the payload, for dedupe
    preview  TEXT    NOT NULL DEFAULT '',
    body     TEXT,                      -- full text ('text'), or any string
                                        -- that came alongside an image
    blob     TEXT,                      -- PNG filename under blobs/
    thumb    TEXT,                      -- PNG filename under thumbs/
    width    INTEGER DEFAULT 0,
    height   INTEGER DEFAULT 0,
    nbytes   INTEGER DEFAULT 0,
    app      TEXT    DEFAULT '',
    pinned   INTEGER NOT NULL DEFAULT 0,
    used     REAL,                        -- last recalled; created is the
                                          -- capture and never changes
    stamp    TEXT    DEFAULT '',         -- the capture time, written several
                                         -- ways, so dates are searchable
    hidden   INTEGER NOT NULL DEFAULT 0, -- sealed: body, preview and any
                                         -- blob are ciphertext
    changed  REAL,                       -- when it was last pinned, hidden
                                         -- or revealed; orders the lists
    label    TEXT                        -- a note ABOUT the clipping, never
                                         -- part of what is copied
);
CREATE INDEX IF NOT EXISTS items_created ON items (created DESC);
CREATE INDEX IF NOT EXISTS items_digest  ON items (digest);
"""


MONTHS = ("january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december")
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday",
            "saturday", "sunday")


def time_stamp(created):
    """One moment written every way somebody might type it.

    Searching a unix timestamp is hopeless, and SQLite cannot produce month
    names, so the searchable form is built once at capture and stored beside
    the clipping.
    """
    when = datetime.fromtimestamp(created)
    return " ".join((
        when.strftime("%Y-%m-%d"),          # 2026-08-28
        when.strftime("%m/%d/%Y"),          # 08/28/2026
        when.strftime("%-m/%-d"),           # 8/28
        when.strftime("%b %-d"),            # Aug 28
        when.strftime("%B"),                # August
        when.strftime("%A"),                # Thursday
        when.strftime("%-I:%M %p"),         # 12:55 PM
        when.strftime("%H:%M"),             # 12:55
    ))


def date_query(query):
    """Read a search box entry as a date.

    Returns ("range", start, end) for a relative phrase, ("stamp",) when the
    text should be matched against the stored stamp, or None when it is an
    ordinary word search.  Deciding this up front is what keeps a search for
    "may" or "march" from being treated as a date only sometimes — and keeps
    a search for "report" from matching every clipping that happens to fall
    on a Thursday.
    """
    text = " ".join(query.lower().split())
    if not text:
        return None

    now = datetime.now()
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    day = 86400.0
    today = midnight.timestamp()
    relative = {
        "today": (today, today + day),
        "yesterday": (today - day, today),
        "this week": (today - now.weekday() * day, today + day),
        "last week": (today - (now.weekday() + 7) * day,
                      today - now.weekday() * day),
        "this month": (midnight.replace(day=1).timestamp(), today + day),
    }
    if text in relative:
        start, end = relative[text]
        return ("range", start, end)

    if any(ch.isdigit() for ch in text):
        return ("stamp",)
    if len(text) >= 3 and any(name.startswith(text)
                              for name in MONTHS + WEEKDAYS):
        return ("stamp",)
    return None


def expiry_warning_days(max_days):
    """How long before the age limit a clipping starts saying so.

    A tenth of the limit, and never less than a day: long enough on a
    30-day limit (3 days) to do something about it, short enough on a
    3-day limit not to be red for its whole life.
    """
    return max(1.0, max_days * 0.1)


def preview_of(text):
    """The one-line summary a card draws. Shared by capture and by editing:
    two ways of deriving it would eventually disagree."""
    return " ".join((text or "").split())[:400]


class Item(object):
    """One row of the history, in a form the views can draw without SQL."""

    __slots__ = ("id", "kind", "created", "preview", "body", "blob", "thumb",
                 "width", "height", "nbytes", "app", "pinned", "used",
                 "edited", "hidden", "label")

    def __init__(self, row):
        (self.id, self.kind, self.created, self.preview, self.body,
         self.blob, self.thumb, self.width, self.height, self.nbytes,
         self.app, self.pinned, self.used, self.edited, self.hidden,
         self.label) = row

    def url(self):
        """The link, if this clipping is one — otherwise None.

        The same rule the URL filter counts: a text clipping whose whole
        body is a single http(s) link. Deciding it here rather than only in
        SQL keeps the two answers from drifting apart."""
        if self.kind != "text":
            return None
        text = (self.body or self.preview or "").strip()
        if " " in text or "\n" in text:
            return None
        return text if text.startswith(("http://", "https://")) else None

    @property
    def blob_path(self):
        return os.path.join(BLOB_DIR, self.blob) if self.blob else None

    @property
    def thumb_path(self):
        return os.path.join(THUMB_DIR, self.thumb) if self.thumb else None

    def when(self):
        """When it was captured.  This never changes."""
        return datetime.fromtimestamp(self.created).strftime("%b %-d, %-I:%M %p")

    def used_label(self):
        """When it was last put back on the clipboard, if that has happened
        since it was captured.  Same day gets just the time."""
        if not self.used or self.used - self.created < 1.0:
            return ""
        captured = datetime.fromtimestamp(self.created)
        recalled = datetime.fromtimestamp(self.used)
        if recalled.date() == captured.date():
            return recalled.strftime("used %-I:%M %p")
        return recalled.strftime("used %b %-d, %-I:%M %p")

    def last_active(self):
        """The moment the age limit counts from: the last recall, or the
        capture if it has never been recalled."""
        return self.used or self.created

    def days_left(self, max_days):
        """Days until the age limit takes it, or None if it is safe."""
        if self.pinned or self.kind == "note" or not max_days:
            return None
        return max_days - (time.time() - self.last_active()) / 86400.0

    def expiry_label(self, max_days):
        left = self.days_left(max_days)
        if left is None or left > expiry_warning_days(max_days):
            return ""
        if left <= 0:
            return "expiring"
        if left < 1:
            return "expires today"
        days = int(round(left))
        return "%d day%s left" % (days, "" if days == 1 else "s")

    def detail(self):
        bits = []
        if self.app:
            bits.append(self.app)
        if self.kind == "image":
            bits.append("%d x %d" % (self.width, self.height))
        else:
            n = len(self.body or "")
            bits.append("%s char%s" % (f"{n:,}", "" if n == 1 else "s"))
        return "  ·  ".join(bits)


class Store(object):
    """SQLite index plus the PNG files on disk.

    Blobs live outside the database on purpose: an image item is then a real
    file that Preview and the Finder can open straight from the picker's
    context menu, and the database stays small enough to be read on every
    keystroke of the search field.
    """

    COLUMNS = ("id, kind, created, preview, body, blob, thumb, "
               "width, height, nbytes, app, pinned, used, "
               "COALESCE(edited, 0), COALESCE(hidden, 0), COALESCE(label, '')")

    def __init__(self, path=DB_PATH, vault=None):
        for d in (SUPPORT_DIR, BLOB_DIR, THUMB_DIR, EXPORT_DIR):
            os.makedirs(d, exist_ok=True)
        self.vault = vault if vault is not None else Vault()
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA)
        self._migrate()
        self.db.commit()
        if self.vault.exists():
            self.reseal_damaged()
        self.sweep_exports()

    def _migrate(self):
        """Add the stamp column to a database written before 1.4.0, and fill
        it in for everything already there."""
        columns = [r[1] for r in self.db.execute("PRAGMA table_info(items)")]
        if "stamp" not in columns:
            self.db.execute("ALTER TABLE items ADD COLUMN stamp TEXT DEFAULT ''")
        if "used" not in columns:
            # Before 1.8.0 a recall overwrote `created`. Nothing can recover
            # the original capture times that were lost, but from here on the
            # two are kept apart.
            self.db.execute("ALTER TABLE items ADD COLUMN used REAL")
            self.db.execute("UPDATE items SET used = created")
        if "edited" not in columns:
            # 1.15.0: a pinned clipping can be edited in place, and a card
            # that has been must stop claiming to be a verbatim capture.
            self.db.execute(
                "ALTER TABLE items ADD COLUMN edited INTEGER NOT NULL DEFAULT 0")
        if "changed" not in columns:
            # 2.1.0: pinning or hiding a clipping is an act, and the lists
            # order by when it happened. Left NULL for everything already
            # captured, which falls back to `used` and then `created`.
            self.db.execute("ALTER TABLE items ADD COLUMN changed REAL")
        if "slot" not in columns:
            # 2.27.0: a clipping dragged to a new place. The lists sort on
            # slot first when there is one; recalling, pinning, hiding or
            # editing a clipping clears it, so those still bring it forward.
            self.db.execute("ALTER TABLE items ADD COLUMN slot REAL")
        if "label" not in columns:
            # 2.29.0: a short label that rides with a clipping.
            self.db.execute("ALTER TABLE items ADD COLUMN label TEXT")
        self.db.execute(
            "CREATE TRIGGER IF NOT EXISTS items_slot_reset "
            "AFTER UPDATE OF used, changed ON items "
            "BEGIN UPDATE items SET slot = NULL WHERE id = NEW.id; END")
        if "hidden" not in columns:
            # 2.0.0: the hidden filter. Default 0, so every clipping already
            # captured stays exactly as visible as it was.
            self.db.execute(
                "ALTER TABLE items ADD COLUMN hidden INTEGER NOT NULL DEFAULT 0")
        rows = self.db.execute(
            "SELECT id, created FROM items WHERE stamp IS NULL OR stamp = ''"
        ).fetchall()
        for item_id, created in rows:
            self.db.execute("UPDATE items SET stamp = ? WHERE id = ?",
                            (time_stamp(created), item_id))
        if rows:
            self.db.commit()

    def close(self):
        self.db.close()

    # -- reading ----------------------------------------------------------

    # What counts as a URL, decided in SQL rather than stored: a text
    # clipping whose whole body is one link.  Deriving it means no schema
    # change and no migration for the clippings already captured.  A URL is
    # NOT also counted as text, so the four kinds sum to the total.
    URL_TEST = ("kind = 'text'"
                " AND (TRIM(COALESCE(body, '')) LIKE 'http://%'"
                "      OR TRIM(COALESCE(body, '')) LIKE 'https://%')"
                " AND INSTR(TRIM(COALESCE(body, '')), ' ') = 0")

    def _kind_clause(self, kind):
        """The SQL for one filter, as (clause, args).

        A kind is either one of the built-in names or a saved search, which
        arrives as ("search", "<query>"). Both come back in the same shape so
        items() and counts() do not have to know which they were given —
        that is what lets a filter be made up at runtime instead of living in
        a tuple at the top of the file.
        """
        if isinstance(kind, tuple) and kind and kind[0] == "search":
            return self._search_clause(kind[1])
        if isinstance(kind, tuple) and kind and kind[0] == "ids":
            # A filter made from a search: exactly the clippings it found.
            ids = list(kind[1])
            if not ids:
                return "0", []
            return "id IN (%s)" % ",".join("?" * len(ids)), ids
        if kind == "image":
            return "kind = 'image'", []
        if kind == "note":
            return "kind = 'note'", []
        if kind == "url":
            return self.URL_TEST, []
        if kind == "text":
            return "kind = 'text' AND NOT (%s)" % self.URL_TEST, []
        if kind == "pinned":
            return "pinned = 1", []
        if kind == "hidden":
            return "hidden = 1", []
        return None, []

    def _search_clause(self, query):
        """The text/date search, as (sql, args). Shared by items() and
        counts() so a filter's number always describes the list the same
        search would produce."""
        if not query:
            return None, []
        like = "%" + query + "%"
        clause = ("preview LIKE ? OR body LIKE ? OR app LIKE ? "
                  "OR label LIKE ?")
        args = [like, like, like, like]
        dated = date_query(query)
        if dated and dated[0] == "range":
            # A relative phrase is a time range, not a string to match.
            clause += " OR (created >= ? AND created < ?)"
            args += [dated[1], dated[2]]
        elif dated:
            clause += " OR stamp LIKE ?"
            args.append(like)
        return clause, args

    BUILT_IN_KINDS = (None, "pinned", "note", "image", "text", "url",
                      "hidden")

    def counts(self, query="", kinds=None):
        """How many clippings each filter would show, under this search.

        `kinds` is whatever the picker is showing — the built-ins, plus any
        saved searches the user has made into filters. Keys in the answer are
        the kind itself for a built-in and the ("search", query) tuple for a
        saved one, so the caller can look up either without a second rule.
        """
        search, base = self._search_clause(query)
        out = {}
        for kind in (self.BUILT_IN_KINDS if kinds is None else kinds):
            where, args = [], list(base)
            clause, clause_args = self._kind_clause(kind)
            if clause:
                where.append("(%s)" % clause)
                args = clause_args + args
            if search:
                where.append("(%s)" % search)
            if kind != "hidden":
                where.append("hidden = 0")
            sql = "SELECT COUNT(*) FROM items"
            if where:
                sql += " WHERE " + " AND ".join(where)
            out[kind or "all"] = self.db.execute(sql, args).fetchone()[0]
        return out

    def items(self, query="", kind=None, limit=1000):
        sql = "SELECT %s FROM items" % self.COLUMNS
        where, args = [], []
        clause, clause_args = self._kind_clause(kind)
        if clause:
            where.append("(%s)" % clause)
            args += clause_args
        # Hidden clippings are absent from every list except their own. Not
        # greyed out, not shown as a padlock — absent, because a card that
        # says "something is here" is itself the leak.
        if kind != "hidden":
            where.append("hidden = 0")
        search, search_args = self._search_clause(query)
        if search:
            where.append("(%s)" % search)
            args += search_args
        if where:
            sql += " WHERE " + " AND ".join(where)
        # Ordered by last use, so a recalled clipping comes to the front —
        # without disturbing the capture time the card shows.
        # Oldest-first is reading order and means the order COLLECTED, so it
        # sorts on the capture time alone: recalling, editing, pinning or
        # hiding must not move a clipping. The newest `limit` are chosen
        # first and then turned round, so a long history shows its recent end.
        oldest_first = pref(DEF_OLDEST_FIRST)
        # Newest first, full stop. Pinned clippings used to be forced to the
        # front of every list, which meant the picker did not open on the
        # thing just copied — the whole point of opening it. A pinned or
        # hidden clipping still reaches the front of its own filter, because
        # pinning and hiding set `changed` and that is what is sorted on.
        if oldest_first:
            sql += " ORDER BY COALESCE(slot, created) DESC, id DESC LIMIT ?"
        else:
            sql += " ORDER BY COALESCE(slot, changed, used, created) DESC LIMIT ?"
        args.append(limit)
        found = [Item(r) for r in self.db.execute(sql, args)]
        return found[::-1] if oldest_first else found

    def move_item(self, item_id, prev_id, next_id, ascending):
        """Put a clipping between two others, as the list shows them.

        prev_id is the clipping drawn before it and next_id the one after
        (either may be None at an end); ascending is True in reading order,
        where earlier means a smaller sort key.  The new key sits halfway
        between the neighbours' keys, so nothing else is rewritten.
        """
        expr = ("COALESCE(slot, created)" if ascending
                else "COALESCE(slot, changed, used, created)")

        def key(other):
            if other is None:
                return None
            row = self.db.execute(
                "SELECT %s FROM items WHERE id = ?" % expr,
                (other,)).fetchone()
            return row[0] if row else None

        kp, kn = key(prev_id), key(next_id)
        if kp is not None and kn is not None:
            new = (kp + kn) / 2.0
        elif kp is not None:
            new = kp + (1.0 if ascending else -1.0)
        elif kn is not None:
            new = kn + (-1.0 if ascending else 1.0)
        else:
            return
        self.db.execute("UPDATE items SET slot = ? WHERE id = ?",
                        (new, item_id))
        self.db.commit()

    def get(self, item_id):
        row = self.db.execute(
            "SELECT %s FROM items WHERE id = ?" % self.COLUMNS,
            (item_id,)).fetchone()
        return Item(row) if row else None

    def count(self, include_hidden=False):
        """How many clippings there are — not counting hidden ones.

        The status line reads this, and "7 of 12" beside a list of seven
        would announce that five exist somewhere. Callers that genuinely
        need the true total, like the retention sweep, ask for it.
        """
        sql = "SELECT COUNT(*) FROM items"
        if not include_hidden:
            sql += " WHERE hidden = 0"
        return self.db.execute(sql).fetchone()[0]

    def disk_bytes(self):
        total = os.path.getsize(DB_PATH) if os.path.exists(DB_PATH) else 0
        for d in (BLOB_DIR, THUMB_DIR):
            for name in os.listdir(d):
                try:
                    total += os.path.getsize(os.path.join(d, name))
                except OSError:
                    pass
        return total

    # -- writing ----------------------------------------------------------

    def add_text(self, text, app=""):
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if self._promote(digest):
            return None
        preview = preview_of(text)
        now = time.time()
        cur = self.db.execute(
            "INSERT INTO items (kind, created, digest, preview, body, "
            "nbytes, app, stamp, used) "
            "VALUES ('text', ?, ?, ?, ?, ?, ?, ?, ?)",
            (now, digest, preview, text,
             len(text.encode("utf-8")), app, time_stamp(now), now))
        self.db.commit()
        return cur.lastrowid

    def add_note(self, text=""):
        """A note is a clipping you wrote rather than copied.

        It is an ordinary row with kind 'note', which is the whole point:
        search, pinning, filters, the card grid, Quick Look and edit-in-place
        all work on it without a line of new code. What it does NOT get is a
        digest that can collide with a capture — two empty notes are two
        notes, not one promoted twice — so the digest carries the row's own
        creation time.
        """
        now = time.time()
        digest = hashlib.sha256(("note:%r:%r" % (now, text)).encode("utf-8")).hexdigest()
        cur = self.db.execute(
            "INSERT INTO items (kind, created, digest, preview, body, "
            "nbytes, app, stamp, used) "
            "VALUES ('note', ?, ?, ?, ?, ?, 'Note', ?, ?)",
            (now, digest, preview_of(text or "New note"), text,
             len((text or "").encode("utf-8")), time_stamp(now), now))
        self.db.commit()
        return cur.lastrowid

    def add_image(self, png_bytes, width, height, app="", alt_text=None):
        digest = hashlib.sha256(png_bytes).hexdigest()
        if self._promote(digest):
            return None
        blob = "%s.png" % digest[:24]
        with open(os.path.join(BLOB_DIR, blob), "wb") as fh:
            fh.write(png_bytes)
        thumb = make_thumbnail(os.path.join(BLOB_DIR, blob), blob)
        preview = "Image %d x %d" % (width, height)
        now = time.time()
        cur = self.db.execute(
            "INSERT INTO items (kind, created, digest, preview, body, blob, "
            "thumb, width, height, nbytes, app, stamp, used) "
            "VALUES ('image', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (now, digest, preview, alt_text, blob, thumb,
             width, height, len(png_bytes), app, time_stamp(now), now))
        self.db.commit()
        return cur.lastrowid

    def _promote(self, digest):
        """Move an identical earlier capture back to the top.

        Copying the same thing twice should not fill the history with
        duplicates, but it should still be the newest thing in the picker -
        that is usually exactly why it was copied again.
        """
        row = self.db.execute(
            "SELECT id FROM items WHERE digest = ? LIMIT 1",
            (digest,)).fetchone()
        if not row:
            return False
        # Copying the same thing again is a fresh use of it, not a fresh
        # capture: the capture time stays where it was.
        now = time.time()
        self.db.execute("UPDATE items SET used = ? WHERE id = ?",
                        (now, row[0]))
        self.db.commit()
        return True

    def touch(self, item_id):
        """Record a recall.  Never moves the capture time."""
        self.db.execute("UPDATE items SET used = ? WHERE id = ?",
                        (time.time(), item_id))
        self.db.commit()

    def set_thumb(self, item_id, name):
        self.db.execute("UPDATE items SET thumb = ? WHERE id = ?",
                        (name, item_id))
        self.db.commit()

    def set_body(self, item_id, text):
        """Replace a text clipping's content, in place.

        Everything derived from the body goes with it — the preview the card
        draws and the byte count it reports — or the card would describe the
        old content. `edited` is set so it stops claiming to be a verbatim
        capture, and `used` is touched because editing is using it: it goes
        to the front and its retention clock restarts.
        """
        text = text or ""
        row = self.db.execute("SELECT kind, created FROM items WHERE id = ?",
                              (item_id,)).fetchone()
        kind = row[0] if row else "text"
        if kind == "note":
            # A note's digest stays namespaced. Hashing the bare text would
            # let a note collide with a capture of the same words, and the
            # next time those words were copied _promote() would find the
            # note and bump it instead of recording the clipping. `edited`
            # stays off too: it marks a capture that no longer matches what
            # was copied, and a note was never a capture.
            digest = hashlib.sha256(
                ("note:%r:%r" % (row[1], text)).encode("utf-8")).hexdigest()
            edited = 0
        else:
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            edited = 1
        body, preview = text, preview_of(text or "Empty note")
        if self.db.execute("SELECT hidden FROM items WHERE id = ?",
                           (item_id,)).fetchone()[0]:
            # Editing a hidden clipping used to write the plaintext straight
            # back into the sealed row: the secret ended up in the database
            # in the clear, and the card then said "could not be unsealed"
            # because it no longer was. What comes out of the editor is
            # plain text whatever the row is, so it is re-sealed here, and
            # the digest is randomised again so the new text cannot be
            # matched either.
            body = self.vault.seal_text(text)
            preview = self.vault.seal_text(preview)
            digest = os.urandom(32).hex()
        self.db.execute(
            "UPDATE items SET body = ?, preview = ?, nbytes = ?, "
            "digest = ?, edited = ?, used = ? WHERE id = ?",
            (body, preview, len(text.encode("utf-8")), digest, edited,
             time.time(), item_id))
        self.db.commit()

    def replace_image(self, item_id, png, width, height):
        """Swap an image clipping's picture for another, keeping its row.

        The blob keeps its filename, so nothing else has to be told. The
        thumbnail is rebuilt rather than left describing the old picture,
        which is exactly the trap a crop falls into: at card size a small
        change is invisible and the stale thumbnail looks correct.
        """
        row = self.db.execute(
            "SELECT blob, hidden FROM items WHERE id = ?",
            (item_id,)).fetchone()
        if row is None or not row[0]:
            return False
        name, hidden = row[0], row[1]
        path = os.path.join(BLOB_DIR, name)
        try:
            os.makedirs(BLOB_DIR, exist_ok=True)
            with open(path, "wb") as fh:
                # A hidden clipping's picture goes back sealed, and gets no
                # thumbnail: writing the new PNG in the clear would undo the
                # hiding, and a thumbnail of a secret is a smaller secret.
                fh.write(self.vault.seal(png) if hidden else png)
        except OSError:
            return False
        thumb = None if hidden else make_thumbnail(path, name)
        self.db.execute(
            "UPDATE items SET width = ?, height = ?, nbytes = ?, thumb = ?, "
            "digest = ?, edited = 1, used = ? WHERE id = ?",
            (width, height, len(png), thumb or "",
             os.urandom(32).hex() if hidden else hashlib.sha256(png).hexdigest(),
             time.time(), item_id))
        self.db.commit()
        return True

    def set_pinned(self, item_id, pinned):
        self.db.execute("UPDATE items SET pinned = ?, changed = ? WHERE id = ?",
                        (1 if pinned else 0, time.time(), item_id))
        self.db.commit()

    def set_label(self, item_id, label):
        """Attach (or, when empty, remove) a label.  A label pins the
        clipping unless it already is, so it cannot be deleted by accident;
        removing the label leaves the pin alone."""
        label = " ".join((label or "").split())[:80]
        if label:
            self.db.execute(
                "UPDATE items SET label = ? WHERE id = ?", (label, item_id))
            self.db.execute(
                "UPDATE items SET pinned = 1, changed = ? "
                "WHERE id = ? AND pinned = 0", (time.time(), item_id))
        else:
            self.db.execute(
                "UPDATE items SET label = NULL WHERE id = ?", (item_id,))
        self.db.commit()
        return label

    def delete(self, item_ids):
        """Delete the rows AND everything on disk that describes them.

        Three kinds of debris, not one. The blob and its thumbnail were
        always cleaned up; the EXPORT was not. A text clipping opened with
        Open or Open With is written out to exports/clipping-<id>.txt so
        another application can read it, and that copy outlived the clipping
        by any length of time — 37 of them were sitting in Tim's support
        directory for clippings deleted weeks earlier.

        Then the database itself: SQLite marks a deleted row's pages free
        and leaves the bytes in them, so the text is still in the file until
        something reuses the page. VACUUM rewrites the file without them.
        Cheap here, because the pictures live outside the database and it
        stays small.
        """
        if not item_ids:
            return
        marks = ",".join("?" * len(item_ids))
        rows = self.db.execute(
            "SELECT blob, thumb FROM items WHERE id IN (%s)" % marks,
            item_ids).fetchall()
        self.db.execute("DELETE FROM items WHERE id IN (%s)" % marks, item_ids)
        self.db.commit()
        for blob, thumb in rows:
            _unlink(os.path.join(BLOB_DIR, blob) if blob else None)
            _unlink(os.path.join(THUMB_DIR, thumb) if thumb else None)
        for item_id in item_ids:
            _unlink(export_path(item_id))
        self.db.execute("VACUUM")
        self.db.commit()

    def clear(self, keep_pinned=True):
        sql = "SELECT id FROM items"
        if keep_pinned:
            sql += " WHERE pinned = 0 AND COALESCE(label, '') = ''"
        self.delete([r[0] for r in self.db.execute(sql)])

    # -- hiding -----------------------------------------------------------

    def hide(self, item_ids):
        """Seal these clippings: body, preview, and the picture behind them.

        Everything that could describe the clipping is encrypted or thrown
        away, not merely flagged:

          body and preview  sealed, base64 in the same columns
          digest            replaced with random bytes, so the row cannot be
                            matched against a file somebody already has
          app               cleared — "1Password" beside a locked card says
                            plenty on its own
          blob              sealed in place; the thumbnail is DELETED, since
                            a thumbnail of a secret is a smaller secret
        """
        done = 0
        for item_id in item_ids:
            row = self.db.execute(
                "SELECT body, preview, blob, thumb, hidden FROM items "
                "WHERE id = ?", (item_id,)).fetchone()
            if row is None or row[4]:
                continue
            body, preview, blob, thumb, _ = row
            if blob:
                path = os.path.join(BLOB_DIR, blob)
                if os.path.exists(path):
                    with open(path, "rb") as fh:
                        sealed = self.vault.seal(fh.read())
                    with open(path, "wb") as fh:
                        fh.write(sealed)
            if thumb:
                _unlink(os.path.join(THUMB_DIR, thumb))
            # The export is the clipping's text in the clear. Sealing the
            # row and leaving that behind would be sealing the front door.
            _unlink(export_path(item_id))
            self.db.execute(
                "UPDATE items SET hidden = 1, body = ?, preview = ?, "
                "thumb = NULL, app = '', digest = ?, changed = ? "
                "WHERE id = ?",
                (self.vault.seal_text(body or ""),
                 self.vault.seal_text(preview or ""),
                 os.urandom(32).hex(), time.time(), item_id))
            done += 1
        self.db.commit()
        return done

    def reveal(self, item_ids):
        """Put them back the way they were — the exact reverse of hide().

        The thumbnail is not restored, because it was deleted rather than
        sealed. It is rebuilt on demand the next time the card is drawn,
        which is the same path a clipping captured before thumbnails existed
        already takes.
        """
        done = 0
        for item_id in item_ids:
            row = self.db.execute(
                "SELECT body, preview, blob, hidden FROM items WHERE id = ?",
                (item_id,)).fetchone()
            if row is None or not row[3]:
                continue
            body, preview, blob, _ = row
            try:
                plain_body = self.vault.unseal_text(body or "")
                plain_preview = self.vault.unseal_text(preview or "")
            except (ValueError, TypeError):
                continue
            if blob:
                path = os.path.join(BLOB_DIR, blob)
                if os.path.exists(path):
                    with open(path, "rb") as fh:
                        raw = fh.read()
                    try:
                        with open(path, "wb") as fh:
                            fh.write(self.vault.unseal(raw))
                    except ValueError:
                        pass
            self.db.execute(
                "UPDATE items SET hidden = 0, body = ?, preview = ?, "
                "digest = ?, changed = ? WHERE id = ?",
                (plain_body, plain_preview,
                 hashlib.sha256(plain_body.encode("utf-8")).hexdigest(),
                 time.time(), item_id))
            done += 1
        self.db.commit()
        return done

    def sweep_exports(self):
        """Delete exports with no clipping behind them, or a hidden one.

        Versions before 2.5.0 never removed these, so a support directory
        holds the text of everything ever opened, including clippings
        deleted long ago and clippings since hidden.
        """
        try:
            names = os.listdir(EXPORT_DIR)
        except OSError:
            return 0
        alive = {r[0] for r in self.db.execute(
            "SELECT id FROM items WHERE hidden = 0")}
        swept = 0
        for name in names:
            if not (name.startswith("clipping-") and name.endswith(".txt")):
                continue
            try:
                item_id = int(name[len("clipping-"):-len(".txt")])
            except ValueError:
                continue
            if item_id not in alive:
                _unlink(os.path.join(EXPORT_DIR, name))
                swept += 1
        return swept

    def reseal_damaged(self):
        """Seal any hidden row whose text is sitting there in the clear.

        Needed because 2.0.1 and earlier wrote the plaintext straight back
        when a hidden clipping was edited. Rather than only fixing the write
        path and leaving the damage in place, every hidden row is checked on
        startup and re-sealed if its body will not unseal.

        The database is VACUUMed afterwards when anything was repaired:
        overwriting a value leaves the old bytes in a freed page, and the
        whole point of this feature is that the plaintext is not in the file
        for someone to find.
        """
        repaired = 0
        for item_id, body, preview in self.db.execute(
                "SELECT id, body, preview FROM items WHERE hidden = 1"):
            try:
                self.vault.unseal_text(body or "")
                continue                      # already sealed, nothing to do
            except (ValueError, TypeError):
                pass
            self.db.execute(
                "UPDATE items SET body = ?, preview = ?, digest = ? "
                "WHERE id = ?",
                (self.vault.seal_text(body or ""),
                 self.vault.seal_text(preview or ""),
                 os.urandom(32).hex(), item_id))
            repaired += 1
        if repaired:
            self.db.commit()
            self.db.execute("VACUUM")
            self.db.commit()
        return repaired

    def unsealed(self, items):
        """The same items with their text readable, for display only.

        Nothing is written back: the row stays sealed, and this copy lives
        as long as the picker is unlocked. A clipping whose MAC does not
        check out is shown as such rather than silently skipped, because a
        clipping quietly missing from a list is how somebody concludes the
        app ate it.
        """
        out = []
        for item in items:
            if not getattr(item, "hidden", 0):
                out.append(item)
                continue
            try:
                item.body = self.vault.unseal_text(item.body or "")
                item.preview = self.vault.unseal_text(item.preview or "")
            except (ValueError, TypeError):
                item.preview = "· could not be unsealed ·"
                item.body = ""
            out.append(item)
        return out

    def prune(self, max_items, max_days):
        """Retention: an item count cap and an age cap.

        Pinned and labelled clippings are exempt, and so are notes: a note is reference
        text somebody typed on purpose, and sweeping it away after thirty
        days because it had not been recalled would make the feature
        useless. Deleting one stays a deliberate act.

        Hidden clippings are exempt too, for a blunter reason: hiding one is
        as deliberate as it gets, and a sweep that silently deleted the
        things somebody took the trouble to lock away would be the worst
        possible behaviour.
        """
        doomed = []
        if max_days > 0:
            # Counted from the last USE, not the capture: a clipping being
            # reached for regularly should not age out from under you.
            cutoff = time.time() - max_days * 86400
            doomed += [r[0] for r in self.db.execute(
                "SELECT id FROM items WHERE pinned = 0 AND kind != 'note' "
                "AND hidden = 0 AND COALESCE(label, '') = '' "
                "AND COALESCE(used, created) < ?", (cutoff,))]
        if max_items > 0:
            doomed += [r[0] for r in self.db.execute(
                "SELECT id FROM items WHERE pinned = 0 AND kind != 'note' "
                "AND hidden = 0 AND COALESCE(label, '') = '' "
                "ORDER BY COALESCE(used, created) DESC LIMIT -1 OFFSET ?",
                (max_items,))]
        self.delete(sorted(set(doomed)))
        return len(set(doomed))


def _unlink(path):
    if path and os.path.exists(path):
        try:
            os.unlink(path)
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------

THUMB_W, THUMB_H = 560, 380          # >2x the largest card's box, for retina


def make_thumbnail(src_path, blob_name):
    """Render a downscaled PNG next to the blob.  Returns the filename."""
    img = NSImage.alloc().initWithContentsOfFile_(src_path)
    if img is None:
        return None
    size = img.size()
    if size.width <= 0 or size.height <= 0:
        return None
    scale = min(THUMB_W / size.width, THUMB_H / size.height, 1.0)
    tw = max(1, int(round(size.width * scale)))
    th = max(1, int(round(size.height * scale)))
    rep = NSBitmapImageRep.alloc().\
        initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(
            None, tw, th, 8, 4, True, False, NSDeviceRGBColorSpace, 0, 0)
    ctx = NSGraphicsContext.graphicsContextWithBitmapImageRep_(rep)
    if ctx is None:
        return None
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.setCurrentContext_(ctx)
    img.drawInRect_fromRect_operation_fraction_(
        NSMakeRect(0, 0, tw, th), NSZeroRect,
        NSCompositingOperationSourceOver, 1.0)
    NSGraphicsContext.restoreGraphicsState()
    data = rep.representationUsingType_properties_(NSBitmapImageFileTypePNG, {})
    name = "t_" + blob_name
    if data and data.writeToFile_atomically_(os.path.join(THUMB_DIR, name), True):
        return name
    return None


def png_from_pasteboard(pb):
    """Pull the pasteboard's image out as PNG bytes plus its pixel size.

    PNG is asked for first because that is what screenshots and most web
    images already are; anything else is round-tripped through
    NSBitmapImageRep, which is also what normalises the TIFF flavour every
    Cocoa app writes.
    """
    kind = pb.availableTypeFromArray_(list(IMAGE_TYPES))
    if kind is None:
        return None, 0, 0
    data = pb.dataForType_(kind)
    if data is None or data.length() == 0:
        return None, 0, 0
    rep = NSBitmapImageRep.imageRepWithData_(data)
    if rep is None:
        return None, 0, 0
    width, height = int(rep.pixelsWide()), int(rep.pixelsHigh())
    if width <= 0 or height <= 0:
        return None, 0, 0
    if kind == NSPasteboardTypePNG:
        png = data
    else:
        png = rep.representationUsingType_properties_(NSBitmapImageFileTypePNG, {})
    if png is None:
        return None, 0, 0
    return bytes(png), width, height


# ---------------------------------------------------------------------------
# Global hot key (Carbon)
# ---------------------------------------------------------------------------
#
# RegisterEventHotKey is the only way to claim a system-wide chord without
# asking for Accessibility: the window server delivers the event and swallows
# the keystroke, so it never reaches the app underneath.  The Cocoa
# alternative, NSEvent's global monitor, needs the Accessibility grant AND
# lets the keystroke through to whatever is in front - a space would land in
# the frontmost text field every time the picker was opened.
#
# The framework is reached through ctypes because PyObjC does not wrap the
# Carbon Event Manager.

_carbon = ctypes.CDLL("/System/Library/Frameworks/Carbon.framework/Carbon")

kEventClassKeyboard = 0x6B657962         # 'keyb'
kEventHotKeyPressed = 5

cmdKey, shiftKey, optionKey, controlKey = 0x0100, 0x0200, 0x0800, 0x1000


class _EventTypeSpec(ctypes.Structure):
    _fields_ = [("eventClass", ctypes.c_uint32), ("eventKind", ctypes.c_uint32)]


class _EventHotKeyID(ctypes.Structure):
    _fields_ = [("signature", ctypes.c_uint32), ("id", ctypes.c_uint32)]


_HANDLER = ctypes.CFUNCTYPE(ctypes.c_int32, ctypes.c_void_p,
                            ctypes.c_void_p, ctypes.c_void_p)

_carbon.GetApplicationEventTarget.restype = ctypes.c_void_p
_carbon.RegisterEventHotKey.argtypes = [
    ctypes.c_uint32, ctypes.c_uint32, _EventHotKeyID, ctypes.c_void_p,
    ctypes.c_uint32, ctypes.POINTER(ctypes.c_void_p)]
_carbon.RegisterEventHotKey.restype = ctypes.c_int32
_carbon.UnregisterEventHotKey.argtypes = [ctypes.c_void_p]
_carbon.UnregisterEventHotKey.restype = ctypes.c_int32
_carbon.InstallEventHandler.argtypes = [
    ctypes.c_void_p, _HANDLER, ctypes.c_ulong,
    ctypes.POINTER(_EventTypeSpec), ctypes.c_void_p,
    ctypes.POINTER(ctypes.c_void_p)]
_carbon.InstallEventHandler.restype = ctypes.c_int32
_carbon.GetEventParameter.argtypes = [
    ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32,
    ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_void_p]
_carbon.GetEventParameter.restype = ctypes.c_int32
kEventParamDirectObject = 0x2D2D2D2D      # '----'
typeEventHotKeyID = 0x686B6964            # 'hkid'


class HotKey(object):
    """One registered chord.  Keeping the ctypes callback alive matters:
    if Python collects it the window server calls a freed trampoline and the
    app dies the first time the hotkey is pressed."""

    def __init__(self, callback, hk_number=1):
        self._callback = callback
        self._number = hk_number
        self._ref = ctypes.c_void_p()
        self._registered = False
        self._trampoline = _HANDLER(self._fire)
        spec = _EventTypeSpec(kEventClassKeyboard, kEventHotKeyPressed)
        handler_ref = ctypes.c_void_p()
        _carbon.InstallEventHandler(
            _carbon.GetApplicationEventTarget(), self._trampoline, 1,
            ctypes.byref(spec), None, ctypes.byref(handler_ref))

    def _fire(self, next_handler, event, user_data):
        # Every HotKey hears every hot key event; only the one whose id
        # arrived answers, and the rest report eventNotHandledErr so the
        # next handler in the chain gets its turn.
        got = _EventHotKeyID()
        status = _carbon.GetEventParameter(
            event, kEventParamDirectObject, typeEventHotKeyID, None,
            ctypes.sizeof(got), None, ctypes.byref(got))
        if status != 0 or got.id != self._number:
            return -9874                              # eventNotHandledErr
        try:
            self._callback()
        except Exception as exc:                      # never let it reach C
            sys.stderr.write("Stache: hotkey handler: %r\n" % (exc,))
        return 0                                      # noErr

    def register(self, key_code, modifiers):
        self.unregister()
        hk_id = _EventHotKeyID(0x53545348, self._number)   # 'STSH'
        status = _carbon.RegisterEventHotKey(
            int(key_code), int(modifiers), hk_id,
            _carbon.GetApplicationEventTarget(), 0, ctypes.byref(self._ref))
        self._registered = (status == 0)
        return self._registered

    def unregister(self):
        if self._registered and self._ref:
            _carbon.UnregisterEventHotKey(self._ref)
        self._registered = False
        self._ref = ctypes.c_void_p()


# Key codes worth naming in the hotkey field.  Everything else falls back to
# whatever character the keyboard layout produces.
KEY_NAMES = {
    36: "Return", 48: "Tab", 49: "Space", 51: "Delete", 53: "Esc",
    76: "Enter", 96: "F5", 97: "F6", 98: "F7", 99: "F3", 100: "F8",
    101: "F9", 103: "F11", 105: "F13", 107: "F14", 109: "F10", 111: "F12",
    113: "F15", 114: "Help", 115: "Home", 116: "Page Up", 117: "Fwd Del",
    118: "F4", 119: "End", 120: "F2", 121: "Page Down", 122: "F1",
    123: "Left", 124: "Right", 125: "Down", 126: "Up",
    0: "A", 1: "S", 2: "D", 3: "F", 4: "H", 5: "G", 6: "Z", 7: "X", 8: "C",
    9: "V", 11: "B", 12: "Q", 13: "W", 14: "E", 15: "R", 16: "Y", 17: "T",
    18: "1", 19: "2", 20: "3", 21: "4", 22: "6", 23: "5", 24: "=", 25: "9",
    26: "7", 27: "-", 28: "8", 29: "0", 30: "]", 31: "O", 32: "U", 33: "[",
    34: "I", 35: "P", 37: "L", 38: "J", 39: "'", 40: "K", 41: ";", 42: "\\",
    43: ",", 44: "/", 45: "N", 46: "M", 47: ".", 50: "`",
}


def hotkey_label(code, mods):
    out = ""
    if mods & controlKey:
        out += "⌃"
    if mods & optionKey:
        out += "⌥"
    if mods & shiftKey:
        out += "⇧"
    if mods & cmdKey:
        out += "⌘"
    return out + KEY_NAMES.get(int(code), "Key %d" % code)


def carbon_mods(ns_flags):
    mods = 0
    if ns_flags & NSEventModifierFlagCommand:
        mods |= cmdKey
    if ns_flags & NSEventModifierFlagShift:
        mods |= shiftKey
    if ns_flags & NSEventModifierFlagOption:
        mods |= optionKey
    if ns_flags & NSEventModifierFlagControl:
        mods |= controlKey
    return mods


# ---------------------------------------------------------------------------
# The grid
# ---------------------------------------------------------------------------
#
# The whole grid is ONE view that draws every card itself, rather than a view
# per card.  A thousand-item history would otherwise be a thousand NSViews to
# build, lay out and tear down on every keystroke in the search field; drawing
# only the cards the scroller has exposed keeps that flat.

CARD_SIZES = {                       # name -> (width, height)
    "small": (190, 158),
    "medium": (230, 188),
    "large": (272, 220),
}
CARD_W, CARD_H = CARD_SIZES["large"]
NO_SOURCE_ICON = ("custom",)        # sizes whose caption says it in words
CUSTOM_W_RANGE = (120, 400)
CUSTOM_H_RANGE = (80, 400)


def card_size_name():
    """The card size in force: large, medium, small or custom. A "smallest"
    saved by 2.18 reads as custom, which starts at the same measurements."""
    name = str(pref(DEF_CARD_SIZE))
    if name == "smallest":
        return "custom"
    return name if name in CARD_SIZES or name == "custom" else "large"


def card_dims(name):
    """(width, height) of a named card size; custom comes from preferences,
    clamped so a typo cannot make a card nobody can read."""
    if name == "custom":
        w = max(CUSTOM_W_RANGE[0], min(CUSTOM_W_RANGE[1],
                                       int(pref(DEF_CUSTOM_W))))
        h = max(CUSTOM_H_RANGE[0], min(CUSTOM_H_RANGE[1],
                                       int(pref(DEF_CUSTOM_H))))
        return w, h
    return CARD_SIZES.get(name, CARD_SIZES["large"])
GAP, MARGIN = 12, 12
# The card is a picture with a caption above and below it, rather than a
# picture sharing the card with a footer: the date goes on top, the source
# and size underneath, and the thumbnail takes every point neither needs.
CARD_PAD = 6
DATE_H = 14
META_H = 13
LABEL_H = 13
THUMB_BOX_H = CARD_H - 2 * CARD_PAD - DATE_H - META_H - 6


def strip_overhead():
    """Window height that is not card: header, margins, hint bar, title bar."""
    return HEADER_H + 2 * MARGIN + 18 + HINT_H + TITLE_H


def column_overhead():
    """Column width that is not card: margins and the scroller."""
    return 2 * MARGIN + 16


def strip_height_range():
    return (strip_overhead() + CUSTOM_H_RANGE[0],
            strip_overhead() + CUSTOM_H_RANGE[1])


def column_width_range():
    return (column_overhead() + CUSTOM_W_RANGE[0],
            column_overhead() + CUSTOM_W_RANGE[1])


def fit_to_layout(w, h):
    """The strip's height, or the column's width, when the user has set one,
    decides the card: its height (strip) or width (column), with the chosen
    card size's proportions kept.  0 leaves the card size in charge.  The
    preference is per Mac because NSUserDefaults is: a smaller display gets
    its own number and the other Mac's is not touched."""
    layout = pref(DEF_LAYOUT)
    if layout == "strip" and int(pref(DEF_STRIP_H)) > 0:
        lo, hi = strip_height_range()
        height = max(lo, min(hi, int(pref(DEF_STRIP_H)))) - strip_overhead()
        return int(round(height * w / float(h))), height
    if layout == "column" and int(pref(DEF_COLUMN_W)) > 0:
        lo, hi = column_width_range()
        width = max(lo, min(hi, int(pref(DEF_COLUMN_W)))) - column_overhead()
        return width, int(round(width * h / float(w)))
    return w, h


def apply_card_size():
    """Card size is a preference, so the measurements that hang off it are
    recomputed rather than fixed at import time.  Everything that draws or
    places a card reads these at the moment it needs them."""
    global CARD_W, CARD_H, THUMB_BOX_H, STRIP_CONTENT_H, STRIP_H
    global COLUMN_CONTENT_W
    CARD_W, CARD_H = card_dims(card_size_name())
    CARD_W, CARD_H = fit_to_layout(CARD_W, CARD_H)
    THUMB_BOX_H = CARD_H - 2 * CARD_PAD - DATE_H - META_H - 6
    STRIP_CONTENT_H = HEADER_H + 2 * MARGIN + CARD_H + 18 + HINT_H
    STRIP_H = STRIP_CONTENT_H + TITLE_H
    # The column's WIDTH hangs off the card exactly as the strip's height
    # does. Left out of here, it kept the width of whatever card size was
    # in force at import — a 190px card in a 312px column.
    COLUMN_CONTENT_W = CARD_W + 2 * MARGIN + 16


def _para(alignment=0, wrap=True):
    p = NSMutableParagraphStyle.alloc().init()
    p.setAlignment_(alignment)
    if not wrap:
        p.setLineBreakMode_(NSLineBreakByTruncatingTail)
    return p


class FilterSegments(NSSegmentedControl):
    """The filter row, which also answers a right-click: deleting a saved
    filter was only possible by emptying the search and pressing a chord."""

    def rightMouseDown_(self, event):
        picker = getattr(self, "picker", None)
        if picker is not None:
            picker.filterContextMenu_view_(event, self)


class FilterPopup(NSPopUpButton):
    """The same right-click for the column layout's filter popup."""

    def rightMouseDown_(self, event):
        picker = getattr(self, "picker", None)
        if picker is not None:
            picker.filterContextMenu_view_(event, self)


class GridView(NSView):
    """Grid of clipboard cards, newest first or oldest first by preference,
    with mouse and keyboard selection."""

    def initWithFrame_(self, frame):
        self = objc.super(GridView, self).initWithFrame_(frame)
        if self is None:
            return None
        self._items = []
        self._selected = 0
        # Everything currently selected, the cursor included.  A set
        # rather than a range: Cmd-click can leave gaps in it.
        self._selection = {0}
        self._anchor = 0        # where a Shift-click measures from
        self._hover = -1
        self._thumbs = {}                 # item id -> NSImage, drawn lazily
        self.single_row = False           # strip layout: one scrolling row
        self.single_col = False           # column layout: one scrolling column
        self.delegate = None
        self._tracking = None
        self._press = None      # (index, point, activate) between down and up
        self._drag = None       # {"src", "pos", "point", "offset"} while dragging
        self._auto = None       # the edge-scroll timer
        return self

    # -- geometry ---------------------------------------------------------

    def isFlipped(self):
        return True

    def acceptsFirstResponder(self):
        return True

    def acceptsFirstMouse_(self, event):
        # After a pick the picker hands focus back to the app you came from,
        # so the next click arrives while Stache is inactive.  Without this
        # that click only reactivates the app and never reaches a card,
        # which left the selection pointing at something else.
        return True

    def columns(self):
        if self.single_col:
            return 1
        if self.single_row:
            return max(1, len(self._items))
        usable = self.bounds().size.width - 2 * MARGIN + GAP
        return max(1, int(usable // (CARD_W + GAP)))

    def cardRect_(self, index):
        cols = self.columns()
        row, col = divmod(index, cols)
        return NSMakeRect(MARGIN + col * (CARD_W + GAP),
                          MARGIN + row * (CARD_H + GAP), CARD_W, CARD_H)

    def indexAt_(self, point):
        for i in range(len(self._items)):
            r = self.cardRect_(i)
            if (r.origin.x <= point.x <= r.origin.x + r.size.width and
                    r.origin.y <= point.y <= r.origin.y + r.size.height):
                return i
        return -1

    def contentHeight(self):
        if self.single_row:
            return MARGIN * 2 + CARD_H
        if self.single_col:
            count = len(self._items)
            if not count:
                return 200
            return MARGIN * 2 + count * CARD_H + (count - 1) * GAP
        if not self._items:
            return 200
        rows = (len(self._items) + self.columns() - 1) // self.columns()
        return MARGIN * 2 + rows * CARD_H + (rows - 1) * GAP

    def contentWidth(self):
        if self.single_col:
            return MARGIN * 2 + CARD_W
        count = len(self._items)
        if not count:
            return 200
        return MARGIN * 2 + count * CARD_W + (count - 1) * GAP

    def relayout(self):
        clip = self.superview()
        bounds = clip.bounds().size if clip else self.bounds().size
        if self.single_row:
            # The row grows sideways and fills the strip vertically, so the
            # scroll view scrolls horizontally and never vertically.
            self.setFrameSize_(NSMakeSize(
                max(self.contentWidth(), bounds.width), bounds.height))
        elif self.single_col:
            # The mirror: one card wide, growing downwards.
            self.setFrameSize_(NSMakeSize(
                bounds.width, max(self.contentHeight(), bounds.height)))
        else:
            self.setFrameSize_(NSMakeSize(bounds.width, self.contentHeight()))
        self.setNeedsDisplay_(True)

    def setFrameSize_(self, size):
        objc.super(GridView, self).setFrameSize_(size)
        self.updateTrackingAreas()

    def updateTrackingAreas(self):
        if self._tracking is not None:
            self.removeTrackingArea_(self._tracking)
        self._tracking = NSTrackingArea.alloc().\
            initWithRect_options_owner_userInfo_(
                self.bounds(),
                NSTrackingMouseEnteredAndExited | 0x02 |   # MouseMoved
                NSTrackingActiveInKeyWindow,
                self, None)
        self.addTrackingArea_(self._tracking)

    # -- content ----------------------------------------------------------

    def setItems_(self, items):
        """Replace the list, keeping the selection on the same clipping.

        Resetting to index 0 looked harmless until the picker started
        staying open: every rebuild moved the selection to the first card —
        which is whatever is pinned, since pinned sorts first — so ⌫ after a
        pick asked about the pinned clipping rather than the one under the
        pointer.
        """
        previous = self.selectedItem()
        previous_id = previous.id if previous is not None else None
        self._items = list(items)
        self._thumbs = {}
        index = len(self._items) - 1 if pref(DEF_OLDEST_FIRST) else 0
        if previous_id is not None:
            # Gone from this list — unpinned out of the Pinned filter,
            # searched away, deleted.  Select NOTHING rather than falling
            # back to card 0: the old behaviour moved the selection onto a
            # different clipping without saying so, and the very next ⌫ then
            # deleted something nobody had chosen.
            index = -1
            for i, item in enumerate(self._items):
                if item.id == previous_id:
                    index = i
                    break
        self._selected = index if self._items else -1
        # A rebuild collapses a multiple selection back to the cursor. The
        # list it was made against no longer exists — after a delete the
        # indices mean different clippings — and silently carrying it over
        # would put a later delete on the wrong cards.
        self._selection = ({self._selected}
                           if self._items and self._selected >= 0 else set())
        self._anchor = max(0, self._selected)
        self.relayout()

    def selectNewest(self):
        """Put the selection on the newest clipping and bring it into view.

        Newest-first that is card 0 and the view already opens there; in
        reading order it is the LAST card, at the far end of the strip, so
        opening on the oldest clipping would hide the one wanted most."""
        if not self._items:
            return
        self._selectOnly_(len(self._items) - 1 if pref(DEF_OLDEST_FIRST)
                          else 0)
        self.scrollSelectionIntoView()
        self.setNeedsDisplay_(True)

    def scrollSelectionIntoView(self):
        """Keep the selected card where it can be seen.

        Unpinning re-sorts the list, so the card moves — often a long way
        along a wide strip.  The selection followed it correctly and the eye
        did not."""
        if 0 <= self._selected < len(self._items):
            self.scrollRectToVisible_(_outset(self.cardRect_(self._selected),
                                              GAP))

    def items(self):
        return self._items

    def selectedItem(self):
        if 0 <= self._selected < len(self._items):
            return self._items[self._selected]
        return None

    def selectedItems(self):
        """Every selected clipping, in the order they appear."""
        return [self._items[i] for i in sorted(self._selection)
                if 0 <= i < len(self._items)]

    def _selectOnly_(self, index):
        self._selected = index
        self._anchor = index
        self._selection = {index}

    def _thumbFor_(self, item):
        """The thumbnail, rebuilt from the full-resolution PNG if the one on
        disk is too small for the card it now has to fill.

        Card size is a setting, so a thumbnail made for a small card would
        otherwise be stretched across a large one.  The blobs are always
        full resolution, so this costs one redraw per clipping, once.
        """
        if item.id in self._thumbs:
            return self._thumbs[item.id]
        wanted = (CARD_W - 2 * CARD_PAD) * 2
        img = None
        if item.thumb_path and os.path.exists(item.thumb_path):
            img = NSImage.alloc().initWithContentsOfFile_(item.thumb_path)
            if img is not None and _pixel_width(img) < wanted:
                img = None
        if img is None and item.blob_path and os.path.exists(item.blob_path):
            name = make_thumbnail(item.blob_path, item.blob)
            if name:
                item.thumb = name
                if self.delegate is not None:
                    self.delegate.thumbnailRebuilt_name_(item, name)
                img = NSImage.alloc().initWithContentsOfFile_(
                    os.path.join(THUMB_DIR, name))
            else:
                img = NSImage.alloc().initWithContentsOfFile_(item.blob_path)
        self._thumbs[item.id] = img
        return img

    # -- drawing ----------------------------------------------------------

    def drawRect_(self, dirty):
        bg_color().setFill()
        NSBezierPath.fillRect_(dirty)
        if not self._items:
            self._drawEmpty_(dirty)
            return
        if self._drag is not None and self._drag["gap"]:
            self._drawWithGap()
            return
        for i in range(len(self._items)):
            r = self.cardRect_(i)
            if (r.origin.y + r.size.height < dirty.origin.y or
                    r.origin.y > dirty.origin.y + dirty.size.height or
                    r.origin.x + r.size.width < dirty.origin.x or
                    r.origin.x > dirty.origin.x + dirty.size.width):
                continue
            self._drawCard_index_(r, i)
        if self._drag is not None:
            self._drawDragOverlay()

    @objc.python_method
    def _drawWithGap(self):
        drag = self._drag
        _targets, hole = self._dragTargets()
        for i, it in enumerate(self._items):
            if i == drag["src"]:
                continue
            r = drag["rects"].get(it.id, self.cardRect_(i))
            self._drawCard_index_(r, i)
        # The space left open: an outline where the card will land.
        NSColor.controlAccentColor().colorWithAlphaComponent_(0.18).setFill()
        outline = NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(
            hole, 8, 8)
        outline.fill()
        NSColor.controlAccentColor().setStroke()
        outline.setLineWidth_(1.5)
        outline.stroke()
        self._drawGhost()

    @objc.python_method
    def _drawDragOverlay(self):
        drag = self._drag
        src, pos, point = drag["src"], drag["pos"], drag["point"]
        n = len(self._items)
        # The place it will land: a bar in the gap before card `pos`, or
        # after the last card.
        if pos < n:
            r = self.cardRect_(pos)
            before = True
        else:
            r = self.cardRect_(n - 1)
            before = False
        NSColor.controlAccentColor().setFill()
        if self.single_col:
            y = (r.origin.y - GAP / 2.0 if before
                 else r.origin.y + r.size.height + GAP / 2.0)
            bar = NSMakeRect(r.origin.x, y - 1.5, r.size.width, 3)
        else:
            x = (r.origin.x - GAP / 2.0 if before
                 else r.origin.x + r.size.width + GAP / 2.0)
            bar = NSMakeRect(x - 1.5, r.origin.y, 3, r.size.height)
        NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(
            bar, 1.5, 1.5).fill()
        self._drawGhost()

    @objc.python_method
    def _drawGhost(self):
        drag = self._drag
        src, point = drag["src"], drag["point"]
        # The card itself, following the pointer.
        ox, oy = drag["offset"]
        ghost = NSMakeRect(point.x - ox, point.y - oy, CARD_W, CARD_H)
        NSGraphicsContext.saveGraphicsState()
        shadow = NSShadow.alloc().init()
        shadow.setShadowBlurRadius_(10)
        shadow.setShadowOffset_(NSMakeSize(0, -3))
        shadow.setShadowColor_(NSColor.blackColor().colorWithAlphaComponent_(0.4))
        shadow.set()
        self._drawCard_index_(ghost, src)
        NSGraphicsContext.restoreGraphicsState()

    def _drawEmpty_(self, dirty):
        text = "Nothing here yet.\nCopy something and it will show up."
        if self.delegate is not None and self.delegate.hasQuery():
            text = "No matches."
        attrs = {
            NSFontAttributeName: NSFont.systemFontOfSize_(13),
            NSForegroundColorAttributeName: NSColor.secondaryLabelColor(),
            NSParagraphStyleAttributeName: _para(alignment=2),
        }
        box = NSMakeRect(0, 60, self.bounds().size.width, 60)
        NSAttributedString.alloc().initWithString_attributes_(
            text, attrs).drawInRect_(box)

    def _drawCard_index_(self, rect, index):
        item = self._items[index]
        selected = (index in self._selection)
        hovered = (index == self._hover)

        body = NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(
            rect, 8, 8)
        NSColor.textBackgroundColor().setFill()
        body.fill()
        if selected:
            NSColor.controlAccentColor().colorWithAlphaComponent_(0.15).setFill()
            body.fill()
        elif hovered:
            NSColor.labelColor().colorWithAlphaComponent_(0.05).setFill()
            body.fill()
        if selected:
            NSColor.controlAccentColor().setStroke()
            body.setLineWidth_(2.0)
        else:
            NSColor.separatorColor().setStroke()
            body.setLineWidth_(1.0)
        body.stroke()

        text_w = CARD_W - 2 * CARD_PAD - 4
        stamp = NSMakeRect(rect.origin.x + CARD_PAD + 2,
                           rect.origin.y + CARD_PAD - 1, text_w, DATE_H)
        title = ("📌 " if item.pinned else "") + item.when()
        if getattr(item, "edited", 0):
            title += "  · edited"
        drawn = NSAttributedString.alloc().initWithString_attributes_(title, {
            NSFontAttributeName: NSFont.systemFontOfSize_(11.5),
            NSForegroundColorAttributeName: NSColor.labelColor(),
            NSParagraphStyleAttributeName: _para(wrap=False),
        })
        drawn.drawInRect_(stamp)
        # The recall, if there has been one, follows the capture time in the
        # dimmer colour — two facts, plainly separated.
        recalled = item.used_label()
        if recalled:
            used_x = stamp.origin.x + drawn.size().width + 7
            room = rect.origin.x + CARD_W - CARD_PAD - used_x
            if room > 40:
                NSAttributedString.alloc().initWithString_attributes_(
                    recalled, {
                        NSFontAttributeName: NSFont.systemFontOfSize_(10),
                        NSForegroundColorAttributeName:
                            NSColor.tertiaryLabelColor(),
                        NSParagraphStyleAttributeName: _para(wrap=False),
                    }).drawInRect_(NSMakeRect(used_x, stamp.origin.y + 1,
                                              room, DATE_H))

        inner = NSMakeRect(rect.origin.x + CARD_PAD,
                           rect.origin.y + CARD_PAD + DATE_H + 3,
                           CARD_W - 2 * CARD_PAD, THUMB_BOX_H)
        if item.label:
            # The label sits on its own dim line under the date; the
            # clipping's own area gives up that much height.
            NSAttributedString.alloc().initWithString_attributes_(
                item.label, {
                    NSFontAttributeName: NSFont.systemFontOfSize_(10),
                    NSForegroundColorAttributeName:
                        NSColor.secondaryLabelColor(),
                    NSParagraphStyleAttributeName: _para(wrap=False),
                }).drawInRect_(NSMakeRect(stamp.origin.x, inner.origin.y - 2,
                                          text_w, LABEL_H))
            inner.origin.y += LABEL_H
            inner.size.height -= LABEL_H
        if item.kind == "image":
            self._drawThumb_item_(inner, item)
        else:
            self._drawText_item_(inner, item)

        meta = NSMakeRect(rect.origin.x + CARD_PAD + 2,
                          rect.origin.y + CARD_H - CARD_PAD - META_H,
                          text_w, META_H)
        # A clipping close to the age limit says so, in red, on the right of
        # the line that already carries where it came from.
        # The source application's icon sits at the bottom right of the
        # card, on the same line as where it came from.  The text gives up
        # the room first so it can never run underneath.
        icon = (None if card_size_name() in NO_SOURCE_ICON
                else app_icon(item.app))
        if icon is not None:
            spot = NSMakeRect(rect.origin.x + CARD_W - CARD_PAD - SOURCE_ICON,
                              rect.origin.y + CARD_H - CARD_PAD - META_H + 1,
                              SOURCE_ICON, SOURCE_ICON)
            icon.drawInRect_fromRect_operation_fraction_respectFlipped_hints_(
                spot, NSZeroRect, NSCompositingOperationSourceOver, 1.0,
                True, None)
            meta.size.width -= SOURCE_ICON + 6

        warning = item.expiry_label(pref(DEF_MAX_DAYS))
        if warning:
            drawn_warning = NSAttributedString.alloc().\
                initWithString_attributes_(warning, {
                    NSFontAttributeName: NSFont.boldSystemFontOfSize_(10),
                    NSForegroundColorAttributeName: NSColor.systemRedColor(),
                    NSParagraphStyleAttributeName: _para(alignment=1),
                })
            drawn_warning.drawInRect_(meta)
            meta.size.width -= drawn_warning.size().width + 8
        NSAttributedString.alloc().initWithString_attributes_(item.detail(), {
            NSFontAttributeName: NSFont.systemFontOfSize_(10),
            NSForegroundColorAttributeName: NSColor.secondaryLabelColor(),
            NSParagraphStyleAttributeName: _para(wrap=False),
        }).drawInRect_(meta)

    def _drawThumb_item_(self, box, item):
        NSColor.windowBackgroundColor().setFill()
        NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(
            box, 4, 4).fill()
        img = self._thumbFor_(item)
        if img is None:
            return
        size = img.size()
        if size.width <= 0 or size.height <= 0:
            return
        scale = min(box.size.width / size.width,
                    box.size.height / size.height, 1.0)
        w, h = size.width * scale, size.height * scale
        dest = NSMakeRect(box.origin.x + (box.size.width - w) / 2.0,
                          box.origin.y + (box.size.height - h) / 2.0, w, h)
        img.drawInRect_fromRect_operation_fraction_respectFlipped_hints_(
            dest, NSZeroRect, NSCompositingOperationSourceOver, 1.0, True, None)

    def _drawText_item_(self, box, item):
        text = (item.body or item.preview or "")[:600]
        NSAttributedString.alloc().initWithString_attributes_(text, {
            NSFontAttributeName: NSFont.systemFontOfSize_(11),
            NSForegroundColorAttributeName: NSColor.labelColor(),
            NSParagraphStyleAttributeName: _para(),
        }).drawInRect_(box)

    # -- mouse ------------------------------------------------------------

    def mouseMoved_(self, event):
        point = self.convertPoint_fromView_(event.locationInWindow(), None)
        index = self.indexAt_(point)
        if index != self._hover:
            self._hover = index
            self.setNeedsDisplay_(True)

    def mouseExited_(self, event):
        self._hover = -1
        self.setNeedsDisplay_(True)

    def mouseDown_(self, event):
        point = self.convertPoint_fromView_(event.locationInWindow(), None)
        index = self.indexAt_(point)
        if index < 0:
            return
        flags = event.modifierFlags()
        # Shift extends from the anchor, Cmd adds or removes one. Neither
        # copies: building a selection is not choosing from it, and putting
        # each card on the pasteboard as it was added would be useless.
        if flags & NSEventModifierFlagShift:
            low, high = sorted((self._anchor, index))
            self._selection = set(range(low, high + 1))
            self._selected = index
            self.setNeedsDisplay_(True)
            return
        if flags & NSEventModifierFlagCommand:
            if index in self._selection and len(self._selection) > 1:
                self._selection.discard(index)
            else:
                self._selection.add(index)
            self._selected = index
            self._anchor = index
            self.setNeedsDisplay_(True)
            return
        self._selectOnly_(index)
        self.setNeedsDisplay_(True)
        # A single click is the whole point of a picker: choose the item
        # and get out of the way.  Option-click selects without choosing,
        # for looking through the history without disturbing the
        # pasteboard.  The choice is made when the button comes UP, so that
        # a press that turns into a drag moves the card instead.
        activate = (self.delegate is not None
                    and not (flags & NSEventModifierFlagOption))
        self._press = (index, point, activate)

    # -- dragging a card to a new place ------------------------------------

    DRAG_SLOP = 5

    @objc.python_method
    def _dropPosition_(self, point):
        """Where a dragged card would be inserted, 0..len, in the list as it
        stands now: the nearest card's near or far side, by reading order."""
        n = len(self._items)
        if n == 0:
            return 0
        best, best_d = 0, None
        for i in range(n):
            r = self.cardRect_(i)
            cx = r.origin.x + r.size.width / 2.0
            cy = r.origin.y + r.size.height / 2.0
            d = (point.x - cx) ** 2 + (point.y - cy) ** 2
            if best_d is None or d < best_d:
                best, best_d = i, d
        r = self.cardRect_(best)
        if self.single_col:
            after = point.y > r.origin.y + r.size.height / 2.0
        else:
            after = point.x > r.origin.x + r.size.width / 2.0
        return best + (1 if after else 0)

    def mouseDragged_(self, event):
        if self._press is None:
            return
        point = self.convertPoint_fromView_(event.locationInWindow(), None)
        index, start, _activate = self._press
        if self._drag is None:
            if (abs(point.x - start.x) < self.DRAG_SLOP and
                    abs(point.y - start.y) < self.DRAG_SLOP):
                return
            if len(self._items) < 2:
                return
            r = self.cardRect_(index)
            self._drag = {"src": index, "point": point,
                          "pos": self._dropPosition_(point),
                          "offset": (start.x - r.origin.x,
                                     start.y - r.origin.y),
                          "moved": time.time(), "gap": False,
                          "rects": {it.id: self.cardRect_(i)
                                    for i, it in enumerate(self._items)}}
            # Held at an edge, the list keeps scrolling under the card until
            # the button is released, with or without further mouse movement.
            self._auto = NSTimer.timerWithTimeInterval_target_selector_userInfo_repeats_(
                0.03, self, "autoscrollTick:", None, True)
            NSRunLoop.currentRunLoop().addTimer_forMode_(
                self._auto, NSRunLoopCommonModes)
        self._noteDragPoint_(point)
        self.setNeedsDisplay_(True)

    @objc.python_method
    def _noteDragPoint_(self, point):
        drag = self._drag
        old = drag["point"]
        if abs(point.x - old.x) > 2 or abs(point.y - old.y) > 2:
            drag["moved"] = time.time()
        drag["point"] = point
        drag["pos"] = self._dropPosition_(point)

    @objc.python_method
    def _dragTargets(self):
        """Where each other card goes while a gap is open: the cards close
        up over the one lifted out, and part at the drop position."""
        drag = self._drag
        src, pos = drag["src"], drag["pos"]
        final = pos - 1 if pos > src else pos
        targets = {}
        k = 0
        for i, it in enumerate(self._items):
            if i == src:
                continue
            slot = k if k < final else k + 1
            targets[it.id] = self.cardRect_(slot)
            k += 1
        return targets, self.cardRect_(final)

    def autoscrollTick_(self, timer):
        if self._drag is None or self.window() is None:
            return
        loc = self.window().mouseLocationOutsideOfEventStream()
        point = self.convertPoint_fromView_(loc, None)
        vis = self.visibleRect()
        edge, top_speed = 48.0, 26.0
        dx = dy = 0.0
        if self.single_row or (not self.single_col and
                               self.bounds().size.width > vis.size.width + 1):
            if point.x < vis.origin.x + edge:
                dx = -top_speed * min(1.0, (vis.origin.x + edge - point.x) / edge)
            elif point.x > vis.origin.x + vis.size.width - edge:
                dx = top_speed * min(1.0, (point.x - (vis.origin.x + vis.size.width - edge)) / edge)
        if not self.single_row:
            if point.y < vis.origin.y + edge:
                dy = -top_speed * min(1.0, (vis.origin.y + edge - point.y) / edge)
            elif point.y > vis.origin.y + vis.size.height - edge:
                dy = top_speed * min(1.0, (point.y - (vis.origin.y + vis.size.height - edge)) / edge)
        if dx or dy:
            x = max(0.0, min(self.bounds().size.width - vis.size.width,
                             vis.origin.x + dx))
            y = max(0.0, min(self.bounds().size.height - vis.size.height,
                             vis.origin.y + dy))
            self.scrollPoint_(NSMakePoint(x, y))
        self._noteDragPoint_(point)
        # Paused over a spot: the cards slide apart to leave a space, as the
        # Dock does, and the space follows from then on.
        if not self._drag["gap"] and time.time() - self._drag["moved"] > 0.3:
            self._drag["gap"] = True
        if self._drag["gap"]:
            targets, _hole = self._dragTargets()
            rects = self._drag["rects"]
            for item_id, goal in targets.items():
                cur = rects.get(item_id, goal)
                rects[item_id] = NSMakeRect(
                    cur.origin.x + (goal.origin.x - cur.origin.x) * 0.4,
                    cur.origin.y + (goal.origin.y - cur.origin.y) * 0.4,
                    CARD_W, CARD_H)
        self.setNeedsDisplay_(True)

    def mouseUp_(self, event):
        press, drag = self._press, self._drag
        self._press, self._drag = None, None
        if self._auto is not None:
            self._auto.invalidate()
            self._auto = None
        self.setNeedsDisplay_(True)
        if press is None:
            return
        index, _start, activate = press
        if drag is not None:
            src, pos = drag["src"], drag["pos"]
            final = pos - 1 if pos > src else pos
            if final != src and self.delegate is not None:
                self.delegate.gridDidMove_to_(self._items[src], final)
            return
        if activate and 0 <= index < len(self._items):
            self.delegate.gridDidActivate_(self._items[index])

    def rightMouseDown_(self, event):
        point = self.convertPoint_fromView_(event.locationInWindow(), None)
        index = self.indexAt_(point)
        if index < 0 or self.delegate is None:
            return
        # A right-click inside an existing multiple selection acts on all of
        # it; anywhere else it selects the one card first.
        if index not in self._selection:
            self._selectOnly_(index)
        self.setNeedsDisplay_(True)
        # Share… shows a popover, which needs a rect to point at. By the time
        # the menu item fires the mouse has moved, so the card is recorded now.
        self.delegate._menu_rect = self.cardRect_(index)
        self.delegate._menu_view = self
        menu = self.delegate.menuForItem_(self._items[index])
        NSMenu.popUpContextMenu_withEvent_forView_(menu, event, self)

    # -- keyboard ---------------------------------------------------------

    def moveSelectionBy_(self, delta):
        if not self._items:
            return
        self._selectOnly_(max(0, min(len(self._items) - 1,
                                     self._selected + delta)))
        self.scrollRectToVisible_(
            _outset(self.cardRect_(self._selected), GAP))
        self.setNeedsDisplay_(True)

    def keyDown_(self, event):
        code = event.keyCode()
        cols = self.columns()
        if code == 123:                                    # left
            self.moveSelectionBy_(-1)
        elif code == 124:                                  # right
            self.moveSelectionBy_(1)
        elif code == 126:                                  # up
            self.moveSelectionBy_(
                -1 if (self.single_row or self.single_col) else -cols)
        elif code == 125:                                  # down
            self.moveSelectionBy_(
                1 if (self.single_row or self.single_col) else cols)
        elif code == 115:                                  # home
            self.moveSelectionBy_(-len(self._items))
        elif code == 119:                                  # end
            self.moveSelectionBy_(len(self._items))
        elif code in (36, 76):                             # return / enter
            item = self.selectedItem()
            if item is not None and self.delegate is not None:
                self.delegate.gridDidActivate_(item)
        elif code in (51, 117):                            # delete
            chosen = self.selectedItems()
            if chosen and self.delegate is not None:
                self.delegate.gridDidDelete_(chosen)
        elif code == 49:                                   # space: Quick Look
            self.toggleQuickLook()
        elif (event.modifierFlags() & NSEventModifierFlagCommand and
              (event.charactersIgnoringModifiers() or "") in ("/", "?")):
            if self.delegate is not None:
                self.delegate.gridDidAskForHelp()
        elif (event.modifierFlags() & NSEventModifierFlagCommand and
              (event.charactersIgnoringModifiers() or "") == "0"):
            if self.delegate is not None:
                self.delegate.gridDidAskToReset()
        elif (event.modifierFlags() & NSEventModifierFlagCommand and
              (event.charactersIgnoringModifiers() or "").lower() == "f"):
            if self.delegate is not None:
                self.delegate.gridDidAskToSaveFilter()
        elif (event.modifierFlags() & NSEventModifierFlagCommand and
              (event.charactersIgnoringModifiers() or "").lower() == "n"):
            if self.delegate is not None:
                self.delegate.gridDidAskForNewNote()
        elif (event.modifierFlags() & NSEventModifierFlagCommand and
              (event.charactersIgnoringModifiers() or "").lower() == "h"):
            chosen = self.selectedItems()
            if chosen and self.delegate is not None:
                self.delegate.gridDidAskToHide_(chosen)
        elif self.delegate is not None and _is_typing(event):
            self.delegate.gridDidType_(event)
        else:
            objc.super(GridView, self).keyDown_(event)

    # -- Quick Look --------------------------------------------------------

    def toggleQuickLook(self):
        """Show or hide Quick Look, without the picker dismissing itself.

        Quick Look takes key, and the picker hides when it loses key — that
        is what makes clicking away close it. So the picker is told to hold
        its ground first, the same as for Preferences and the help.

        The app is activated BEFORE the panel is ordered front. Without
        that, an accessory app's Quick Look panel comes up without key, and
        it has to be clicked before Space or Esc will close it again.
        """
        if not self._items:
            return
        panel = QLPreviewPanel.sharedPreviewPanel()
        if panel.isVisible():
            panel.orderOut_(None)
            return
        if self.delegate is not None:
            self.delegate.holdOpen()
        NSApp.activateIgnoringOtherApps_(True)
        panel.makeKeyAndOrderFront_(None)

    def acceptsPreviewPanelControl_(self, panel):
        return True

    def beginPreviewPanelControl_(self, panel):
        panel.setDelegate_(self)
        panel.setDataSource_(self)

    def endPreviewPanelControl_(self, panel):
        # Quick Look has given the keyboard back; the picker may dismiss on
        # click-away again.
        if self.delegate is not None:
            self.delegate.releaseHold()

    def numberOfPreviewItemsInPreviewPanel_(self, panel):
        """ONE — whichever clipping is selected.

        Handing Quick Look the whole list was a mistake with a cost: the
        panel asks its data source repeatedly, and preparing a text clipping
        WRITES a file, so every query rewrote every text file in the
        history. Previewing only the selection is both what Finder does and
        the only work worth doing.
        """
        return 1 if self.selectedItem() is not None else 0

    def previewPanel_previewItemAtIndex_(self, panel, index):
        item = self.selectedItem()
        if item is None:
            return None
        path = openable_path(item)
        return NSURL.fileURLWithPath_(path) if path else None

    def previewPanel_handleEvent_(self, panel, event):
        """Arrow keys go back to the grid, and Quick Look follows the
        selection — the same way it does in the Finder."""
        if event.type() == 10 and event.keyCode() in (123, 124, 125, 126):
            self.keyDown_(event)
            QLPreviewPanel.sharedPreviewPanel().reloadData()
            return True
        return False

    def cancelOperation_(self, sender):                    # Esc
        if self.delegate is not None:
            self.delegate.gridDidCancel()


def _pixel_width(image):
    """An NSImage's size() is in points; the pixels are on its reps."""
    return max([int(r.pixelsWide()) for r in image.representations()] or [0])


def _is_typing(event):
    """True for a plain printable keystroke, which belongs in the search
    field.  Anything with a command or control modifier is a shortcut."""
    if event.modifierFlags() & (NSEventModifierFlagCommand |
                                NSEventModifierFlagControl):
        return False
    chars = event.charactersIgnoringModifiers() or ""
    return bool(chars) and chars[0].isprintable()


def _outset(rect, by):
    return NSMakeRect(rect.origin.x - by, rect.origin.y - by,
                      rect.size.width + 2 * by, rect.size.height + 2 * by)


# ---------------------------------------------------------------------------
# The picker panel
# ---------------------------------------------------------------------------

PANEL_W, PANEL_H = 820, 620               # grid layout
HEADER_H = 44
# Strip layout: one row of cards, the header above it, and room for the
# horizontal scroller underneath.
# STRIP_CONTENT_H is what the cards and header need; STRIP_H is the WINDOW,
# which is that plus the title bar.  Conflating the two cost 24pt off the
# bottom of every card until 1.3.0.  TITLE_H is only a starting guess — the
# panel's real chrome is measured once it exists.
HINT_H = 22                               # the key-hints bar under the cards
COLUMN_HEADER_H = 98                      # name, search, then filter
STRIP_CONTENT_H = HEADER_H + 2 * MARGIN + CARD_H + 18 + HINT_H
TITLE_H = 24
STRIP_H = STRIP_CONTENT_H + TITLE_H
STRIP_EDGE = 8                            # gap from the screen edge and Dock
# Space around the tiles in the Dock's own rounded bar. Apple publishes no
# API for the Dock's height, and its window is reported as the whole screen,
# so the reserve is computed from the tile size the user has chosen.
DOCK_CHROME = 24


def dock_reserve(dock):
    """How much of a screen the Dock will cover, as (left, bottom, right).

    Only needed when the Dock is HIDDEN: visibleFrame already excludes a Dock
    that is on screen, but with autohide on it runs to the very edge of the
    display and a window placed there is covered the moment the Dock slides
    up.  Magnification counts, because the pointer is over the Dock precisely
    when it is reaching for something sitting just above it.

    Apple publishes no API for the Dock's size, and the Dock's own window is
    reported as the whole screen, so com.apple.dock's own settings are the
    only source.
    """
    if not dock or not dock.get("autohide"):
        return (0.0, 0.0, 0.0)
    tile = float(dock.get("tilesize") or 48)
    if dock.get("magnification"):
        tile = max(tile, float(dock.get("largesize") or tile))
    depth = tile + DOCK_CHROME
    orientation = str(dock.get("orientation") or "bottom")
    if orientation == "left":
        return (depth, 0.0, 0.0)
    if orientation == "right":
        return (0.0, 0.0, depth)
    return (0.0, depth, 0.0)


def strip_frame(visible, reserve, percent, height=None):
    """Where the strip sits: clear of the Dock on whichever edge it occupies,
    along the bottom of the screen, `percent` of the usable width.

    `height` is the WINDOW height, title bar included.  It defaults to the
    current STRIP_H so the geometry can be tested without a panel.
    """
    left, bottom, right = reserve
    usable = visible.size.width - left - right
    percent = max(20, min(100, int(percent)))
    width = max(CARD_W + 2 * MARGIN + 40, usable * percent / 100.0)
    width = min(width, usable - 2 * STRIP_EDGE)
    return NSMakeRect(visible.origin.x + left + STRIP_EDGE,
                      visible.origin.y + bottom + STRIP_EDGE,
                      width, STRIP_H if height is None else height)


COLUMN_CONTENT_W = CARD_W + 2 * MARGIN + 16   # one card, plus the scroller


def column_frame(visible, reserve, percent, width=None):
    """Where the vertical strip sits: down the LEFT edge, hanging from the
    TOP of the screen, `percent` of the usable height.

    The mirror of strip_frame. There the height is dictated by the card and
    the width is yours; here the WIDTH is dictated by the card and the
    height is yours.

    Anchored at the top since 2.0.3. It used to stand on the Dock and grow
    upwards, so the first card — the newest clipping, the one wanted most of
    the time — sat at a different height every time the column was resized
    or the history grew. Hanging it from the top puts the newest clipping in
    the same place always, and lets the far end stop short of the Dock
    instead of the near end.

    At 100% the two anchors give the same rectangle; below that the
    difference is the whole point.
    """
    left, bottom, right = reserve
    usable = visible.size.height - bottom
    percent = max(20, min(100, int(percent)))
    height = max(CARD_H + 120, usable * percent / 100.0)
    height = min(height, usable - 2 * STRIP_EDGE)
    top = visible.origin.y + visible.size.height - STRIP_EDGE
    return NSMakeRect(visible.origin.x + left + STRIP_EDGE,
                      top - height,
                      COLUMN_CONTENT_W if width is None else width,
                      height)


class HeaderView(NSView):
    """The strip holding the search field and the filter, drawn rather than
    left transparent so it reads as one bar and carries a divider.

    It also owns re-laying its contents out: the filters are sized to labels
    that change with the counts, so the positions cannot be expressed as
    autoresizing masks.
    """

    controller = None

    def setFrameSize_(self, size):
        objc.super(HeaderView, self).setFrameSize_(size)
        if self.controller is not None:
            self.controller._layoutHeader()

    def drawRect_(self, dirty):
        bg_color().setFill()
        NSBezierPath.fillRect_(self.bounds())
        NSColor.separatorColor().setFill()
        NSBezierPath.fillRect_(NSMakeRect(0, 0, self.bounds().size.width, 1))


# The filters, in the order they appear. "All" stays: without it the
# only way back to the whole list is to deselect a filter, and a segmented
# control in select-one mode will not deselect.
FILTER_KINDS = (("[ ALL ]", None), ("Pinned", "pinned"), ("Notes", "note"),
                ("Images", "image"), ("Text", "text"), ("URL", "url"),
                ("Hidden", "hidden"))

def filters_fit(width, filters):
    """Would these filters fit the header at this width?

    Counting them was the wrong test. It was written when there were five
    built-ins and a limit of seven, so the FIRST saved filter tipped a strip
    two thousand points wide into the popup — plenty of room, no filters. What
    matters is the room, so that is what is measured.

    Each label is allowed for at its longest: the count beside it is not
    known until the clippings are read, and a filter that fits empty and not
    at "(128)" would be worse than one that never appeared.
    """
    room = width - (12 + 90 + 12 + 34 + SEARCH_W + 12)
    need = sum(20 + 7.2 * (len(label) + 5) for label, _kind in filters)
    return need <= room


def saved_filters():
    """The searches the user has promoted to filters, oldest first.

    Kept in preferences rather than the database: a filter is a question
    about the clippings, not one of them, and storing it here means no
    schema change and nothing to migrate.
    """
    try:
        raw = json.loads(pref(DEF_FILTERS) or "[]")
    except (ValueError, TypeError):
        return []
    out = []
    for entry in raw:
        if not (isinstance(entry, dict) and entry.get("name")):
            continue
        if isinstance(entry.get("ids"), list):
            out.append((str(entry["name"]),
                        ("ids", tuple(int(i) for i in entry["ids"]))))
        elif entry.get("query"):
            # Saved by a version before 2.14.1: still a live search.
            out.append((str(entry["name"]), ("search", str(entry["query"]))))
    return out


def set_saved_filters(pairs):
    """Store (name, kind) pairs, kind being ("ids", ids) or ("search", q)."""
    entries = []
    for name, kind in pairs:
        if kind[0] == "ids":
            entries.append({"name": name, "ids": list(kind[1])})
        else:
            entries.append({"name": name, "query": kind[1]})
    set_pref(DEF_FILTERS, json.dumps(entries))


def filter_list():
    """Every filter the picker should show: the built-ins, then the saved ones.

    Same shape throughout — (label, kind) — so nothing downstream needs to
    know which of the two it is holding.
    """
    return list(FILTER_KINDS) + list(saved_filters())
HELP_W = 48        # wide enough for the word "Help"
SEARCH_W = 220                            # the search field, pinned right
SEARCH_MIN = 110                          # narrowest search worth showing
FILTER_X = 190                            # where the filters start, when there
                                          # is room for them there

SOURCE_ICON = 16                          # the source app badge on a card

HINTS = ("click copy", "⌥click select", "⇧click range", "⌘click add",
         "↵ copy", "Space Quick Look", "⌫ delete unless pinned",
         "type to search",
         "⌘0 reset place", "⌘N note", "⌘H hide", "⌘⇧F keep search",
         "⌘/ help", 'click panel Stache icon or the menu bar "S" for help',
         "esc closes")


class HintView(NSView):
    """The keys, along the bottom, the whole time the picker is open.

    A picker whose shortcuts have to be remembered is a picker whose
    shortcuts do not get used.  It is one line, in the secondary colour, so
    it reads as a legend rather than as content.
    """

    def drawRect_(self, dirty):
        bg_color().setFill()
        NSBezierPath.fillRect_(self.bounds())
        NSColor.separatorColor().setFill()
        NSBezierPath.fillRect_(NSMakeRect(0, self.bounds().size.height - 1,
                                          self.bounds().size.width, 1))
        text = "   ·   ".join(HINTS)
        NSAttributedString.alloc().initWithString_attributes_(text, {
            NSFontAttributeName: NSFont.systemFontOfSize_(10.5),
            NSForegroundColorAttributeName: NSColor.secondaryLabelColor(),
            NSParagraphStyleAttributeName: _para(wrap=False),
        }).drawInRect_(NSMakeRect(12, 3, self.bounds().size.width - 24, 14))


class ShareServiceDelegate(NSObject):
    """Anchors a sharing service's sheet and says what became of it.

    NSSharingService needs a source window. Without one the sheet closes the
    instant it opens and the only visible effect is the app losing focus,
    which reads as nothing happening at all.
    """

    def initWithController_label_(self, controller, label):
        self = objc.super(ShareServiceDelegate, self).init()
        if self is None:
            return None
        self._controller = controller
        self._label = label
        return self

    def sharingService_sourceWindowForShareItems_sharingContentScope_(
            self, service, items, scope):
        return self._controller.panel

    # AirDrop is the only service here whose success callback means the
    # clipping actually arrived somewhere. For Mail and the rest it fires when
    # the app ACCEPTS the content and opens its window -- saying "sent" then is
    # a claim about something that has not happened and may never happen. Those
    # keep the "Opened in ..." line already on screen.
    REAL_TRANSFER = ("AirDrop",)

    def sharingService_didShareItems_(self, service, items):
        if self._label in self.REAL_TRANSFER:
            self._controller._announceStatus_("\u2713  Sent by %s" % self._label)

    def sharingService_didFailToShareItems_error_(self, service, items, error):
        # Cancelling arrives here too, as NSUserCancelledError. That is a
        # choice, not a failure, and saying "failed" for it would be wrong.
        if error is not None and error.code() == 3072:
            self._controller._announceStatus_("%s cancelled" % self._label)
        else:
            self._controller._announceStatus_(
                "%s could not send that" % self._label)


def _appsOnThisSpace():
    """Process ids of the apps with a normal window on the current Space,
    frontmost first, not counting Stache itself.

    The on-screen window list covers only the current Space (plus windows
    that are on every Space, which are not at the normal level), and it is
    ordered front to back. Owner and level need no Screen Recording grant.
    """
    info = CGWindowListCopyWindowInfo(
        kCGWindowListOptionOnScreenOnly | kCGWindowListExcludeDesktopElements,
        kCGNullWindowID) or []
    mine = os.getpid()
    pids = []
    for window in info:
        if window.get("kCGWindowLayer") != 0:
            continue
        pid = window.get("kCGWindowOwnerPID")
        if pid and pid != mine and pid not in pids:
            pids.append(pid)
    return pids


class PickerController(NSObject):
    """The window the hotkey raises: search field, filter, grid.

    The panel takes keyboard focus while it is up - that is what makes arrow
    keys and type-to-search work - and hands focus back to the application
    that had it as soon as it closes, so the Cmd-V that follows a pick lands
    in the right place.
    """

    def initWithApp_(self, app):
        self = objc.super(PickerController, self).init()
        if self is None:
            return None
        self.app = app
        self.previous_app = None
        self._menu_item = None
        self._menu_path = None
        self._menu_apps = {}
        self._was_key = False
        self._modal = False
        self._yielding = False
        self._flash = None
        self._build()
        return self

    def layoutMode(self):
        mode = pref(DEF_LAYOUT)
        return mode if mode in ("grid", "strip", "column") else "strip"

    def isStrip(self):
        return self.layoutMode() == "strip"

    def isColumn(self):
        return self.layoutMode() == "column"

    def headerHeight(self):
        # A column is too narrow for one row of status, the filters and a
        # search field without truncating them. It gets two rows.
        return COLUMN_HEADER_H if self.isColumn() else HEADER_H

    def frameKey(self):
        # A frame per arrangement. Sharing one made switching layouts a
        # fight: a column's tall narrow frame is nonsense for a strip.
        if self.isStrip():
            return DEF_STRIP_FRAME
        if self.isColumn():
            return DEF_COLUMN_FRAME
        return DEF_PANEL_FRAME

    def _build(self):
        strip, column = self.isStrip(), self.isColumn()
        if strip:
            frame = NSMakeRect(0, 0, PANEL_W, STRIP_CONTENT_H)
        elif column:
            frame = NSMakeRect(0, 0, COLUMN_CONTENT_W, PANEL_H)
        else:
            frame = NSMakeRect(0, 0, PANEL_W, PANEL_H)
        style = (NSWindowStyleMaskTitled | NSWindowStyleMaskClosable |
                 NSWindowStyleMaskResizable | NSWindowStyleMaskUtilityWindow)
        panel = NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
            frame, style, NSBackingStoreBuffered, False)
        panel.setTitle_("Stache")
        if bg_is_clear():
            # "None": see-through, so the desktop shows between the cards.
            panel.setOpaque_(False)
            panel.setBackgroundColor_(NSColor.clearColor())
            panel.setHasShadow_(False)
        decorate_titlebar(panel, compact=column)
        adapt_titlebar(panel)
        panel.setReleasedWhenClosed_(False)
        panel.setDelegate_(self)
        if strip:
            # min/max are WINDOW sizes, so they need the chrome the panel
            # actually has rather than an assumed title-bar height.
            # The height is DRAGGABLE since 2.23: it sets the card height
            # (see fit_to_layout), between the smallest readable card and
            # the largest, and never past the screen.
            chrome = self._chrome_(panel)
            base = STRIP_CONTENT_H - CARD_H + chrome
            visible = self._activeScreen().visibleFrame()
            top = min(base + CUSTOM_H_RANGE[1],
                      visible.size.height - 2 * STRIP_EDGE)
            panel.setMinSize_(NSMakeSize(CARD_W + 2 * MARGIN + 40,
                                         base + CUSTOM_H_RANGE[0]))
            panel.setMaxSize_(NSMakeSize(100000,
                                         max(top, base + CUSTOM_H_RANGE[0])))
        elif column:
            # The mirror: the width is draggable too, and sets the card
            # width, between the smallest readable card and the largest,
            # never past the screen.
            visible = self._activeScreen().visibleFrame()
            lo, hi = column_width_range()
            panel.setMinSize_(NSMakeSize(lo,
                                         CARD_H + 120 + self._chrome_(panel)))
            panel.setMaxSize_(NSMakeSize(
                max(lo, min(hi, visible.size.width - 2 * STRIP_EDGE)),
                100000))
        else:
            panel.setMinSize_(NSMakeSize(2 * CARD_W + 3 * GAP + 40, 320))
        # NSPanel's hidesOnDeactivate is YES by default.  For an accessory
        # app that is fatal: the panel disappears whenever Stache is not the
        # active application, which includes the instant between ordering it
        # front and activating.  The picker looked like it never opened.
        panel.setHidesOnDeactivate_(False)
        # Float above ordinary windows and follow Tim to whichever Space he
        # is on, full-screen apps included.
        panel.setLevel_(NSFloatingWindowLevel)
        panel.setCollectionBehavior_(
            NSWindowCollectionBehaviorCanJoinAllSpaces |
            NSWindowCollectionBehaviorFullScreenAuxiliary)
        content = panel.contentView()
        size = content.bounds().size

        header_h = self.headerHeight()
        header = HeaderView.alloc().initWithFrame_(
            NSMakeRect(0, size.height - header_h, size.width, header_h))
        header.setAutoresizingMask_(NSViewWidthSizable | NSViewMinYMargin)
        content.addSubview_(header)
        self.header = header

        self.search = NSSearchField.alloc().initWithFrame_(
            NSMakeRect(size.width - 12 - SEARCH_W, 8, SEARCH_W, 26))
        self.search.setPlaceholderString_("Search clippings")
        self.search.setTarget_(self)
        self.search.setAction_("searchChanged:")
        self.search.setDelegate_(self)
        self.search.setAutoresizingMask_(NSViewMinXMargin)
        header.addSubview_(self.search)

        # A column has nowhere near the room for filters, so there the filter
        # becomes one popup carrying the same choices and the same counts.
        # A wide layout keeps the filters for as long as they fit.
        #
        # Measured against the width the panel will END UP at, not the one it
        # has right now: it is created at a placeholder 820pt and only takes
        # its real width afterwards, from the saved frame or the share of the
        # screen. Asking `size` here decided a two-thousand-point strip's
        # filter as though it were 820 wide, and hid the filters on a panel
        # with room for twice as many.
        self.filters = filter_list()
        self.compact_filter = column or not filters_fit(self.plannedWidth(),
                                                      self.filters)
        self._makeFilterControl()
        header.addSubview_(self.filter)

        self.installShortcuts()

        # "Help" rather than "?": the button is wider to fit the word, and its
        # x moves left by the same amount so the gap to the search field stays.
        self.help_button = NSButton.alloc().initWithFrame_(
            NSMakeRect(size.width - 12 - SEARCH_W - HELP_W - 8, 9, HELP_W, 24))
        self.help_button.setTitle_("Help")
        self.help_button.setBezelStyle_(1)
        self.help_button.setTarget_(self)
        self.help_button.setAction_("showHelp:")
        self.help_button.setToolTip_("What Stache does, and how (⌘/)")
        self.help_button.setAutoresizingMask_(NSViewMinXMargin)
        header.addSubview_(self.help_button)

        self.status = NSTextField.alloc().initWithFrame_(
            NSMakeRect(12, 12, FILTER_X - 24, 18))
        self.status.setEditable_(False)
        self.status.setBordered_(False)
        self.status.setDrawsBackground_(False)
        self.status.setFont_(NSFont.systemFontOfSize_(11))
        self.status.setTextColor_(NSColor.secondaryLabelColor())
        header.addSubview_(self.status)
        # In a column the title bar cannot hold the version and copyright
        # beside a centred name — at 230pt they overlapped into a pile — so
        # they are set as ordinary text above the search field instead.
        self.brand = self.copyright = None
        if column:
            self.brand = _plain("Stache %s" % APP_VERSION, 12, 74, 140)
            self.brand.setFont_(NSFont.boldSystemFontOfSize_(11))
            self.brand.setTextColor_(NSColor.labelColor())
            header.addSubview_(self.brand)
            self.copyright = _plain(COPYRIGHT, 12, 74, 140)
            self.copyright.setFont_(NSFont.systemFontOfSize_(10))
            self.copyright.setAlignment_(2)              # right
            header.addSubview_(self.copyright)

        header.controller = self
        self._layoutHeader()

        # The hint bar is one line of text about 700pt wide. A column is
        # roughly 310pt, so it could only ever be shown truncated, which is
        # worse than not showing it: a legend you cannot read is furniture.
        # The keys are all still in the help, and in column layout the space
        # goes to the cards instead.
        hint_h = 0 if column else HINT_H
        if hint_h:
            self.hints = HintView.alloc().initWithFrame_(
                NSMakeRect(0, 0, size.width, hint_h))
            self.hints.setAutoresizingMask_(
                NSViewWidthSizable | 0x20)      # MaxYMargin
            content.addSubview_(self.hints)
        else:
            self.hints = None

        self.scroll = NSScrollView.alloc().initWithFrame_(
            NSMakeRect(0, hint_h, size.width,
                       size.height - header_h - hint_h))
        self.scroll.setHasVerticalScroller_(not strip)
        self.scroll.setHasHorizontalScroller_(strip)
        self.scroll.setAutohidesScrollers_(True)
        # Draw the background rather than leaving it clear: the horizontal
        # scroller's track sits below the cards, and an undrawn scroll view
        # left it as a white band across the bottom of the strip.
        self.scroll.setDrawsBackground_(not bg_is_clear())
        self.scroll.setBackgroundColor_(bg_color())
        self.scroll.setAutoresizingMask_(
            NSViewWidthSizable | NSViewHeightSizable)
        content.addSubview_(self.scroll)

        self.grid = GridView.alloc().initWithFrame_(
            NSMakeRect(0, 0, size.width, 400))
        self.grid.single_row = strip
        self.grid.single_col = column
        self.grid.delegate = self
        self.scroll.setDocumentView_(self.grid)

        clip = self.scroll.contentView()
        clip.setPostsFrameChangedNotifications_(True)
        from Foundation import NSNotificationCenter
        NSNotificationCenter.defaultCenter().\
            addObserver_selector_name_object_(
                self, "clipResized:", "NSViewFrameDidChangeNotification", clip)

        self.panel = panel

    # -- showing and hiding -----------------------------------------------

    def toggle(self):
        if self.panel.isVisible():
            self.hide()
        else:
            self.show()

    def show(self):
        workspace = NSWorkspace.sharedWorkspace()
        front = workspace.frontmostApplication()
        if front is not None and front.bundleIdentifier() != BUNDLE_ID:
            self.previous_app = front
        self.reload()
        self._restoreFrame()
        # Reading order puts the newest clipping at the far end, so the
        # picker has to be told to open there. Done after the frame is
        # restored: the strip's width, which the scroll depends on, is only
        # final once the panel has taken its real size.
        self.grid.relayout()
        self.grid.selectNewest()
        if not (self.isStrip() or self.isColumn()):
            self._fitGridHeight()
        # Activate first, then order front: an accessory app that orders a
        # window front before it is active can have that window hidden out
        # from under it before the activation lands.
        NSApp.activateIgnoringOtherApps_(True)
        self.panel.makeKeyAndOrderFront_(None)
        self.panel.makeFirstResponder_(self.grid)
        self._was_key = False
        # Anything that happened while the strip was closed — a share result,
        # usually — gets its moment now. Stale news is worse than none, so it
        # is dropped after a few minutes.
        held = getattr(self, "_pending_status", None)
        if held is not None:
            self._pending_status = None
            if time.time() - held[1] < 300:
                self._announceStatus_(held[0])

    def _fitGridHeight(self):
        """Grid layout: no taller than its cards need, and open at the TOP.

        A frame saved from a taller moment, or reading order's newest card at
        the bottom, used to open the grid scrolled to the end with empty space
        below the last row."""
        if self.grid.superview() is not None:
            view_h = self.scroll.frame().size.height
            extra = view_h - self.grid.contentHeight()
            if extra > 0:
                frame = self.panel.frame()
                new_h = max(self.panel.minSize().height,
                            frame.size.height - extra)
                if new_h < frame.size.height:
                    # Shrink from the bottom: the top edge stays where it was.
                    frame.origin.y += frame.size.height - new_h
                    frame.size.height = new_h
                    self.panel.setFrame_display_(frame, False)
                    self.grid.relayout()
        self.grid.scrollPoint_(NSMakePoint(0, 0))

    def reopenAfterRebuild_kind_(self, query, kind):
        """Back on screen with the search and filter that were in force.

        Ordered front rather than made key: the change came from the
        Preferences window, and stealing focus back from what you are still
        adjusting is its own kind of rude.
        """
        if query:
            self.search.setStringValue_(query)
        try:
            if 0 <= int(kind) < len(self.filters):
                self.selectKindIndex_(int(kind))
        except (TypeError, ValueError):
            pass
        self.reload()
        self._restoreFrame()
        self.panel.orderFront_(None)

    def _restoreFrame(self):
        """Put the panel back where it was, unless that is not somewhere it
        can actually be seen.

        Saving the frame by hand rather than with setFrameAutosaveName_ is
        deliberate: the autosave name writes the window's frame as soon as it
        is set, so there was always a saved frame - the creation rect at
        (0, 0) - and the centring path could never run.
        """
        saved = defaults().stringForKey_(self.frameKey())
        if saved:
            frame = NSRectFromString(saved)
            if self.isStrip():
                # Height is dictated by the card, the header and the hint
                # bar, never by what was saved: a frame from before the hint
                # bar, or from a different card size, describes a strip that
                # no longer exists.
                frame.size.height = (STRIP_CONTENT_H
                                     + self._chrome_(self.panel))
            elif self.isColumn():
                # The mirror: one card wide, whatever height you dragged.
                frame.size.width = COLUMN_CONTENT_W
            if self._frameIsVisible_(frame):
                self.panel.setFrame_display_(frame, False)
                return
        self.parkAtDefault()

    def parkAtDefault(self):
        """The calculated home for whichever arrangement is in force."""
        if self.isStrip():
            self._parkAboveDock()
        elif self.isColumn():
            self._parkBesideDock()
        else:
            self._centerOnActiveScreen()

    def _frameIsVisible_(self, frame):
        """Most of the panel, and its title bar, must land on a screen that
        exists - otherwise a frame saved on a display that is now unplugged,
        or one nudged off the bottom, would strand the picker off-screen."""
        floor = STRIP_CONTENT_H if self.isStrip() else 200
        if frame.size.width < 200 or frame.size.height < floor - 40:
            return False
        if self.isStrip():
            screen = self._activeScreen()
            visible = screen.visibleFrame()
            left, bottom, right = self._dockReserve_(screen)
            # Anything sitting in the hidden Dock's path is not usable, even
            # though it is technically on the screen.
            if frame.origin.y < visible.origin.y + bottom:
                return False
            if frame.origin.x < visible.origin.x + left:
                return False
            if (frame.origin.x + frame.size.width
                    > visible.origin.x + visible.size.width - right):
                return False
        area = frame.size.width * frame.size.height
        best = 0.0
        for screen in NSScreen.screens():
            visible = screen.visibleFrame()
            overlap_w = max(0.0, min(frame.origin.x + frame.size.width,
                                     visible.origin.x + visible.size.width)
                            - max(frame.origin.x, visible.origin.x))
            overlap_h = max(0.0, min(frame.origin.y + frame.size.height,
                                     visible.origin.y + visible.size.height)
                            - max(frame.origin.y, visible.origin.y))
            best = max(best, overlap_w * overlap_h)
        return best >= 0.85 * area

    def _chrome_(self, panel):
        """How much taller the window is than its content — the title bar."""
        content = panel.contentView().bounds().size.height
        return max(0.0, panel.frame().size.height - content)

    def _dockReserve_(self, screen):
        return dock_reserve(
            defaults().persistentDomainForName_("com.apple.dock"))

    def _activeScreen(self):
        """The screen the pointer is on — where the work is happening."""
        mouse = NSEvent.mouseLocation()
        for candidate in NSScreen.screens():
            f = candidate.frame()
            if (f.origin.x <= mouse.x <= f.origin.x + f.size.width and
                    f.origin.y <= mouse.y <= f.origin.y + f.size.height):
                return candidate
        return NSScreen.mainScreen()

    def plannedWidth(self):
        """How wide this panel is really going to be.

        The saved frame wins, because that is what show() restores; failing
        that, the share of the screen this layout is entitled to.
        """
        if self.isColumn():
            return COLUMN_CONTENT_W
        saved = defaults().objectForKey_(self.frameKey())
        if saved:
            try:
                width = NSRectFromString(saved).size.width
                if width > 0:
                    return width
            except Exception:
                pass
        screen = self._activeScreen()
        if self.isStrip():
            return strip_frame(screen.visibleFrame(),
                               self._dockReserve_(screen),
                               pref(DEF_STRIP_PCT)).size.width
        # _build asks this before self.panel exists; a grid with no saved
        # frame opens at the size the panel is created at.
        panel = getattr(self, "panel", None)
        return panel.frame().size.width if panel is not None else PANEL_W

    def _parkAboveDock(self):
        """Left edge, just above the Dock, a share of the screen wide.

        visibleFrame already excludes the Dock and the menu bar, so its
        bottom-left corner IS "just above the Dock" — and it stays right when
        the Dock is hidden, moved to a side, or resized.
        """
        screen = self._activeScreen()
        self.panel.setFrame_display_(
            strip_frame(screen.visibleFrame(), self._dockReserve_(screen),
                        pref(DEF_STRIP_PCT),
                        STRIP_CONTENT_H + self._chrome_(self.panel)), False)

    def _parkBesideDock(self):
        """Left edge, up from the Dock, a share of the screen tall."""
        screen = self._activeScreen()
        self.panel.setFrame_display_(
            column_frame(screen.visibleFrame(), self._dockReserve_(screen),
                         pref(DEF_STRIP_PCT), COLUMN_CONTENT_W), False)

    def resetPosition_(self, sender):
        """⌘0 — back to the calculated home, forgetting where it was dragged.

        Dragging and resizing are remembered, which is what makes them
        useful, and also what makes them a trap: a strip dragged half off a
        screen that is no longer attached is remembered just as faithfully.
        """
        defaults().removeObjectForKey_(self.frameKey())
        if (int(pref(DEF_STRIP_H)) or int(pref(DEF_COLUMN_W))):
            # A dragged size goes back to the card size's own.
            set_pref(DEF_STRIP_H, 0)
            set_pref(DEF_COLUMN_W, 0)
            apply_card_size()
            self.app.performSelector_withObject_afterDelay_(
                "rebuildAfterDrag:", None, 0.0)
            return
        self.parkAtDefault()
        self.grid.relayout()
        self.status.setTextColor_(NSColor.secondaryLabelColor())
        self.status.setStringValue_("Back to its usual place")
        self.performSelector_withObject_afterDelay_(
            "_clearStatus:", None, 2.0)

    def _clearStatus_(self, ignored):
        self._resetStatus()

    def _centerOnActiveScreen(self):
        visible = self._activeScreen().visibleFrame()
        x = visible.origin.x + (visible.size.width - PANEL_W) / 2.0
        y = visible.origin.y + (visible.size.height - PANEL_H) / 2.0
        self.panel.setFrame_display_(
            NSMakeRect(x, y, PANEL_W, PANEL_H), False)

    def hide(self):
        defaults().setObject_forKey_(
            NSStringFromRect(self.panel.frame()), self.frameKey())
        self.relock()
        self.panel.orderOut_(None)
        self._restoreFocus()

    def _restoreFocus(self):
        """Give the keyboard back to whatever was in front.

        Without this the picker's own (invisible, LSUIElement) application
        stays active after the panel closes, and the Cmd-V the user is about
        to press goes nowhere.

        The picker is on every Space, but the app it was opened over may
        not be. Activating an app with no window on the current Space makes
        macOS switch to one of its Spaces, so that app gets focus back only
        when it has a window here; otherwise the frontmost app on this Space
        does.
        """
        app = self.previous_app
        self.previous_app = None
        here = _appsOnThisSpace()
        if app is not None and not app.isTerminated() \
                and app.processIdentifier() in here:
            app.activateWithOptions_(0)
            return
        for pid in here:
            other = NSRunningApplication.\
                runningApplicationWithProcessIdentifier_(pid)
            if other is not None and not other.isTerminated():
                other.activateWithOptions_(0)
                return
        NSApp.hide_(None)

    def windowDidBecomeKey_(self, note):
        self._was_key = True

    def windowDidResignKey_(self, note):
        # Click-away dismissal, but only once the panel has genuinely held
        # focus.  A resign that arrives before it ever became key is the
        # activation settling, not the user clicking somewhere else.
        if not (self.panel.isVisible() and getattr(self, "_was_key", False)
                and not getattr(self, "_modal", False)
                and not getattr(self, "_yielding", False)):
            return
        # Was a mouse button down at the moment focus left? Read here rather
        # than in _hideUnlessOurs_, which runs a turn of the run loop later,
        # by which time a quick click has been released.
        #
        # This is what tells a click apart from a pointer merely crossing
        # another window. Terminal has a FocusFollowsMouse preference, and
        # with it on, moving the mouse over a Terminal window makes it key —
        # no click, no intent, and the picker used to vanish on the way past.
        # A dismissal wants a deliberate act, and clicking is one.
        self._resign_click = bool(NSEvent.pressedMouseButtons())
        # Losing key to one of OUR OWN windows — Preferences, the help — is
        # not clicking away. Which window is taking over is not known yet at
        # resign time, so the decision waits one turn of the run loop.
        self.performSelector_withObject_afterDelay_("_hideUnlessOurs:",
                                                    None, 0.0)

    def _hideUnlessOurs_(self, ignored):
        if not self.panel.isVisible():
            return
        # _modal is set while one of our own windows is up. Asking
        # NSApp.keyWindow() instead looked obvious and is not reliable: at
        # the moment a resign is delivered the replacement may not be key
        # yet, and it reads as nothing at all.
        if getattr(self, "_modal", False) or getattr(self, "_yielding", False):
            return
        if not getattr(self, "_resign_click", True):
            # Focus wandered rather than being taken. Stay put — the hotkey,
            # esc and a real click all still close it.
            return
        self.hide()

    def holdOpen(self):
        """One of our own windows is taking focus — do not dismiss.

        Counted rather than a flag, because the holds nest: opening the menu
        bar menu takes one, choosing Preferences from it takes another, and
        the menu closing releases its own a third of a second later. With a
        boolean the menu's release cleared the preferences hold as well, and
        the picker vanished behind the window that was meant to be
        protecting it.
        """
        self._holds = getattr(self, "_holds", 0) + 1
        self._modal = True

    def releaseHold(self):
        self._holds = max(0, getattr(self, "_holds", 0) - 1)
        self._modal = self._holds > 0

    def _releaseHold_(self, ignored):
        """The delayed form, for a hold that has to outlive the call.

        Focus returning from a system sheet or a closing menu takes a turn
        or two of the run loop to settle, and a resign delivered in that
        window would dismiss the panel the hold exists to keep.
        """
        self.releaseHold()

    def windowWillClose_(self, note):
        # The close button: everything Esc does, including the relock.
        self.hide()

    def windowDidResize_(self, note):
        adapt_titlebar(self.panel)

    def windowDidEndLiveResize_(self, note):
        """The strip's height or the column's width was dragged: that is now
        the size, kept in this Mac's preferences, and the cards follow it."""
        if self.isStrip():
            content = self.panel.frame().size.height - self._chrome_(self.panel)
            value = int(round(content + TITLE_H))
            key = DEF_STRIP_H
            unchanged = abs(content - STRIP_CONTENT_H) < 1
        elif self.isColumn():
            value = int(round(self.panel.frame().size.width))
            key = DEF_COLUMN_W
            unchanged = abs(value - COLUMN_CONTENT_W) < 1
        else:
            return
        if unchanged:
            return
        set_pref(key, value)
        apply_card_size()
        defaults().setObject_forKey_(
            NSStringFromRect(self.panel.frame()), self.frameKey())
        # Not from inside this panel's own delegate call: the rebuild
        # retires this very panel.
        self.app.performSelector_withObject_afterDelay_(
            "rebuildAfterDrag:", None, 0.0)

    def cancelOperation_(self, sender):        # Esc
        self.hide()

    def clipResized_(self, note):
        self.grid.relayout()

    # -- content ----------------------------------------------------------

    def hasQuery(self):
        return bool(self.search.stringValue())

    def selectedKindIndex(self):
        return (self.filter.indexOfSelectedItem()
                if getattr(self, "compact_filter", False)
                else self.filter.selectedSegment())

    def selectKindIndex_(self, index):
        index = int(index)
        if not 0 <= index < len(self.filters):
            return
        if getattr(self, "compact_filter", False):
            self.filter.selectItemAtIndex_(index)
        else:
            self.filter.setSelectedSegment_(index)

    def currentKind(self):
        index = self.selectedKindIndex()
        if 0 <= index < len(self.filters):
            return self.filters[index][1]
        return None

    def _makeFilterControl(self):
        """The filter control for the current style: a popup carrying every
        filter, or one segment per filter."""
        if self.compact_filter:
            self.filter = FilterPopup.alloc().initWithFrame_pullsDown_(
                NSMakeRect(12, 10, 150, 24), False)
            self.filter.addItemsWithTitles_([n for n, _ in self.filters])
            self.filter.selectItemAtIndex_(0)
        else:
            self.filter = FilterSegments.alloc().initWithFrame_(
                NSMakeRect(FILTER_X, 9, 380, 24))
            self.filter.setSegmentCount_(len(self.filters))
            for i, (label, _kind) in enumerate(self.filters):
                self.filter.setLabel_forSegment_(label, i)
            self.filter.setTrackingMode_(NSSegmentSwitchTrackingSelectOne)
            self.selectKindIndex_(0)
        self.filter.setTarget_(self)
        self.filter.setAction_("filterChanged:")
        self.filter.picker = self

    def _swapFilterControl_(self, compact):
        """Change between the segmented row and the popup, keeping the
        chosen filter."""
        index = self.selectedKindIndex()
        self.filter.removeFromSuperview()
        self.compact_filter = compact
        self._makeFilterControl()
        self.header.addSubview_(self.filter)
        self.selectKindIndex_(index)
        self._refreshFilters_(str(self.search.stringValue() or ""))

    def _layoutHeader(self):
        """Place the header by measurement, not by fixed columns.

        The filters carry counts, so their width changes as clippings come and
        go, and the panel is used both as a wide strip and as an 820pt grid.
        Fixed columns collided in the narrow case: status, five filters, help
        and search want about 950pt and the grid has 820. So the filters are
        sized to their labels, search and help are pinned to the right, and
        the status line takes whatever is left.
        """
        width = self.header.frame().size.width
        if not self.isColumn():
            # The row either fits or it does not, and that can change as the
            # strip is dragged narrower, so it is decided here and not once
            # at build time.
            fits = filters_fit(width, self.filters)
            if fits == getattr(self, "compact_filter", False):
                self._swapFilterControl_(not fits)
        if self.isColumn():
            # Row one: the search field, full width. Row two: the filter and
            # what is left of the status line, with help on the right.
            if self.brand is not None:
                self.brand.sizeToFit()
                bw = min(self.brand.frame().size.width, width - 24)
                self.brand.setFrame_(NSMakeRect(12, 74, bw, 16))
                self.copyright.setFrame_(
                    NSMakeRect(12 + bw + 6, 74,
                               max(20, width - 24 - bw - 6), 16))
            self.search.setFrame_(NSMakeRect(12, 42, max(80, width - 24), 26))
            # Sized to its own title rather than a guessed 132: at the small
            # card size the column is 230pt wide, and a fixed popup left the
            # status line 40pt, which truncated "2 visible" to "2".
            self.filter.sizeToFit()
            # width-130 rather than width-96: at the small card size a
            # 230pt column left the status 42pt for 43pt of text, which
            # is the same truncation one cap looser.
            menu_w = min(max(78.0, self.filter.frame().size.width),
                         max(78.0, width - 130))
            self.filter.setFrame_(NSMakeRect(12, 8, menu_w, 25))
            self.help_button.setFrame_(
                NSMakeRect(width - 12 - HELP_W, 9, HELP_W, 24))
            left = 12 + menu_w + 8
            self.status.setFrame_(
                NSMakeRect(left, 12, max(30, width - left - 46), 18))
            return
        if getattr(self, "compact_filter", False):
            # One row: popup, status, Help, search. Whatever does not fit
            # goes, least important first - status, then Help - and the
            # search field gives up width last.
            self.filter.sizeToFit()
            natural = max(90.0, self.filter.frame().size.width)
            typed = bool(str(self.search.stringValue() or ""))
            show_search = typed or width - 24 - 8 - natural >= SEARCH_MIN
            if show_search:
                pw = max(90.0, min(natural,
                                   width - 24 - 8 - SEARCH_MIN))
            else:
                pw = max(90.0, min(natural, width - 24))
            avail = width - 24 - pw - 8
            show_help = show_search and avail >= SEARCH_W + HELP_W + 8 + 40
            show_status = show_search and \
                avail >= SEARCH_W + HELP_W + 8 + 110
            search_w = max(float(SEARCH_MIN), min(float(SEARCH_W), avail))
            self.search.setHidden_(not show_search)
            self.filter.setFrame_(NSMakeRect(12, 9, pw, 25))
            self.search.setFrame_(
                NSMakeRect(width - 12 - search_w, 8, search_w, 26))
            self.help_button.setHidden_(not show_help)
            self.help_button.setFrame_(
                NSMakeRect(width - 12 - search_w - 8 - HELP_W, 9, HELP_W, 24))
            self.status.setHidden_(not show_status)
            left = 12 + pw + 8
            right = width - 12 - search_w - 8 - (HELP_W + 8 if show_help else 0)
            self.status.setFrame_(
                NSMakeRect(left, 12, max(30, right - left), 18))
            return
        self.help_button.setHidden_(False)
        self.status.setHidden_(False)
        self.search.setHidden_(False)
        self.filter.sizeToFit()
        filters_w = self.filter.frame().size.width
        search_x = width - 12 - SEARCH_W
        help_x = search_x - HELP_W - 8
        filters_x = min(FILTER_X, help_x - 12 - filters_w)
        filters_x = max(12 + 90, filters_x)     # never crowd the status out
        self.search.setFrame_(NSMakeRect(search_x, 8, SEARCH_W, 26))
        self.help_button.setFrame_(NSMakeRect(help_x, 9, HELP_W, 24))
        self.filter.setFrame_(NSMakeRect(filters_x, 9, filters_w, 24))
        self.status.setFrame_(
            NSMakeRect(12, 12, max(60, filters_x - 24), 18))

    def reload(self):
        query = str(self.search.stringValue() or "")
        kind = self.currentKind()
        if (kind == "hidden" and not self.app.store.vault.unlocked()
                and not getattr(self, "_unlocking", False)):
            # Asked for at the moment of asking to see them, not at launch:
            # a prompt on startup teaches people to touch the sensor without
            # reading, which is the opposite of what a gate is for.
            #
            # holdOpen() around it is not optional. The Touch ID sheet takes
            # key focus, the panel's click-away dismissal reads that as the
            # user clicking elsewhere, and the picker vanishes — so the
            # authentication succeeded and there was nothing left on screen
            # to show the hidden clippings in. _modal is what tells the
            # dismissal that the window taking focus is our own business.
            self._unlocking = True
            self.holdOpen()
            try:
                opened = self.app.store.vault.unlock()
            finally:
                self._unlocking = False
                # Take focus back before the hold is released, or a resign
                # still in flight lands on an unheld panel and closes it.
                self.panel.makeKeyAndOrderFront_(None)
                NSApp.activateIgnoringOtherApps_(True)
                self.performSelector_withObject_afterDelay_(
                    "_releaseHold:", None, 0.35)
            if not opened:
                self.selectKindIndex_(0)
                kind = None
                self.status.setTextColor_(NSColor.secondaryLabelColor())
                self.status.setStringValue_("Hidden clippings stay locked")
        items = self.app.store.items(query=query, kind=kind)
        if kind == "hidden":
            items = self.app.store.unsealed(items)
        self.grid.setItems_(items)
        self.grid.scrollSelectionIntoView()
        self._refreshFilters_(query)
        total = self.app.store.count()
        shown = len(items)
        self._resetStatus(shown, total)

    def _refreshFilters_(self, query):
        """Each filter says how many of that kind EXIST.

        They used to answer under the search in force, which made every
        number move as you typed — so a filter could not be used to decide
        where to look, which is the only reason to put a number on it. How
        many the search left is a different fact, and belongs in the status
        line, which says so.
        """
        try:
            counts = self.app.store.counts("", [k for _l, k in self.filters])
        except Exception:
            return
        # All carries no number. Whatever it said would be arguable: count
        # the hidden clippings and it contradicts the list underneath it,
        # leave them out and it is not "all". Every other filter counts one
        # thing exactly, and can say so without qualification.
        titles = [label if kind is None
                  else "%s (%d)" % (label, counts.get(kind or "all", 0))
                  for label, kind in self.filters]
        if getattr(self, "compact_filter", False):
            # Rebuilding the menu loses the selection, so it is put back.
            chosen = self.filter.indexOfSelectedItem()
            self.filter.removeAllItems()
            self.filter.addItemsWithTitles_(titles)
            if 0 <= chosen < len(titles):
                self.filter.selectItemAtIndex_(chosen)
        else:
            for i, title in enumerate(titles):
                self.filter.setLabel_forSegment_(title, i)
        self._layoutHeader()

    def _resetStatus(self, shown=None, total=None):
        if total is None:
            total = self.app.store.count()
        if shown is None:
            shown = len(self.grid.items())
        note = "%d visible of %d" % (shown, total) if shown != total else \
            "%d item%s" % (total, "" if total == 1 else "s")
        self.status.setTextColor_(NSColor.secondaryLabelColor())
        full = ("%s  ·  %s  ·  reopen with %s"
                % (note, _human_bytes(self.app.store.disk_bytes()),
                   hotkey_label(pref(DEF_HOTKEY_CODE), pref(DEF_HOTKEY_MODS))))
        # The reopen chord is a first-run nicety that was being paid for on
        # every view: with it the line wants 247pt and even the strip only
        # ever offered 155, so it had been silently truncated since the
        # search field moved right. It lives in the tooltip and in the help.
        if getattr(self, "compact_filter", False):
            # "of N" goes too — the All filter beside it carries the total.
            short = ("%d visible" % shown) if shown != total else note
        else:
            short = "%s  ·  %s" % (note,
                                   _human_bytes(self.app.store.disk_bytes()))
        self.status.setStringValue_(short)
        self.status.setToolTip_(full)

    def showHelp_(self, sender):
        self.app.showHelp()

    def searchChanged_(self, sender):
        self.reload()

    def controlTextDidChange_(self, note):
        self.reload()

    def filterChanged_(self, sender):
        self.reload()
        self.panel.makeFirstResponder_(self.grid)

    # -- grid delegate ----------------------------------------------------

    def gridDidMove_to_(self, item, final):
        """A card was dragged to a new place in the list as drawn."""
        others = [i for i in self.grid.items() if i.id != item.id]
        final = max(0, min(len(others), final))
        prev_id = others[final - 1].id if final > 0 else None
        next_id = others[final].id if final < len(others) else None
        self.app.store.move_item(item.id, prev_id, next_id,
                                 bool(pref(DEF_OLDEST_FIRST)))
        offset = self.grid.visibleRect().origin
        self.reload()
        # Reloading re-sorts and may reset the scroll; the card stays put on
        # screen, which is what dragging it there meant.
        self.grid.scrollPoint_(offset)

    def gridDidActivate_(self, item):
        """Copy, say so, and KEEP the keyboard.

        This used to hand focus straight back to the application behind, so
        that ⌘V worked without another click — but that meant the panel went
        quiet under the cursor while it was still on screen, and a second
        pick or a search needed a click to wake it.  Focus now stays here
        until the panel is closed, and closing still returns it to whatever
        had it before, so the flow is: pick, Esc, ⌘V.
        """
        self.app.copyToPasteboard_(item)
        self._announceCopied_(item)

    STATUS_SECONDS = 8.0

    def _announceStatus_(self, text):
        """Say something on the strip's status line, the way a copy does.

        A share result usually arrives while the strip is CLOSED: choosing Mail
        opens its compose window, the click into it dismisses the strip, and
        the four-second flash then expires unseen. So an outcome that lands on
        a hidden panel is held and shown the next time the strip opens.
        """
        if not self.panel.isVisible():
            self._pending_status = (text, time.time())
            return
        self.status.setTextColor_(NSColor.controlAccentColor())
        self.status.setStringValue_(text)
        if self._flash is not None:
            self._flash.invalidate()
        self._flash = NSTimer.\
            scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
                self.STATUS_SECONDS, self, "clearFlash:", None, False)

    def _announceCopied_(self, item):
        what = ("that image" if item.kind == "image"
                else "“%s”" % _menu_title(item))
        self.status.setTextColor_(NSColor.controlAccentColor())
        self.status.setStringValue_("✓  %s is on the clipboard — ⌘V to paste"
                                    % what)
        if self._flash is not None:
            self._flash.invalidate()
        self._flash = NSTimer.\
            scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
                4.0, self, "clearFlash:", None, False)

    def clearFlash_(self, timer):
        """Put the status line back — WITHOUT rebuilding the list.

        reload() re-sorts, and picking a clipping has just bumped it to the
        front, so rebuilding here slid the card out from under the pointer
        seconds after it was clicked.  The new order is correct; it just
        should not arrive as a surprise mid-use.
        """
        self._flash = None
        if self.panel.isVisible():
            self._resetStatus()

    def _yieldFocus(self):
        """Give the keyboard back without closing.

        NOT CALLED as of 1.10.0 — picking a clipping keeps focus here now.
        Kept because the _yielding flag it sets is what stops the resign-key
        handler treating a focus change we caused as a click-away.

        The panel hides itself when it loses key, which is how clicking away
        dismisses it — so a focus change WE cause has to be marked, or the
        strip would vanish the moment it handed the keyboard back.
        """
        app = self.previous_app
        if app is None or app.isTerminated():
            return
        self._yielding = True
        app.activateWithOptions_(0)
        NSTimer.\
            scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
                0.8, self, "endYield:", None, False)

    def endYield_(self, timer):
        self._yielding = False

    def gridDidDelete_(self, chosen):
        """Delete what is selected — except anything pinned.

        A pinned clipping cannot be deleted at all while it is pinned. It
        used to be deletable behind a confirmation, but a confirmation is
        the wrong shape for this: it puts the decision in the same keystroke
        as the mistake. Unpinning is now the deliberate act that makes a
        clipping deletable, and it is one menu item away.
        """
        if not isinstance(chosen, (list, tuple)):
            chosen = [chosen]
        # Ask the STORE whether each one is pinned, not the card. A card
        # carries the pinned flag it was built with, and pinning does not
        # rebuild the list — so a card pinned a moment ago still says it is
        # loose, and deleting through it would destroy exactly what pinning
        # was supposed to protect.
        fresh = []
        for item in chosen:
            current = None
            try:
                current = self.app.store.get(item.id)
            except Exception:
                current = None
            fresh.append(current if current is not None else item)
        pinned = [i for i in fresh if i.pinned]
        loose = [i for i in fresh if not i.pinned]
        if not loose:
            self._refusePinned_(pinned)
            return
        if len(loose) > 1 and not self._confirmMany_(len(loose)):
            return
        self.app.store.delete([i.id for i in loose])
        self.reload()
        if pinned:
            # Say what was left behind, rather than letting the count come
            # out lower than expected with no explanation.
            self.status.setTextColor_(NSColor.secondaryLabelColor())
            self.status.setStringValue_(
                "Deleted %d  ·  kept %d pinned — unpin to delete"
                % (len(loose), len(pinned)))

    def _refusePinned_(self, pinned):
        alert = NSAlert.alloc().init()
        alert.setAlertStyle_(1)                       # informational
        if len(pinned) == 1:
            alert.setMessageText_("“%s” is pinned" % _menu_title(pinned[0]))
            alert.setInformativeText_(
                "A pinned clipping cannot be deleted while it is pinned — "
                "that is what has been keeping it out of the way of the item "
                "limit and the age limit.\n\n"
                "Unpin it first (right-click the card, or ⌘-click it and "
                "choose Unpin), then delete it as usual.")
        else:
            alert.setMessageText_("%d pinned clippings" % len(pinned))
            alert.setInformativeText_(
                "Pinned clippings cannot be deleted while they are pinned. "
                "Unpin them first, then delete them as usual.")
        alert.addButtonWithTitle_("OK")
        icon = own_icon()
        if icon is not None:
            alert.setIcon_(icon)
        self._runModal_(alert)

    def _confirmMany_(self, count):
        """Several at once, with nothing to undo it with, is worth asking."""
        alert = NSAlert.alloc().init()
        alert.setAlertStyle_(2)                       # warning
        alert.setMessageText_("Delete %d clippings?" % count)
        alert.setInformativeText_("This cannot be undone.")
        alert.addButtonWithTitle_("Delete")
        alert.addButtonWithTitle_("Cancel")
        # Delete is the default, at Tim's request: added first, so it is
        # rightmost, blue, and takes Return.  Cancel keeps Escape, which
        # NSAlert gives it for its title.  The earlier arrangement moved
        # Return onto Cancel so a stray keystroke could not delete a batch —
        # safer, but it put the blue button on the one that does nothing.
        icon = own_icon()
        if icon is not None:
            alert.setIcon_(icon)
        return self._runModal_(alert) == 1000

    def _runModal_(self, alert):
        # A modal alert takes key away from the picker, and the picker hides
        # itself when it loses key — it would vanish behind its own alert.
        self._modal = True
        try:
            NSApp.activateIgnoringOtherApps_(True)
            return alert.runModal()
        finally:
            self._modal = False

    def thumbnailRebuilt_name_(self, item, name):
        self.app.store.set_thumb(item.id, name)

    def installShortcuts(self):
        """Catch the ⌘ shortcuts before the focused control eats them.

        They used to live only in the grid's keyDown_, which meant they
        worked only while the GRID had focus — and typing deliberately moves
        focus to the search field. So the natural moment to press ⌘⇧F, right
        after typing the search you want to keep, was exactly the moment it
        stopped working. Same for ⌘N, ⌘H and ⌘0. A local monitor sees the
        key first whatever holds focus. Local, not global: a global monitor
        would need the Accessibility grant this app is proud not to want.
        """
        def handler(event):
            if not self.panel.isKeyWindow():
                return event
            if not (event.modifierFlags() & NSEventModifierFlagCommand):
                return event
            key = (event.charactersIgnoringModifiers() or "").lower()
            if key == "f":
                self.gridDidAskToSaveFilter()
            elif key == "n":
                self.gridDidAskForNewNote()
            elif key == "h":
                chosen = self.grid.selectedItems()
                if not chosen:
                    return event
                self.gridDidAskToHide_(chosen)
            elif key == "0":
                self.gridDidAskToReset()
            elif key in ("/", "?"):
                self.gridDidAskForHelp()
            else:
                return event
            return None

        self._shortcuts = NSEvent.addLocalMonitorForEventsMatchingMask_handler_(
            NSEventMaskKeyDown, handler)

    def removeShortcuts(self):
        if getattr(self, "_shortcuts", None) is not None:
            NSEvent.removeMonitor_(self._shortcuts)
            self._shortcuts = None

    def gridDidType_(self, event):
        self.panel.makeFirstResponder_(self.search)
        self.search.currentEditor().keyDown_(event)

    def gridDidCancel(self):
        self.hide()

    def relock(self):
        """Lock again as the picker leaves the screen.

        The unlock is deliberately short-lived. Leaving it open for the rest
        of the session would mean one touch in the morning exposes the
        hidden clippings to every glance at the picker for the rest of the
        day, which is not what anybody means by hidden.
        """
        self.app.store.vault.lock()
        if self.currentKind() == "hidden":
            self.selectKindIndex_(0)

    def gridDidAskToReset(self):
        self.resetPosition_(None)

    def gridDidAskForHelp(self):
        self.app.showHelp()

    def gridDidAskToHide_(self, items):
        """Seal these clippings, or unseal them if they are already sealed.

        One key both ways, decided by which filter is in force, for the same
        reason ⌘⇧F is: from where the user is standing it is one idea —
        this should be hidden, or it should not be.
        """
        store = self.app.store
        if self.currentKind() == "hidden":
            count = store.reveal([i.id for i in items])
            said = "%d clipping%s back in the open" % (
                count, "" if count == 1 else "s")
        else:
            count = store.hide([i.id for i in items])
            said = "%d clipping%s hidden" % (count, "" if count == 1 else "s")
        self.reload()
        self.status.setTextColor_(NSColor.secondaryLabelColor())
        self.status.setStringValue_(said)
        self.performSelector_withObject_afterDelay_("_clearStatus:", None, 2.5)

    def gridDidAskForNewNote(self):
        """Make an empty note and open it for typing.

        The note is written to the database BEFORE the editor opens, so the
        editor is editing a real row and every path that already exists —
        save, cancel, the card refresh — works unchanged. An abandoned note
        is an empty note, which the user can delete like anything else.
        """
        note_id = self.app.store.add_note("")
        item = self.app.store.get(note_id)
        if item is None:
            return
        self.reload()
        self.holdOpen()
        self._editor = EditorController.alloc().initWithPicker_item_(self, item)
        self._editor.show()

    def gridDidAskToSaveFilter(self):
        """Turn what is in the search field into a filter, or drop the filter
        that is selected.

        One key does both because they are the same gesture from the user's
        side: this search is worth keeping, or it no longer is. Which one
        happens is decided by what is in the field, so there is nothing to
        remember.
        """
        query = str(self.search.stringValue() or "").strip()
        if not query:
            kind = self.currentKind()
            if not (isinstance(kind, tuple) and kind[0] == "search"):
                self.status.setStringValue_(
                    "Type a search first — \u2318\u21e7F keeps it as a filter")
                return
            self.deleteSavedFilter_(self.filters[self.selectedKindIndex()][0])
            return

        alert = NSAlert.alloc().init()
        alert.setMessageText_("Keep this search as a filter")
        alert.setInformativeText_(
            "Keeps the %d clipping%s shown now, matching: %s"
            % (len(self.grid.items()),
               "" if len(self.grid.items()) == 1 else "s", query))
        field = NSTextField.alloc().initWithFrame_(NSMakeRect(0, 0, 240, 24))
        field.setStringValue_(query[:24])
        alert.setAccessoryView_(field)
        alert.addButtonWithTitle_("Add")
        alert.addButtonWithTitle_("Cancel")
        alert.window().setInitialFirstResponder_(field)
        if alert.runModal() != 1000:
            return
        name = str(field.stringValue() or "").strip() or query[:24]
        existing = [(n, k) for n, k in saved_filters() if n != name]
        # The filter is the clippings on screen now, not the words that
        # found them: the words would go on matching whatever is copied next.
        found = tuple(item.id for item in self.grid.items())
        set_saved_filters(existing + [(name, ("ids", found))])
        # The search that made the filter has been answered by the filter,
        # so it is cleared — leaving both in force would show the filter's
        # count against a list narrowed twice by the same words.
        self.search.setStringValue_("")
        self.app.rebuildPicker()

    def deleteSavedFilter_(self, label):
        """Ask, then remove one saved filter. The clippings stay."""
        alert = NSAlert.alloc().init()
        alert.setMessageText_("Remove the \u201c%s\u201d filter?" % label)
        alert.setInformativeText_(
            "The clippings stay. Only the filter goes.")
        alert.addButtonWithTitle_("Remove")
        alert.addButtonWithTitle_("Cancel")
        self.holdOpen()
        try:
            answer = alert.runModal()
        finally:
            self.releaseHold()
        if answer != 1000:
            return
        set_saved_filters([(n, k) for n, k in saved_filters() if n != label])
        self.selectKindIndex_(0)
        self.app.rebuildPicker()

    def filterContextMenu_view_(self, event, view):
        """Right-click on the filter row: delete any saved filter.

        The row cannot say which filter was under the pointer — its segments
        size themselves to their labels — so every saved filter is offered,
        with no guessing."""
        saved = saved_filters()
        menu = NSMenu.alloc().initWithTitle_("Filters")
        self._menu_filters = saved
        if not saved:
            entry = menu.addItemWithTitle_action_keyEquivalent_(
                "No saved filters", None, "")
            entry.setEnabled_(False)
        for index, (name, _kind) in enumerate(saved):
            entry = menu.addItemWithTitle_action_keyEquivalent_(
                "Delete Filter \u201c%s\u2026" % (name + "\u201d"),
                "menuDeleteFilter:", "")
            entry.setTarget_(self)
            entry.setTag_(index)
        NSMenu.popUpContextMenu_withEvent_forView_(menu, event, view)

    def menuDeleteFilter_(self, sender):
        index = int(sender.tag())
        if 0 <= index < len(self._menu_filters):
            self.deleteSavedFilter_(self._menu_filters[index][0])

    def _filterTargets_(self, item):
        """The clippings a menu action means: the selection when the menu was
        opened inside it, otherwise just the one clipping."""
        chosen = self.grid.selectedItems()
        return chosen if item in chosen else [item]

    def _filterMembers_(self, kind):
        """The clipping ids a saved filter holds right now, in order."""
        if kind[0] == "ids":
            return list(kind[1])
        return [i.id for i in self.app.store.items(kind=kind, limit=100000)]

    def menuAddToFilter_(self, sender):
        index = int(sender.tag())
        if not 0 <= index < len(self._menu_filters):
            return
        name, kind = self._menu_filters[index]
        members = self._filterMembers_(kind)
        wanted = [i.id for i in self._filterTargets_(self._menu_item)]
        if all(i in members for i in wanted):
            members = [i for i in members if i not in wanted]    # untick
        else:
            members += [i for i in wanted if i not in members]
        self._saveFilter_members_(name, members)

    def menuRemoveFromFilter_(self, sender):
        index = self.selectedKindIndex()
        name, kind = self.filters[index]
        wanted = {i.id for i in self._filterTargets_(self._menu_item)}
        self._saveFilter_members_(
            name, [i for i in self._filterMembers_(kind) if i not in wanted])

    def _saveFilter_members_(self, name, members):
        """Store a filter as exactly these clippings. A filter saved by an
        earlier version, which still ran its search, becomes a fixed list
        here."""
        set_saved_filters([(n, ("ids", tuple(members)) if n == name else k)
                           for n, k in saved_filters()])
        self.app.rebuildPicker()

    def gridDidPreview_(self, item):
        # NOT reached from Space since 1.16.0 — real Quick Look replaced
        # it — but kept, because "Open in Preview" in the context menu is
        # the only path that forces Preview specifically rather than
        # whatever heavyweight editor happens to own PNGs on this Mac.
        if item.kind == "image" and item.blob_path:
            open_in_preview(item.blob_path)
        else:
            self.gridDidActivate_(item)

    def menuForItem_(self, item):
        self._menu_item = item
        menu = NSMenu.alloc().initWithTitle_("Item")
        def add(title, selector, enabled=True):
            mi = menu.addItemWithTitle_action_keyEquivalent_(
                title, selector, "")
            mi.setTarget_(self)
            mi.setEnabled_(enabled)
        add("Quick Look", "menuQuickLook:")
        menu.addItem_(NSMenuItem.separatorItem())
        add("Copy", "menuCopy:")
        if item.kind == "image" and item.body:
            add("Copy Text From This Capture", "menuCopyAlt:")
        menu.addItem_(NSMenuItem.separatorItem())

        # A link opens as a LINK. Writing it to a .txt and opening that
        # showed the browser a file:// page with the URL printed on it,
        # which is not what anyone means by opening a URL.
        link = item.url()
        self._menu_url = link
        path = openable_path(item)
        self._menu_path = path
        # Name the item after the application that will actually open it.
        # "Open in Preview" was wrong for anyone whose default image app is
        # something else, which on this Mac is Pixelmator Pro.
        opener = (_default_browser_name(link) if link
                  else _default_app_name(path))
        candidates = apps_for_url(link) if link else apps_for(path)
        self._menu_apps = {}
        # With both Pixelmator Pro builds installed, each gets its own Open in
        # item, Creator Studio first, instead of only the one macOS prefers.
        # They also lead the Open With list.
        builds = pixelmator_builds(candidates) if item.kind == "image" else []
        if len(builds) > 1:
            taken = [url for _, url in builds]
            candidates = builds + [c for c in candidates
                                   if c[1] not in taken]
            for name, url in builds:
                tag = 1000 + len(self._menu_apps)
                self._menu_apps[tag] = url
                entry = menu.addItemWithTitle_action_keyEquivalent_(
                    "Open in %s" % name, "menuOpenWith:", "")
                entry.setTarget_(self)
                entry.setTag_(tag)
        else:
            add("Open in %s" % opener if opener else "Open", "menuOpen:",
                link is not None or path is not None)
        if item.kind == "image" and opener != "Preview" \
                and _preview_app() is not None:
            add("Open in Preview", "menuPreview:", path is not None)

        with_item = menu.addItemWithTitle_action_keyEquivalent_(
            "Open With", None, "")
        submenu = NSMenu.alloc().initWithTitle_("Open With")
        for index, (name, url) in enumerate(candidates):
            entry = submenu.addItemWithTitle_action_keyEquivalent_(
                name, "menuOpenWith:", "")
            entry.setTarget_(self)
            entry.setTag_(index)
            self._menu_apps[index] = url
        if candidates:
            submenu.addItem_(NSMenuItem.separatorItem())
        other = submenu.addItemWithTitle_action_keyEquivalent_(
            "Other…", "menuOpenOther:", "")
        other.setTarget_(self)
        menu.setSubmenu_forItem_(submenu, with_item)
        with_item.setEnabled_(link is not None or path is not None)

        add("Reveal in Finder", "menuReveal:", path is not None)
        # The services are asked for by name, so each one can later be given
        # the form it accepts. AirDrop never appears for a string, so it is
        # looked up separately and added.
        share_item = menu.addItemWithTitle_action_keyEquivalent_("Share", None, "")
        share_menu = NSMenu.alloc().initWithTitle_("Share")
        self._share_services = {}
        probe = self._shareItems_forSend_(item, False) or []
        services = list(NSSharingService.sharingServicesForItems_(probe)) if probe else []
        # Two services are asked for by name rather than taken from the
        # enumeration. AirDrop never appears for a string, and macOS leaves
        # Messages out of the list for this app although the service works
        # perfectly when asked for directly.
        named = []
        if item.kind != "image" and not item.url():
            named.append(NSSharingService.sharingServiceNamed_(
                NSSharingServiceNameSendViaAirDrop))
        have = {svc.title() for svc in services}
        if "Messages" not in have:
            named.append(NSSharingService.sharingServiceNamed_(
                NSSharingServiceNameComposeMessage))
        for svc in reversed([x for x in named if x is not None]):
            if svc.canPerformWithItems_(probe):
                services.insert(0, svc)
            elif svc.title() == "AirDrop":
                services.insert(0, svc)   # it takes the file form instead
        order = {"AirDrop": 0, "Mail": 1, "Messages": 2}
        services.sort(key=lambda svc: (order.get(svc.title(), 3),))
        for index, svc in enumerate(services):
            entry = share_menu.addItemWithTitle_action_keyEquivalent_(
                svc.title(), "menuShare:", "")
            entry.setTarget_(self)
            entry.setTag_(index)
            entry.setImage_(svc.image())
            self._share_services[index] = svc
        menu.setSubmenu_forItem_(share_menu, share_item)
        share_item.setEnabled_(bool(services))
        # Filters made from a search are fixed lists, so adding a clipping
        # to one is how it grows. A tick means the clipping (every clipping,
        # for a selection) is already in it; choosing a ticked one takes it
        # out. Hidden clippings stay out of every filter.
        saved = saved_filters()
        self._menu_filters = saved
        add_item = menu.addItemWithTitle_action_keyEquivalent_(
            "Add to Filter", None, "")
        add_menu = NSMenu.alloc().initWithTitle_("Add to Filter")
        targets = [t.id for t in self._filterTargets_(item)]
        for index, (name, kind) in enumerate(saved):
            members = set(self._filterMembers_(kind))
            entry = add_menu.addItemWithTitle_action_keyEquivalent_(
                name, "menuAddToFilter:", "")
            entry.setTarget_(self)
            entry.setTag_(index)
            entry.setState_(1 if all(t in members for t in targets) else 0)
        if not saved:
            entry = add_menu.addItemWithTitle_action_keyEquivalent_(
                "No filters yet \u2014 search, then \u2318\u21e7F", None, "")
            entry.setEnabled_(False)
        menu.setSubmenu_forItem_(add_menu, add_item)
        add_item.setEnabled_(bool(saved) and not item.hidden)
        current = self.currentKind()
        if isinstance(current, tuple) and current[0] == "ids":
            add("Remove from \u201c%s\u201d"
                % self.filters[self.selectedKindIndex()][0],
                "menuRemoveFromFilter:")
        # Editing in place is offered only for PINNED clippings: an unpinned
        # one is subject to the item cap and the age cap, so the edit would
        # be work the retention sweep deletes later.
        if item.kind == "note":
            add("Edit…", "menuEdit:")
        elif item.kind == "text":
            add("Edit…" if item.pinned else "Edit… (pin it first)",
                "menuEdit:", bool(item.pinned))
        else:
            add("Update From Clipboard"
                if item.pinned else "Update From Clipboard (pin it first)",
                "menuUpdateImage:", bool(item.pinned))
        menu.addItem_(NSMenuItem.separatorItem())
        many = len(self._filterTargets_(item))
        add(("Unpin" if item.pinned else "Pin")
            + (" %d Clippings" % many if many > 1 else ""), "menuPin:")
        add("Edit Label\u2026" if item.label else "Label\u2026",
            "menuLabel:")
        add("Delete", "menuDelete:")
        return menu

    def menuCopy_(self, sender):
        self.gridDidActivate_(self._menu_item)

    def menuCopyAlt_(self, sender):
        self.app.copyStringToPasteboard_(self._menu_item.body or "")
        self._announceCopied_(self._menu_item)

    def menuOpen_(self, sender):
        if getattr(self, "_menu_url", None):
            NSWorkspace.sharedWorkspace().openURL_(
                NSURL.URLWithString_(self._menu_url))
        elif self._menu_path:
            NSWorkspace.sharedWorkspace().openURL_(
                NSURL.fileURLWithPath_(self._menu_path))

    def menuPreview_(self, sender):
        if self._menu_path:
            open_in_preview(self._menu_path)

    def menuOpenWith_(self, sender):
        app = self._menu_apps.get(int(sender.tag()))
        if getattr(self, "_menu_url", None):
            open_url_with(self._menu_url, app)
        elif self._menu_path:
            open_with(self._menu_path, app)

    def menuOpenOther_(self, sender):
        """Pick any application, the way the Finder's Other… does."""
        if not (self._menu_path or getattr(self, "_menu_url", None)):
            return
        path, link = self._menu_path, getattr(self, "_menu_url", None)
        self.hide()
        panel = NSOpenPanel.openPanel()
        panel.setTitle_("Choose an application")
        panel.setPrompt_("Open")
        panel.setCanChooseDirectories_(False)
        panel.setAllowsMultipleSelection_(False)
        panel.setTreatsFilePackagesAsDirectories_(False)
        panel.setAllowedFileTypes_(["app"])
        panel.setDirectoryURL_(NSURL.fileURLWithPath_("/Applications"))
        NSApp.activateIgnoringOtherApps_(True)
        if panel.runModal() == 1 and panel.URLs():
            if link:
                open_url_with(link, panel.URLs()[0])
            else:
                open_with(path, panel.URLs()[0])

    def _namedCopy_path_(self, item, path):
        """A copy of `path` named after the clipping, for sending.

        The stored file is named by digest -- 3b9c8109b8ab4b9894c68f0e.png --
        and that is what the person receiving it would see. Copying costs a
        few hundred KB of temporary space and is only done when something is
        actually being sent, never while building the menu.
        """
        if item.kind == "image":
            # _menu_title says "Image  1000 × 506", and the multiplication sign
            # sanitizes to an underscore. The source app and the dimensions
            # make a name worth reading: "Pixelmator Pro 908x360.png".
            name = "%s %dx%d" % (item.app or "Stache", item.width, item.height)
        else:
            name = _menu_title(item)
        name = re.sub(r"[^\w .-]", "_", name)[:40].strip()
        if not name:
            return path
        folder = tempfile.mkdtemp(prefix="stache-share-")
        target = os.path.join(folder, name + os.path.splitext(path)[1])
        try:
            shutil.copy2(path, target)
        except OSError:
            return path
        return target

    def _shareItems_forSend_(self, item, for_send):
        """The clipping as the services want it, or None with a reason already
        on the status line.

        Text goes as a STRING. Every service except AirDrop takes one, and a
        string is what puts the words in the message rather than attaching a
        file containing them. A URL goes as the URL, so the far end gets a link
        it can open. An image is already a file.
        """
        link = item.url()
        if link:
            return [NSURL.URLWithString_(link)]
        if item.kind == "image":
            path = openable_path(item)
            if path:
                if for_send:
                    path = self._namedCopy_path_(item, path)
                return [NSURL.fileURLWithPath_(path)]
        body = item.body or ""
        if not body.strip():
            self._announceStatus_("Nothing to share — this clipping is empty.")
            return None
        return [NSString.stringWithString_(body)]

    def _shareFile_(self, item):
        """The same clipping as a FILE, for AirDrop, which refuses a string.
        Written only when AirDrop is actually chosen."""
        link = item.url()
        if link:
            return [NSURL.URLWithString_(link)]
        path = openable_path(item) if item.kind == "image" else None
        if path is not None:
            return [NSURL.fileURLWithPath_(self._namedCopy_path_(item, path))]
        if path is None:
            body = item.body or ""
            if not body.strip():
                self._announceStatus_("Nothing to share — this clipping is empty.")
                return None
            name = re.sub(r"[^\w .-]", "_", _menu_title(item))[:40].strip()
            folder = tempfile.mkdtemp(prefix="stache-share-")
            path = os.path.join(folder, (name or "clipping") + ".txt")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
        return [NSURL.fileURLWithPath_(path)]

    def menuShare_(self, sender):
        """Perform the chosen service, with the form that service accepts.

        Built by hand rather than with NSSharingServicePicker: the picker takes
        ONE item set for every service, and there is no single form that suits
        them all. A file gives AirDrop what it needs but reaches Mail and
        Messages as an attachment instead of words in the message.
        """
        item = self._menu_item
        service = self._share_services.get(int(sender.tag()))
        if item is None or service is None:
            return
        if getattr(item, "hidden", 0) and not self.app.store.vault.unlock(
                reason="share a hidden clipping"):
            return
        items = (self._shareFile_(item) if service.title() == "AirDrop"
                 else self._shareItems_forSend_(item, True))
        if items is None:
            return
        if not service.canPerformWithItems_(items):
            self._announceStatus_("%s will not take that clipping."
                                  % service.title())
            return
        self._share_delegate = ShareServiceDelegate.alloc().\
            initWithController_label_(self, service.title())
        service.setDelegate_(self._share_delegate)
        NSApp.activateIgnoringOtherApps_(True)
        service.performWithItems_(items)
        # Say what is actually known NOW. Mail takes the clipping, opens its
        # compose window and never calls back at all -- promising an outcome
        # that only some services report meant most shares said nothing. The
        # delegate replaces this line for the ones that do report.
        self._announceStatus_("Opened in %s" % service.title())

    def menuReveal_(self, sender):
        if self._menu_path:
            NSWorkspace.sharedWorkspace().\
                activateFileViewerSelectingURLs_(
                    [NSURL.fileURLWithPath_(self._menu_path)])

    def menuQuickLook_(self, sender):
        """Quick Look, on the card the menu was opened on."""
        item = self._menu_item
        if item is None:
            return
        for index, other in enumerate(self.grid.items()):
            if other.id == item.id:
                self.grid._selectOnly_(index)
                self.grid.setNeedsDisplay_(True)
                break
        self.panel.makeFirstResponder_(self.grid)
        self.grid.toggleQuickLook()

    def menuEdit_(self, sender):
        item = self._menu_item
        if item is None or item.kind not in ("text", "note"):
            return
        # Pinning is what protects a CAPTURE from the retention sweep, so an
        # unpinned clipping cannot usefully be edited. A note is exempt from
        # the sweep already, so the same rule would only be in the way.
        if item.kind == "text" and not item.pinned:
            return
        self.holdOpen()
        self._editor = EditorController.alloc().initWithPicker_item_(self, item)
        self._editor.show()

    def menuUpdateImage_(self, sender):
        """Replace a pinned image with whatever is on the clipboard now.

        This is the other half of "Open in Pixelmator": the round trip used
        to end with a SECOND clipping, because copying the edit back is an
        ordinary pasteboard write and the watcher records it like any other.
        Worse, at card size a small change is invisible, so the pinned
        original looked as though it had been updated when it had not.
        """
        item = self._menu_item
        if item is None or item.kind != "image" or not item.pinned:
            return
        png, width, height = png_from_pasteboard(
            NSPasteboard.generalPasteboard())
        if not png:
            self.holdOpen()
            _alert("No image on the clipboard",
                   "Copy the edited picture first — in most editors that is "
                   "⌘C, or ⇧⌘C for the flattened image — then choose Update "
                   "From Clipboard again.")
            self.releaseHold()
            return
        if self.app.store.replace_image(item.id, png, width, height):
            self.reload()
            self.status.setTextColor_(NSColor.secondaryLabelColor())
            self.status.setStringValue_("Updated from the clipboard")
            self.performSelector_withObject_afterDelay_(
                "_clearStatus:", None, 2.5)

    def menuPin_(self, sender):
        """Pin or unpin — and stay with the clipping when it moves.

        Unpinning re-sorts it out of the front, and if the Pinned filter is
        the one in force it leaves the list altogether.  Since unpinning is
        now the step before deleting, losing sight of the card at exactly
        that moment is the worst possible time, so the filter falls back to
        All and the card stays selected and in view.
        """
        # Like Delete, this acts on the whole selection when the card the
        # menu was opened on is part of one; that card says which way.
        unpinning = bool(self._menu_item.pinned)
        for target in self._filterTargets_(self._menu_item):
            self.app.store.set_pinned(target.id, not unpinning)
        if unpinning and self.currentKind() == "pinned":
            self.selectKindIndex_(0)                    # All
        self.reload()

    def menuLabel_(self, sender):
        """Ask for a label for the clicked clipping; empty removes it."""
        item = self._menu_item
        alert = NSAlert.alloc().init()
        alert.setMessageText_("Label this clipping")
        alert.setInformativeText_(
            "The label shows under the date, is searched, and is never "
            "copied. Labelling pins the clipping. Leave it empty to remove "
            "the label.")
        field = NSTextField.alloc().initWithFrame_(NSMakeRect(0, 0, 280, 24))
        field.setStringValue_(item.label or "")
        alert.setAccessoryView_(field)
        alert.addButtonWithTitle_("Save")
        alert.addButtonWithTitle_("Cancel")
        alert.window().setInitialFirstResponder_(field)
        self.holdOpen()
        try:
            answer = alert.runModal()
        finally:
            self.releaseHold()
        if answer != 1000:
            return
        self.app.store.set_label(item.id, str(field.stringValue() or ""))
        self.reload()

    def menuDelete_(self, sender):
        # The context menu acts on the whole selection when the card it
        # was opened on is part of one.
        chosen = self.grid.selectedItems()
        if self._menu_item not in chosen:
            chosen = [self._menu_item]
        self.gridDidDelete_(chosen)


def openable_path(item):
    """A real file for a clipping, so any application can be pointed at it.

    Images already are files.  Text lives in the database, so it is written
    out to exports/ on demand — a stable name per clipping, rewritten each
    time, rather than a litter of temporary files.
    """
    if item.kind == "image":
        return item.blob_path if item.blob_path and \
            os.path.exists(item.blob_path) else None
    text = item.body or item.preview or ""
    path = export_path(item.id)
    try:
        os.makedirs(EXPORT_DIR, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError:
        return None
    return path


def apps_for(path):
    """Every application that says it can open this file, best first."""
    if not path:
        return []
    urls = NSWorkspace.sharedWorkspace().URLsForApplicationsToOpenURL_(
        NSURL.fileURLWithPath_(path)) or []
    seen, out = set(), []
    for url in urls:
        name = os.path.splitext(os.path.basename(str(url.path())))[0]
        if name not in seen:
            seen.add(name)
            out.append((name, url))
    return out


PIXELMATOR_IDS = ("com.apple.pixelmator", "com.pixelmatorteam.pixelmator.x")


def pixelmator_builds(candidates):
    """The installed Pixelmator Pro builds among `candidates` (name, url),
    each name carrying the build's version, Creator Studio first."""
    out = []
    for name, url in candidates:
        bundle = NSBundle.bundleWithURL_(url)
        if bundle is not None and bundle.bundleIdentifier() in PIXELMATOR_IDS:
            version = bundle.objectForInfoDictionaryKey_(
                "CFBundleShortVersionString")
            out.append(("%s %s" % (name, version) if version else name, url))
    out.sort(key=lambda c: NSBundle.bundleWithURL_(c[1]).bundleIdentifier()
             != PIXELMATOR_IDS[0])
    return out


def apps_for_url(link):
    """Every application that says it can open this LINK, best first —
    browsers, not text editors. Asking with the file the URL was written to
    produced a list of editors, which is how "Open With" came to offer
    Emacs for a web page."""
    if not link:
        return []
    url = NSURL.URLWithString_(link)
    if url is None:
        return []
    urls = NSWorkspace.sharedWorkspace().URLsForApplicationsToOpenURL_(url) or []
    seen, out = set(), []
    for app in urls:
        name = os.path.splitext(os.path.basename(str(app.path())))[0]
        if name not in seen:
            seen.add(name)
            out.append((name, app))
    return out


def open_url_with(link, app_url):
    """Open a link, optionally in one specific application."""
    url = NSURL.URLWithString_(link)
    if url is None:
        return
    if app_url is None:
        NSWorkspace.sharedWorkspace().openURL_(url)
        return
    NSWorkspace.sharedWorkspace().\
        openURLs_withApplicationAtURL_configuration_completionHandler_(
            [url], app_url, NSWorkspaceOpenConfiguration.configuration(), None)


def _default_browser_name(link):
    """Whatever would open this link if it were clicked."""
    if not link:
        return None
    url = NSURL.URLWithString_(link)
    if url is None:
        return None
    app = NSWorkspace.sharedWorkspace().URLForApplicationToOpenURL_(url)
    if app is None:
        return None
    return os.path.splitext(os.path.basename(str(app.path())))[0]


def open_with(path, app_url):
    """Open a clipping with one specific application."""
    if app_url is None:
        NSWorkspace.sharedWorkspace().openURL_(NSURL.fileURLWithPath_(path))
        return
    NSWorkspace.sharedWorkspace().\
        openURLs_withApplicationAtURL_configuration_completionHandler_(
            [NSURL.fileURLWithPath_(path)], app_url,
            NSWorkspaceOpenConfiguration.configuration(), None)


def _default_app_name(path):
    """The application that would open `path` if it were double-clicked."""
    if not path or not os.path.exists(path):
        return None
    url = NSWorkspace.sharedWorkspace().URLForApplicationToOpenURL_(
        NSURL.fileURLWithPath_(path))
    if url is None:
        return None
    return os.path.splitext(os.path.basename(str(url.path())))[0]


def _preview_app():
    return NSWorkspace.sharedWorkspace().\
        URLForApplicationWithBundleIdentifier_("com.apple.Preview")


def open_in_preview(path):
    """Open a clipping in Preview specifically, whatever the default is."""
    open_with(path, _preview_app())


def _human_bytes(n):
    for unit in ("bytes", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%.0f %s" % (n, unit) if unit == "bytes" \
                else "%.1f %s" % (n, unit)
        n /= 1024.0


# ---------------------------------------------------------------------------
# Help
# ---------------------------------------------------------------------------

class EditorController(NSObject):
    """A plain editor for one note or pinned text clipping, saving in place.

    For a CAPTURE the pinned-only restriction is the point rather than a
    limitation: a pinned clipping is exempt from the item cap and the age
    cap, so it is the only kind where editing is not work the
    retention sweep will quietly delete later.

    A NOTE is exempt from all of that by being a note, so it is editable
    whether it is pinned or not — which is the whole idea of typing
    reference text into the window and expecting it to still be there.
    """

    def initWithPicker_item_(self, picker, item):
        self = objc.super(EditorController, self).init()
        if self is None:
            return None
        self.picker = picker
        self.item_id = item.id
        panel = NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
            NSMakeRect(0, 0, 560, 420),
            NSWindowStyleMaskTitled | NSWindowStyleMaskClosable |
            NSWindowStyleMaskResizable | NSWindowStyleMaskUtilityWindow,
            NSBackingStoreBuffered, False)
        panel.setTitle_("Edit clipping")
        panel.setReleasedWhenClosed_(False)
        # NSPanel hides itself whenever the application is not the
        # active one, and this app is an accessory with no Dock icon,
        # so it stops being active at the slightest provocation. The
        # picker has guarded against this since 1.0; these three did
        # not, and would vanish mid-use.
        panel.setHidesOnDeactivate_(False)
        panel.setDelegate_(self)
        panel.setMinSize_(NSMakeSize(360, 240))
        content = panel.contentView()
        size = content.bounds().size

        scroll = NSScrollView.alloc().initWithFrame_(
            NSMakeRect(12, 52, size.width - 24, size.height - 64))
        scroll.setHasVerticalScroller_(True)
        scroll.setBorderType_(2)                       # bezel
        scroll.setAutoresizingMask_(NSViewWidthSizable | NSViewHeightSizable)
        text = NSTextView.alloc().initWithFrame_(scroll.bounds())
        text.setEditable_(True)
        # NSTextView keeps no undo history unless asked: allowsUndo is NO by
        # default, so Cmd-Z reached the view (once there was a menu to match
        # it) and found nothing to undo.
        text.setAllowsUndo_(True)
        text.setRichText_(False)
        text.setFont_(NSFont.monospacedSystemFontOfSize_weight_(12, 0.0))
        text.setString_(item.body or item.preview or "")
        text.setAutoresizingMask_(NSViewWidthSizable)
        scroll.setDocumentView_(text)
        content.addSubview_(scroll)
        self.text = text

        save = NSButton.alloc().initWithFrame_(
            NSMakeRect(size.width - 12 - 96, 12, 96, 30))
        save.setTitle_("Save")
        save.setBezelStyle_(1)
        save.setKeyEquivalent_("\r")
        save.setTarget_(self)
        save.setAction_("save:")
        save.setAutoresizingMask_(NSViewMinXMargin)
        content.addSubview_(save)

        cancel = NSButton.alloc().initWithFrame_(
            NSMakeRect(size.width - 12 - 96 - 8 - 90, 12, 90, 30))
        cancel.setTitle_("Cancel")
        cancel.setBezelStyle_(1)
        cancel.setKeyEquivalent_("\033")               # esc
        cancel.setTarget_(self)
        cancel.setAction_("cancel:")
        cancel.setAutoresizingMask_(NSViewMinXMargin)
        content.addSubview_(cancel)

        self.panel = panel
        return self

    def show(self):
        self.panel.center()
        self.panel.makeKeyAndOrderFront_(None)
        self.panel.makeFirstResponder_(self.text)
        NSApp.activateIgnoringOtherApps_(True)

    def save_(self, sender):
        self.picker.app.store.set_body(self.item_id,
                                       str(self.text.string() or ""))
        self.panel.orderOut_(None)
        self.picker.releaseHold()
        self.picker.reload()

    def cancel_(self, sender):
        self.panel.orderOut_(None)
        self.picker.releaseHold()

    def windowWillClose_(self, note):
        self.picker.releaseHold()


class HelpTextView(NSTextView):
    """The help text, which answers the zoom keys like a document would.

    NSTextView only scales for a real text system; this is a read-only
    display, so the keys are caught here and the body is rebuilt at the new
    size instead. Rebuilding rather than applying a view-wide scale keeps
    the monospaced key names crisp.
    """

    controller = None

    def keyDown_(self, event):
        if (event.modifierFlags() & NSEventModifierFlagCommand
                and self.controller is not None):
            char = (event.charactersIgnoringModifiers() or "")
            if char in ("+", "="):
                self.controller.zoomIn()
                return
            if char in ("-", "_"):
                self.controller.zoomOut()
                return
            if char == "0":
                self.controller.zoomReset()
                return
        objc.super(HelpTextView, self).keyDown_(event)


HELP_INTRO = (
    "Stache keeps everything you copy — text and pictures alike — with the "
    "time you copied it and the app you copied it from, and hands any of it "
    "back when you press the hotkey.\n\n"
    "The name is the joke. A stache is where you stash things, and the two "
    "words sound identical, so Stache is the place your clipboard gets "
    "stashed and recalled from. The moustaches on the icon are that pun made "
    "visible — and the Olde English S is my own lettering."
)

HELP_SECTIONS = (
    ("Getting it open", (
        ("%s", "open the picker from anywhere"),
        ("Save location", "a second hotkey, ⌃⌥⌘L by default (change it "
                          "in Preferences → Save location), saves the front "
                          "Finder window's folder under a name you give it, "
                          "as a line in ~/.go_locations in goclaude's format. "
                          "The `go` tool in Terminal and GoBrowser.app read "
                          "that same file. A name already there is refused"),
        ("Automation", "the first time, macOS asks to let Stache control "
                       "Finder (System Settings → Privacy & Security → "
                       "Automation). If denied, nothing is saved and Stache "
                       "says so; everything else keeps working"),
        ("Open With", "Stache is in Finder's Open With list for images and "
                      "text files only: opening one puts it in the history "
                      "and on the clipboard"),
    )),
    ("Choosing a clipping", (
        ("click", "copy it and close — this is the whole point"),
        ("⌥click", "select it without copying, to look without disturbing "
                   "the clipboard"),
        ("↵", "copy the selected clipping and close"),
        ("← → ↑ ↓", "move the selection"),
        ("Space", "Quick Look the selected clipping — text or image. The arrow keys keep working, and the preview follows them"),
        ("⌫", "delete the selected clipping for good — refused while it is "
                "pinned, so unpin it first"),
        ("right-click", "Quick Look · Copy · Open · Open With ▸ · Reveal in Finder · "
                        "Share ▸ · Pin · Delete"),
        ("⌘0", "put the picker back where it calculated it belonged, "
                "forgetting where it was dragged"),
        ("esc", "close, clipboard untouched"),
    )),
    ("Sending a clipping somewhere", (
        ("Share ▸", "a submenu of everything macOS can send this clipping "
                    "to: AirDrop, Mail, Messages, Notes, Freeform, Journal, "
                    "Reminders, and Add to Reading List when it is a link. "
                    "What appears depends on what the clipping is"),
        ("AirDrop", "the fastest way to a device in the room — another Mac, an "
                    "iPhone, an iPad — and it needs no address, no account and "
                    "no network beyond the two devices seeing each other. It "
                    "does need the other device awake, unlocked and "
                    "discoverable. If nobody appears in the sheet, that is why"),
        ("the others", "Mail and Messages reach a person rather than a device, "
                       "work at any distance, and leave a record you can find "
                       "later. Notes, Freeform, Journal and Reminders keep the "
                       "clipping on this Mac but put it somewhere it belongs. "
                       "All of them are slower than AirDrop and most want an "
                       "account set up"),
        ("what is actually sent", "each service is given the form it accepts. "
                                  "A URL goes as the link, so the far end can "
                                  "open it. An image goes as its picture. Text "
                                  "goes as TEXT to Mail, Messages and the "
                                  "rest, so the words are in the message — but "
                                  "as a .txt file to AirDrop, which is the one "
                                  "service that refuses a plain string"),
        ("hidden clippings", "Touch ID is asked for again before sending. The "
                             "menu is reachable while the vault is open, and "
                             "sending one off this Mac is exactly what the "
                             "lock is for"),
        ("did it work", "the status line says the clipping was handed over, "
                        "naming the service. Some services report back when "
                        "the transfer itself finishes and the line then says "
                        "sent or cancelled; Mail and others never report at "
                        "all, so handing over is the most that can be said"),
    )),
    ("Finding one", (
        ("just type", "it goes to the search field"),
        ("safari", "everything copied out of Safari"),
        ("today", "also yesterday, this week, last week, this month"),
        ("aug", "or august, or friday"),
        ("8/28", "or 2026-08-28, or 2026, or 12:55 pm"),
        ("[ ALL ] / Pinned / Notes / Images / Text / URL / Hidden",
         "the seven built-in filters, in that order. They are always there "
         "and cannot be removed"),
        ("the numbers", "each filter says how many clippings it holds, and "
                         "does not move as you type — how many the search "
                         "left is in the status line instead. [ ALL ] shows "
                         "no number: counting the hidden ones would "
                         "contradict the list under it, and leaving them out "
                         "would not be all"),
        ("⌘⇧F", "keep whatever is in the search field as a filter of its own, "
                 "under a name you choose. It is APPENDED after the seven "
                 "built-in filters, and so is every one after it, in the order "
                 "you made them. Selecting that filter and typing searches "
                 "WITHIN it. Empty the field, select the filter and press ⌘⇧F "
                 "again to remove it — the clippings stay"),
        ("too many to fit", "the whole row becomes one popup menu, carrying "
                             "the same filters and the same counts. It is the "
                             "room that decides, not the number, so a wide "
                             "strip holds far more than a column"),
    )),
    ("Notes", (
        ("⌘N", "write a note. It is an ordinary clipping you typed rather "
                "than copied, so it searches, pins, filters and previews "
                "like any other"),
        ("kept", "notes are exempt from the item limit and the age limit "
                  "whether pinned or not, and never show an expiry "
                  "countdown. Reference text that vanished after thirty "
                  "unread days would be no use to anybody"),
        ("Edit…", "a note can be edited without pinning it first"),
    )),
    ("Hiding one", (
        ("⌘H", "hide the selected clippings. They vanish from every list, "
                "every count and every search — not greyed out, absent"),
        ("Hidden", "the filter that shows them, behind Touch ID. It locks "
                    "again the moment the picker closes"),
        ("⌘H again", "under the Hidden filter, puts them back in the open"),
        ("what is sealed", "the text, the preview, the picture and the "
                            "thumbnail are encrypted; the source app is "
                            "cleared and the fingerprint randomised. "
                            "Copying the database gets an attacker nothing"),
        ("what is not", "the key is a file in Application Support, readable "
                         "only by you. Touch ID guards this window, not the "
                         "key — anything already running as you could read "
                         "it. Said plainly so the padlock is not read as "
                         "more than it is"),
    )),
    ("Changing one", (
        ("Open", "a link opens in your browser; anything else opens as a "
                 "file, in whichever application handles it"),
        ("Edit…", "rewrite a PINNED text clipping in place. Only pinned "
                  "ones: an unpinned clipping is subject to the item and "
                  "age limits, so the edit would not last"),
        ("Update From Clipboard",
         "replace a PINNED image with whatever is on the clipboard — the "
         "other half of opening it in an editor. Copying an edit back on "
         "its own makes a NEW clipping instead, leaving the original pinned"),
        ("edited", "appears beside the date once a clipping has been "
                   "changed, so a card never claims to be a verbatim "
                   "capture when it is not"),
    )),
    ("Keeping things", (
        ("kept alive", "the age limit counts from the last time you used a "
                       "clipping, so anything you keep reaching for never "
                       "ages out; a card in the last tenth of its life says "
                       "so in red"),
        ("Label", "right-click, Label... puts a few words under the date; "
                 "searched, never copied, and it pins the clipping, which "
                 "then also survives trimming if unpinned"),
        ("Pin", "pinned clippings sort first and survive the item limit, "
                "and the age limit — and cannot be deleted at "
                "all until they are unpinned"),
        ("⇧click / ⌘click", "select a range, or add and remove one card at "
                            "a time; ⌫ then deletes all of them"),
        ("deleting", "there is deliberately no Clear History. Select the "
                     "clippings you want gone and press ⌫, or right-click "
                     "and choose Delete; a pinned clipping must be unpinned "
                     "first. To trim the history in bulk, lower Keep at "
                     "most or Delete after in Preferences"),
        ("⌘+ / ⌘− / ⌘0", "in this window: bigger text, smaller text, "
                            "back to normal"),
        ("drag to resize", "pull the strip's top edge up or down, or the "
                           "column's side in or out, up to the edges of the "
                           "screen: the cards grow or shrink with it, and "
                           "the size is kept for this Mac. ⌘0 or picking a "
                           "card size in Preferences goes back to the preset"),
        ("Strip / Column / Grid",
         "a row along the bottom, a column up the left edge, or a window of "
         "rows. Drag any of them anywhere and resize them — the place is "
         "remembered, and ⌘0 undoes it"),
        ("updating", "quit Stache before replacing it. The LaunchAgent "
                     "does not relaunch after a clean quit, but killing it "
                     "counts as a crash and brings the old copy back — so a "
                     "new version can appear not to install at all"),
        ("Preferences", "card size, layout, strip width, hotkey, how much "
                        "history to keep, oldest-first reading order, open at "
                        "login"),
        ("in the shell", "`stache` lists it, `stache copy 3` recalls it"),
    )),
    ("What is never recorded", (
        ("passwords", "anything a password manager copies is flagged and "
                      "skipped"),
        ("paused", "whatever arrives while Pause Capturing is on"),
        ("its own writes", "picking a clipping does not make a copy of it"),
    )),
)


class HelpController(NSObject):
    """A plain window of prose and key bindings.

    Deliberately a window rather than an overlay on the picker: the strip is
    one card tall, and help that has to be scrolled in a letterbox is help
    nobody reads.
    """

    def initWithApp_(self, app):
        self = objc.super(HelpController, self).init()
        if self is None:
            return None
        self.app = app
        self._build()
        return self

    def _build(self):
        panel = NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
            NSMakeRect(0, 0, 620, 640),
            NSWindowStyleMaskTitled | NSWindowStyleMaskClosable |
            NSWindowStyleMaskResizable | NSWindowStyleMaskUtilityWindow,
            NSBackingStoreBuffered, False)
        panel.setTitle_("About Stache")
        panel.setDelegate_(self)
        panel.setReleasedWhenClosed_(False)
        # NSPanel hides itself whenever the application is not the
        # active one, and this app is an accessory with no Dock icon,
        # so it stops being active at the slightest provocation. The
        # picker has guarded against this since 1.0; these three did
        # not, and would vanish mid-use.
        panel.setHidesOnDeactivate_(False)
        panel.setMinSize_(NSMakeSize(460, 360))

        scroll = NSScrollView.alloc().initWithFrame_(
            panel.contentView().bounds())
        scroll.setHasVerticalScroller_(True)
        scroll.setAutoresizingMask_(NSViewWidthSizable | NSViewHeightSizable)
        scroll.setDrawsBackground_(True)

        text = HelpTextView.alloc().initWithFrame_(scroll.bounds())
        text.controller = self
        text.setEditable_(False)
        text.setSelectable_(True)
        text.setAutoresizingMask_(NSViewWidthSizable)
        text.setTextContainerInset_(NSMakeSize(24, 22))
        text.textStorage().setAttributedString_(self._body())
        scroll.setDocumentView_(text)
        panel.contentView().addSubview_(scroll)
        self.panel = panel
        self.text = text

    def windowWillClose_(self, note):
        picker = getattr(self.app, "picker", None) if self.app else None
        if picker is not None:
            picker.releaseHold()

    def scale(self):
        try:
            return max(0.6, min(2.5, int(pref(DEF_HELP_SCALE)) / 100.0))
        except (TypeError, ValueError):
            return 1.0

    def zoomIn(self):
        self._setScale_(int(pref(DEF_HELP_SCALE)) + 10)

    def zoomOut(self):
        self._setScale_(int(pref(DEF_HELP_SCALE)) - 10)

    def zoomReset(self):
        self._setScale_(100)

    def _setScale_(self, percent):
        percent = max(60, min(250, int(percent)))
        if percent == pref(DEF_HELP_SCALE):
            return
        set_pref(DEF_HELP_SCALE, percent)
        # Rebuilt rather than scaled: every run carries its own font, and a
        # view-wide scale factor would blur the monospaced key names.
        self.text.textStorage().setAttributedString_(self._body())

    def _body(self):
        from Foundation import NSMutableAttributedString
        z = self.scale()
        body = NSMutableAttributedString.alloc().init()

        def add(string, font, colour, space_after=0.0, indent=0.0):
            para = NSMutableParagraphStyle.alloc().init()
            para.setParagraphSpacing_(space_after)
            para.setHeadIndent_(indent)
            para.setFirstLineHeadIndent_(indent)
            para.setLineSpacing_(1.5)
            body.appendAttributedString_(
                NSAttributedString.alloc().initWithString_attributes_(
                    string, {NSFontAttributeName: font,
                             NSForegroundColorAttributeName: colour,
                             NSParagraphStyleAttributeName: para}))

        add("Stache %s\n" % APP_VERSION,
            NSFont.boldSystemFontOfSize_(22 * z), NSColor.labelColor(), 4)
        add("clipboard history for macOS\n\n",
            NSFont.systemFontOfSize_(13 * z), NSColor.secondaryLabelColor(), 10)
        add(HELP_INTRO + "\n\n",
            NSFont.systemFontOfSize_(13 * z), NSColor.labelColor(), 14)

        chord = hotkey_label(pref(DEF_HOTKEY_CODE), pref(DEF_HOTKEY_MODS))
        for heading, rows in HELP_SECTIONS:
            if APP_STORE:
                rows = tuple(r for r in rows
                             if r[0] not in ("Save location", "Automation"))
            add(heading + "\n",
                NSFont.boldSystemFontOfSize_(14 * z), NSColor.labelColor(), 6)
            for key, meaning in rows:
                add((key % chord if "%s" in key else key) + "\n",
                    NSFont.monospacedSystemFontOfSize_weight_(12 * z, 0.3),
                    NSColor.labelColor(), 0, 0)
                add(meaning + "\n",
                    NSFont.systemFontOfSize_(12.5 * z),
                    NSColor.secondaryLabelColor(), 8, 22)
            add("\n", NSFont.systemFontOfSize_(6 * z), NSColor.labelColor(), 6)

        add("Clippings live in ~/Library/Application Support/Stache — a "
            "SQLite index, and one ordinary PNG per picture. Nothing leaves "
            "this Mac.\n\n"
            "© 2026 Tim McCoy.",
            NSFont.systemFontOfSize_(11.5 * z), NSColor.tertiaryLabelColor())
        return body

    def show(self):
        self.text.textStorage().setAttributedString_(self._body())
        self.panel.center()
        self.panel.makeKeyAndOrderFront_(None)
        NSApp.activateIgnoringOtherApps_(True)


# ---------------------------------------------------------------------------
# Preferences
# ---------------------------------------------------------------------------

class PrefsController(NSObject):
    """Hotkey, retention and login item, in one small panel."""

    def initWithApp_(self, app):
        self = objc.super(PrefsController, self).init()
        if self is None:
            return None
        self.app = app
        self._monitor = None
        self._chord = None      # (code, mods) recorded but not yet saved
        self._loc_chord = None  # same, for the Save-location chord
        self._build()
        return self

    def _build(self):
        """One column of rows, laid out from the top down.

        The measurements are derived rather than typed: adding a row used to
        mean nudging every number under it, and the Clear button ended up at
        y = -8, below the bottom edge of the panel.
        """
        rows = 15
        height = TOP_PAD + rows * ROW_H + BOTTOM_PAD
        panel = NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
            NSMakeRect(0, 0, PREFS_W, height),
            NSWindowStyleMaskTitled | NSWindowStyleMaskClosable |
            NSWindowStyleMaskUtilityWindow,
            NSBackingStoreBuffered, False)
        panel.setTitle_("Stache Preferences")
        panel.setDelegate_(self)
        panel.setReleasedWhenClosed_(False)
        # NSPanel hides itself whenever the application is not the
        # active one, and this app is an accessory with no Dock icon,
        # so it stops being active at the slightest provocation. The
        # picker has guarded against this since 1.0; these three did
        # not, and would vanish mid-use.
        panel.setHidesOnDeactivate_(False)
        view = panel.contentView()

        def row(n):
            """The baseline of row n, counting from the top."""
            return height - TOP_PAD - (n + 1) * ROW_H

        view.addSubview_(_right_label("Card size:", row(0) + 5))
        self.card_menu = NSPopUpButton.alloc().initWithFrame_pullsDown_(
            NSMakeRect(FIELD_X, row(0), 176, 26), False)
        self.card_menu.addItemsWithTitles_(
            ["Large", "Medium", "Small", "Custom"])
        self.card_menu.setTarget_(self)
        self.card_menu.setAction_("stage:")
        view.addSubview_(self.card_menu)
        # Custom's width and height, live only while Custom is chosen.
        self.custom_w = NSTextField.alloc().initWithFrame_(
            NSMakeRect(FIELD_X + 188, row(0) + 2, 48, 22))
        self.custom_h = NSTextField.alloc().initWithFrame_(
            NSMakeRect(FIELD_X + 188 + 48 + 20, row(0) + 2, 48, 22))
        for field in (self.custom_w, self.custom_h):
            field.setTarget_(self)
            field.setAction_("stage:")
            view.addSubview_(field)
        view.addSubview_(_plain("\u00d7", FIELD_X + 188 + 48 + 5,
                                row(0) + 4, 14))
        view.addSubview_(_plain("points", FIELD_X + 188 + 48 + 20 + 48 + 6,
                                row(0) + 4, 60))

        view.addSubview_(_right_label("Layout:", row(1) + 5))
        self.layout_menu = NSPopUpButton.alloc().initWithFrame_pullsDown_(
            NSMakeRect(FIELD_X, row(1), 160, 26), False)
        self.layout_menu.addItemsWithTitles_(["Strip", "Column", "Grid"])
        self.layout_menu.setTarget_(self)
        self.layout_menu.setAction_("stage:")
        view.addSubview_(self.layout_menu)
        view.addSubview_(_plain("one row, above the Dock", FIELD_X + 168,
                                row(1) + 5, 180))

        view.addSubview_(_right_label("Strip size:", row(2) + 4))
        self.strip_pct = NSTextField.alloc().initWithFrame_(
            NSMakeRect(FIELD_X, row(2) + 2, 70, 22))
        self.strip_pct.setTarget_(self)
        self.strip_pct.setAction_("stage:")
        view.addSubview_(self.strip_pct)
        view.addSubview_(_plain("% of the screen (wide, or tall in a column)",
                                FIELD_X + 78,
                                row(2) + 4, 290))

        view.addSubview_(_right_label("Hotkey:", row(3) + 5))
        self.hotkey_button = NSButton.alloc().initWithFrame_(
            NSMakeRect(FIELD_X, row(3), 160, 28))
        self.hotkey_button.setBezelStyle_(1)
        self.hotkey_button.setTarget_(self)
        self.hotkey_button.setAction_("recordHotkey:")
        view.addSubview_(self.hotkey_button)
        view.addSubview_(_plain("click, then press the chord",
                                FIELD_X + 168, row(3) + 5, 180))

        loc_label = _right_label("Save location:", row(4) + 5)
        view.addSubview_(loc_label)
        self.loc_button = NSButton.alloc().initWithFrame_(
            NSMakeRect(FIELD_X, row(4), 160, 28))
        self.loc_button.setBezelStyle_(1)
        self.loc_button.setTarget_(self)
        self.loc_button.setAction_("recordLocationHotkey:")
        view.addSubview_(self.loc_button)
        loc_note = _plain("front Finder window, for go",
                          FIELD_X + 168, row(4) + 5, 180)
        view.addSubview_(loc_note)
        if APP_STORE:                    # no Finder access in the sandbox
            for hidden in (loc_label, self.loc_button, loc_note):
                hidden.setHidden_(True)

        view.addSubview_(_right_label("Keep at most:", row(5) + 4))
        self.max_items = NSTextField.alloc().initWithFrame_(
            NSMakeRect(FIELD_X, row(5) + 2, 70, 22))
        self.max_items.setTarget_(self)
        self.max_items.setAction_("stage:")
        view.addSubview_(self.max_items)
        view.addSubview_(_plain("items  (0 = no limit)", FIELD_X + 78,
                                row(5) + 4, 190))

        view.addSubview_(_right_label("Delete after:", row(6) + 4))
        self.max_days = NSTextField.alloc().initWithFrame_(
            NSMakeRect(FIELD_X, row(6) + 2, 70, 22))
        self.max_days.setTarget_(self)
        self.max_days.setAction_("stage:")
        view.addSubview_(self.max_days)
        view.addSubview_(_plain("days  (0 = never)", FIELD_X + 78,
                                row(6) + 4, 190))

        self.capture_images = _switch(
            "Capture images as well as text", row(7) + 4,
            self, "stage:")
        view.addSubview_(self.capture_images)


        self.oldest_first = _switch(
            "Show oldest first (reading order)", row(8) + 4,
            self, "stage:")
        view.addSubview_(self.oldest_first)

        view.addSubview_(_right_label("Background:", row(9) + 4))
        # 3 x 3 swatches: the eight colours round the edge, "none"
        # (transparent) in the middle; System is a button of its own.
        self.bg_swatches = {}
        layout = ["black", "white", "gray",
                  "red", "none", "orange",
                  "yellow", "green", "blue"]
        for n, name in enumerate(layout):
            r, c = divmod(n, 3)
            b = NSButton.alloc().initWithFrame_(
                NSMakeRect(FIELD_X + c * 36, row(9 + r) + 2, 28, 28))
            b.setBordered_(False)
            b.setWantsLayer_(True)
            b.setTitle_("")
            b.setTarget_(self)
            b.setAction_("pickSwatch:")
            b.setToolTip_("None (transparent)" if name == "none" else
                          dict((k, l) for k, l, _c in BG_COLORS)[name])
            layer = b.layer()
            layer.setCornerRadius_(5)
            if name == "none":
                # A red X: no colour at all.
                b.setAttributedTitle_(NSAttributedString.alloc()
                                      .initWithString_attributes_(
                    "\u2715", {
                        NSForegroundColorAttributeName: NSColor.systemRedColor(),
                        NSFontAttributeName: NSFont.boldSystemFontOfSize_(18),
                        NSParagraphStyleAttributeName: _para(alignment=1),
                    }))
            else:
                rgb = dict((k, c3) for k, _l, c3 in BG_COLORS)[name]
                layer.setBackgroundColor_(
                    NSColor.colorWithSRGBRed_green_blue_alpha_(
                        rgb[0], rgb[1], rgb[2], 1.0).CGColor())
            self.bg_swatches[name] = b
            view.addSubview_(b)
        self.bg_system = NSButton.alloc().initWithFrame_(
            NSMakeRect(FIELD_X + 3 * 36 + 12, row(10) + 2, 120, 26))
        self.bg_system.setTitle_("System color")
        self.bg_system.setBezelStyle_(1)
        self.bg_system.setTarget_(self)
        self.bg_system.setAction_("pickSwatch:")
        view.addSubview_(self.bg_system)

        view.addSubview_(_right_label("Shade:", row(12) + 4))
        self.bg_shade = NSSlider.alloc().initWithFrame_(
            NSMakeRect(FIELD_X, row(12) + 2, 176, 22))
        self.bg_shade.setMinValue_(-100)
        self.bg_shade.setMaxValue_(100)
        self.bg_shade.setContinuous_(True)
        self.bg_shade.setTarget_(self)
        self.bg_shade.setAction_("pickBackground:")
        view.addSubview_(self.bg_shade)
        view.addSubview_(_plain("darker \u2194 lighter", FIELD_X + 184,
                                row(12) + 4, 120))

        self.login_item = _switch(
            "Open Stache at login", row(13) + 4, self, "stage:")
        view.addSubview_(self.login_item)

        # There is deliberately no Clear History: one click from deleting
        # everything unpinned was too close. Deleting is a choice of
        # clippings, and this says how.
        self.delete_note = NSTextField.alloc().initWithFrame_(
            NSMakeRect(20, BUTTONS_H + 4, 360, 40))
        self.delete_note.setStringValue_(
            "To delete clippings, select them in the picker and press \u232b "
            "(\u21e7click or \u2318click selects several). A pinned "
            "clipping must be unpinned first.")
        self.delete_note.setEditable_(False)
        self.delete_note.setBordered_(False)
        self.delete_note.setDrawsBackground_(False)
        self.delete_note.setFont_(NSFont.systemFontOfSize_(11))
        self.delete_note.setTextColor_(NSColor.secondaryLabelColor())
        self.delete_note.setLineBreakMode_(0)             # wrap
        view.addSubview_(self.delete_note)

        version = _plain("Stache %s" % APP_VERSION, PREFS_W - 130,
                         BUTTONS_H + 14, 110)
        version.setAlignment_(1)
        version.setTextColor_(NSColor.tertiaryLabelColor())
        view.addSubview_(version)

        self.save_button = NSButton.alloc().initWithFrame_(
            NSMakeRect(PREFS_W - 20 - 84, 14, 84, 30))
        self.save_button.setTitle_("Save")
        self.save_button.setBezelStyle_(1)
        self.save_button.setKeyEquivalent_("\r")
        self.save_button.setTarget_(self)
        self.save_button.setAction_("save:")
        view.addSubview_(self.save_button)
        self.cancel_button = NSButton.alloc().initWithFrame_(
            NSMakeRect(PREFS_W - 20 - 84 - 92, 14, 84, 30))
        self.cancel_button.setTitle_("Cancel")
        self.cancel_button.setBezelStyle_(1)
        self.cancel_button.setKeyEquivalent_("\x1b")
        self.cancel_button.setTarget_(self)
        self.cancel_button.setAction_("cancel:")
        view.addSubview_(self.cancel_button)

        self.panel = panel

    DISPLAY_KEYS = (DEF_LAYOUT, DEF_CARD_SIZE, DEF_CUSTOM_W, DEF_CUSTOM_H,
                    DEF_STRIP_PCT, DEF_STRIP_H, DEF_COLUMN_W, DEF_BG, DEF_BG_SHADE,
                    DEF_STRIP_FRAME, DEF_COLUMN_FRAME)

    def show(self):
        self._chord = None
        self._loc_chord = None
        self._saved = False
        # What the picker looked like on the way in: Cancel and the close
        # button put it back, since the display changes apply as you go.
        self._snapshot = {k: defaults().objectForKey_(k)
                          for k in self.DISPLAY_KEYS}
        self.refresh()
        # The shade slider always starts at zero.
        # The shade already applied is kept: it becomes the colour itself,
        # and the slider shades from there.
        rgb = bg_base_rgb(str(pref(DEF_BG)))
        if rgb is not None and int(pref(DEF_BG_SHADE)) != 0:
            r, g, b = shade_rgb(rgb, pref(DEF_BG_SHADE))
            set_pref(DEF_BG, "rgb:%.4f,%.4f,%.4f" % (r, g, b))
            set_pref(DEF_BG_SHADE, 0)
        self.bg_shade.setIntegerValue_(0)
        self._selectBackground(str(pref(DEF_BG)))
        self.panel.center()
        self.panel.makeKeyAndOrderFront_(None)
        NSApp.activateIgnoringOtherApps_(True)

    def refresh(self):
        self._showChord()
        self.max_items.setStringValue_(str(pref(DEF_MAX_ITEMS)))
        self.max_days.setStringValue_(str(pref(DEF_MAX_DAYS)))
        self.capture_images.setState_(1 if pref(DEF_CAPTURE_IMAGES) else 0)
        self.oldest_first.setState_(1 if pref(DEF_OLDEST_FIRST) else 0)
        self.login_item.setState_(1 if login_item_enabled() else 0)
        self.layout_menu.selectItemAtIndex_(
            {"strip": 0, "column": 1, "grid": 2}.get(pref(DEF_LAYOUT), 0))
        # Each choice says how big it is. Custom's own entry follows what is
        # typed beside it, so the menu never disagrees with the fields.
        self.custom_w.setStringValue_(str(card_dims("custom")[0]))
        self.custom_h.setStringValue_(str(card_dims("custom")[1]))
        self._titleCardMenu()
        self.card_menu.selectItemAtIndex_(
            {"large": 0, "medium": 1, "small": 2, "custom": 3}.get(
                card_size_name(), 0))
        self.custom_w.setEnabled_(card_size_name() == "custom")
        self.custom_h.setEnabled_(card_size_name() == "custom")
        self.strip_pct.setStringValue_(str(pref(DEF_STRIP_PCT)))
        self.strip_pct.setEnabled_(pref(DEF_LAYOUT) != "grid")
        self._selectBackground(str(pref(DEF_BG)))
        self.bg_shade.setIntegerValue_(pref(DEF_BG_SHADE))

    @objc.python_method
    def _selectBackground(self, name):
        """Mark the chosen swatch (or System) and remember the choice."""
        valid = ("", "none") + tuple(k for k, _l, _c in BG_COLORS)
        kept = name.startswith("rgb:") and bg_base_rgb(name) is not None
        self._bg_name = name if (name in valid or kept) else ""
        for key, b in self.bg_swatches.items():
            on = key == self._bg_name
            b.layer().setBorderWidth_(3 if on else 1)
            b.layer().setBorderColor_(
                (NSColor.controlAccentColor() if on
                 else NSColor.separatorColor()).CGColor())
        self.bg_system.setState_(1 if self._bg_name == "" else 0)
        self.bg_shade.setEnabled_(self._bg_name not in ("", "none"))

    def pickSwatch_(self, sender):
        name = ""
        for key, b in self.bg_swatches.items():
            if b is sender:
                name = key
        # A new colour starts fresh: it becomes the colour, and the slider
        # shades it from zero.
        self.bg_shade.setIntegerValue_(0)
        self._selectBackground(name)
        self._applyLive()

    def pickBackground_(self, sender):
        """The shade slider."""
        self._applyLive()

    def _titleCardMenu(self):
        titles = []
        for label, name in (("Large", "large"), ("Medium", "medium"),
                            ("Small", "small")):
            w, h = card_dims(name)
            titles.append("%s (%d \u00d7 %d)" % (label, w, h))
        titles.append("Custom (%s \u00d7 %s)" % (
            self.custom_w.stringValue() or "?",
            self.custom_h.stringValue() or "?"))
        for index, title in enumerate(titles):
            self.card_menu.itemAtIndex_(index).setTitle_(title)

    def _showChord(self):
        code, mods = self._chord or (pref(DEF_HOTKEY_CODE),
                                     pref(DEF_HOTKEY_MODS))
        self.hotkey_button.setTitle_(hotkey_label(code, mods))
        code, mods = self._loc_chord or (pref(DEF_LOC_CODE),
                                         pref(DEF_LOC_MODS))
        self.loc_button.setTitle_(hotkey_label(code, mods))

    # -- actions ----------------------------------------------------------

    def stage_(self, sender):
        """A control changed.  Nothing is applied until Save; the only
        thing that follows a control live is whether strip width means
        anything for the layout now chosen."""
        self.strip_pct.setEnabled_(
            self.layout_menu.indexOfSelectedItem() != 2)
        custom = self.card_menu.indexOfSelectedItem() == 3
        self.custom_w.setEnabled_(custom)
        self.custom_h.setEnabled_(custom)
        self._titleCardMenu()
        self._applyLive()

    def recordHotkey_(self, sender):
        self.recordChord(sender, "_chord")

    def recordLocationHotkey_(self, sender):
        self.recordChord(sender, "_loc_chord")

    @objc.python_method
    def recordChord(self, button, slot):
        if self._monitor is not None:
            return
        button.setTitle_("Press a chord…")

        def handler(event):
            mods = carbon_mods(event.modifierFlags())
            code = int(event.keyCode())
            if event.keyCode() in (54, 55, 56, 57, 58, 59, 60, 61, 62, 63):
                return None                       # a modifier on its own
            NSEvent.removeMonitor_(self._monitor)
            self._monitor = None
            if mods == 0:
                # A bare key would be claimed system-wide and swallowed from
                # every app on the Mac.  Refuse rather than break the keyboard.
                self._showChord()
                _alert("That chord needs a modifier",
                       "Hold at least one of ⌃ ⌥ ⇧ ⌘ along with the key. "
                       "A hotkey with no modifier would be taken away from "
                       "every other app.")
                return None
            other = self._loc_chord or (pref(DEF_LOC_CODE), pref(DEF_LOC_MODS))
            mine = self._chord or (pref(DEF_HOTKEY_CODE), pref(DEF_HOTKEY_MODS))
            if (code, mods) == (other if slot == "_chord" else mine):
                self._showChord()
                _alert("That chord is already in use",
                       "Stache's two hotkeys need different chords.")
                return None
            setattr(self, slot, (code, mods))   # applied by Save
            self._showChord()
            return None

        self._monitor = NSEvent.addLocalMonitorForEventsMatchingMask_handler_(
            NSEventMaskKeyDown, handler)

    def windowWillClose_(self, note):
        # Closing by any route but Save discards what was staged, so the
        # panel never reopens showing an edit that was not applied.
        # The display settings applied live; unless Save was pressed, put
        # them back as they were when Preferences opened.
        snap = getattr(self, "_snapshot", None)
        if snap is not None and not getattr(self, "_saved", True):
            changed = False
            for k, v in snap.items():
                now = defaults().objectForKey_(k)
                if now != v:
                    # Writing a default's own value is not a change.
                    if (now if now is not None else DEFAULTS.get(k)) != (
                            v if v is not None else DEFAULTS.get(k)):
                        changed = True
                    if v is None:
                        defaults().removeObjectForKey_(k)
                    else:
                        defaults().setObject_forKey_(v, k)
            if changed:
                apply_card_size()
                self.app.rebuildPicker()
        self._snapshot = None
        if self._monitor is not None:
            NSEvent.removeMonitor_(self._monitor)
            self._monitor = None
        self._chord = None
        self._loc_chord = None
        self.refresh()
        picker = getattr(self.app, "picker", None) if self.app else None
        if picker is not None:
            picker.releaseHold()

    @objc.python_method
    def _applyDisplay(self, cw, ch, percent):
        """Layout, card size, strip width and background: the settings the
        picker shows.  Applied as they are chosen, so the picker behind this
        panel is the preview; returns whether the picker needs rebuilding."""
        layout = ("strip", "column", "grid")[
            max(0, min(2, self.layout_menu.indexOfSelectedItem()))]
        card = ("large", "medium", "small", "custom")[
            max(0, min(3, self.card_menu.indexOfSelectedItem()))]
        was = (card_size_name(), card_dims("custom"), pref(DEF_LAYOUT))
        set_pref(DEF_CUSTOM_W, cw)
        set_pref(DEF_CUSTOM_H, ch)
        set_pref(DEF_CARD_SIZE, card)
        set_pref(DEF_LAYOUT, layout)
        now = (card, card_dims("custom"), layout)
        # Custom's measurements only matter while Custom is in use.
        resized = card != was[0] or (card == "custom" and now[1] != was[1])
        rebuild = layout != was[2] or resized
        if resized:
            # Choosing a preset starts again from it: a size dragged out
            # under the old preset would otherwise outrank the new one.
            set_pref(DEF_STRIP_H, 0)
            set_pref(DEF_COLUMN_W, 0)
        if resized or layout != was[2]:
            apply_card_size()
        if resized:
            # The strip's height is a function of the card height, so the
            # frame saved at the old size no longer describes this panel.
            defaults().removeObjectForKey_(DEF_STRIP_FRAME)
            defaults().removeObjectForKey_(DEF_COLUMN_FRAME)
        if percent != pref(DEF_STRIP_PCT):
            set_pref(DEF_STRIP_PCT, percent)
            # Forget the remembered frame so the new width is used.
            defaults().removeObjectForKey_(DEF_STRIP_FRAME)
        if layout != pref(DEF_LAYOUT):
            set_pref(DEF_LAYOUT, layout)
        bg = self._bg_name
        shade = int(self.bg_shade.integerValue())
        if bg != str(pref(DEF_BG)) or shade != pref(DEF_BG_SHADE):
            set_pref(DEF_BG, bg)
            set_pref(DEF_BG_SHADE, shade)
            rebuild = True
        return rebuild

    def _applyLive(self):
        """Apply the display settings now and redraw the picker."""
        try:
            cw = max(CUSTOM_W_RANGE[0], min(CUSTOM_W_RANGE[1],
                                            int(self.custom_w.stringValue())))
            ch = max(CUSTOM_H_RANGE[0], min(CUSTOM_H_RANGE[1],
                                            int(self.custom_h.stringValue())))
            percent = max(20, min(100, int(self.strip_pct.stringValue())))
        except ValueError:
            return          # half-typed number: wait for the next change
        if self._applyDisplay(cw, ch, percent):
            self.app.rebuildPicker()
            picker = getattr(self.app, "picker", None)
            if self.panel.isVisible() and hasattr(picker, "holdOpen"):
                picker.holdOpen()

    def save_(self, sender):
        """Apply every change at once, then close.

        The picker is rebuilt at most once, whatever combination of layout
        and card size changed: the rebuild is what used to make each control
        look like a crash."""
        try:
            items = max(0, int(self.max_items.stringValue()))
            days = max(0, int(self.max_days.stringValue()))
            percent = max(20, min(100, int(self.strip_pct.stringValue())))
            cw = max(CUSTOM_W_RANGE[0], min(CUSTOM_W_RANGE[1],
                                            int(self.custom_w.stringValue())))
            ch = max(CUSTOM_H_RANGE[0], min(CUSTOM_H_RANGE[1],
                                            int(self.custom_h.stringValue())))
        except ValueError:
            _alert("Check the numbers",
                   "Keep at most, Delete after, Strip size and the Custom "
                   "card width and height each take a whole number.")
            return
        rebuild = self._applyDisplay(cw, ch, percent)
        if self._chord is not None:
            set_pref(DEF_HOTKEY_CODE, self._chord[0])
            set_pref(DEF_HOTKEY_MODS, self._chord[1])
            self.app.applyHotkey()
            self._chord = None
        if self._loc_chord is not None:
            set_pref(DEF_LOC_CODE, self._loc_chord[0])
            set_pref(DEF_LOC_MODS, self._loc_chord[1])
            self.app.applyHotkey()
            self._loc_chord = None
        set_pref(DEF_CAPTURE_IMAGES, bool(self.capture_images.state()))
        order_changed = (bool(self.oldest_first.state())
                         != bool(pref(DEF_OLDEST_FIRST)))
        set_pref(DEF_OLDEST_FIRST, bool(self.oldest_first.state()))
        if (items, days) != (pref(DEF_MAX_ITEMS), pref(DEF_MAX_DAYS)):
            set_pref(DEF_MAX_ITEMS, items)
            set_pref(DEF_MAX_DAYS, days)
            self.app.store.prune(items, days)
        if bool(self.login_item.state()) != login_item_enabled():
            if self.login_item.state():
                install_login_item()
            else:
                remove_login_item()
        self._saved = True
        self.panel.orderOut_(None)
        self.windowWillClose_(None)
        if rebuild:
            self.app.rebuildPicker()
        elif order_changed:
            self.app.picker.reload()
            self.app.picker.grid.selectNewest()

    def cancel_(self, sender):
        """Throw the changes away; windowWillClose_ resets the controls."""
        self.panel.orderOut_(None)
        self.windowWillClose_(None)


PREFS_W = 520
FIELD_X = 148
ROW_H = 32
TOP_PAD = 18
BUTTONS_H = 54           # Save and Cancel along the bottom edge
BOTTOM_PAD = BUTTONS_H + 54    # and the note on deleting above them


def _switch(title, y, target, action):
    box = NSButton.alloc().initWithFrame_(NSMakeRect(FIELD_X, y, 300, 20))
    box.setButtonType_(3)
    box.setTitle_(title)
    box.setTarget_(target)
    box.setAction_(action)
    return box


def _right_label(text, y, width=118):
    f = NSTextField.alloc().initWithFrame_(NSMakeRect(20, y, width, 18))
    f.setStringValue_(text)
    f.setEditable_(False)
    f.setBordered_(False)
    f.setDrawsBackground_(False)
    f.setAlignment_(1)                                      # right
    return f


def _plain(text, x, y, width):
    f = NSTextField.alloc().initWithFrame_(NSMakeRect(x, y, width, 18))
    f.setStringValue_(text)
    f.setEditable_(False)
    f.setBordered_(False)
    f.setDrawsBackground_(False)
    f.setFont_(NSFont.systemFontOfSize_(11))
    f.setTextColor_(NSColor.secondaryLabelColor())
    return f


def _bar_label(text, align):
    field = NSTextField.alloc().initWithFrame_(NSMakeRect(0, 0, 240, 16))
    field.setStringValue_(text)
    field.setBezeled_(False)
    field.setDrawsBackground_(False)
    field.setEditable_(False)
    field.setSelectable_(False)
    field.setFont_(NSFont.systemFontOfSize_(11))
    field.setTextColor_(NSColor.secondaryLabelColor())
    field.setAlignment_(align)
    field.sizeToFit()
    return field


def adapt_titlebar(window):
    """Hide the title bar's copyright and then its version when the window
    is too narrow for them beside the name: below about 560pt the copyright
    would touch the name, below about 380pt the version would too."""
    width = window.frame().size.width
    for controller in window.titlebarAccessoryViewControllers():
        left = controller.layoutAttribute() == NSLayoutAttributeLeft
        controller.setHidden_(width < (380 if left else 560))


_STATUS_MENU = []     # the menu bar menu, once built; the title bar reuses it


class TitleMenuView(NSView):
    """The name and icon in the title bar. Clicking it opens the same menu
    as the menu bar item: About, Preferences, Help, Updates, Pause, Quit."""

    def hitTest_(self, point):
        # The whole piece is the target, text included. Without this the
        # name's own text field took the click and nothing opened.
        local = self.convertPoint_fromView_(point, self.superview())
        return self if NSPointInRect(local, self.bounds()) else None

    def acceptsFirstMouse_(self, event):
        return True

    def mouseDown_(self, event):
        if _STATUS_MENU:
            NSMenu.popUpContextMenu_withEvent_forView_(
                _STATUS_MENU[0], event, self)


def decorate_titlebar(window, compact=False):
    """Version on the left, name then icon in the centre, copyright right.

    Left and right are ordinary titlebar accessories.  The centre is NOT:
    an accessory can only be laid out left or right, and a represented URL
    would put the icon BEFORE the name.  Tim wants it after, so the centred
    piece is a plain view dropped into the titlebar's own container — the
    superview of the close button — kept centred by its margins rather than
    by a constraint.
    """
    # In a column the window is about 312pt wide. The traffic lights, the
    # version, the centred name and the copyright need well over that, and
    # they overlapped into an unreadable pile. The identity — name and icon
    # — is what earns the space; the version is in the help.
    accessories = () if compact else (
        ("v" + APP_VERSION, NSLayoutAttributeLeft, 0),
        (COPYRIGHT, NSLayoutAttributeRight, 2))
    for text, attribute, align in accessories:
        label = _bar_label(text, align)
        holder = NSView.alloc().initWithFrame_(
            NSMakeRect(0, 0, label.frame().size.width + 16, 22))
        label.setFrameOrigin_(NSMakePoint(8, 3))
        holder.addSubview_(label)
        controller = NSTitlebarAccessoryViewController.alloc().init()
        controller.setView_(holder)
        controller.setLayoutAttribute_(attribute)
        window.addTitlebarAccessoryViewController_(controller)

    button = window.standardWindowButton_(NSWindowCloseButton)
    bar = button.superview() if button is not None else None
    if bar is None:
        return
    window.setTitleVisibility_(NSWindowTitleHidden)
    name = _bar_label(window.title(), 2)
    name.setFont_(NSFont.boldSystemFontOfSize_(13))
    name.setTextColor_(NSColor.labelColor())
    # Re-measure. _bar_label sized the field to fit 11pt regular; the text
    # is now 13pt BOLD and no longer fits the frame it was given, which
    # would clip the name.
    name.sizeToFit()
    icon = own_icon()
    icon_w = 16 if icon is not None else 0
    piece = TitleMenuView.alloc().initWithFrame_(
        NSMakeRect(0, 0, name.frame().size.width + icon_w + 6, 20))
    piece.setToolTip_("Stache menu: Preferences, Help, Updates, Pause, Quit")
    name.setFrameOrigin_(NSMakePoint(0, 2))
    piece.addSubview_(name)
    if icon is not None:
        well = NSImageView.alloc().initWithFrame_(
            NSMakeRect(name.frame().size.width + 6, 2, 16, 16))
        well.setImage_(icon)
        well.setImageScaling_(NSImageScaleProportionallyUpOrDown)
        piece.addSubview_(well)
    size = bar.frame().size
    piece.setFrameOrigin_(NSMakePoint(
        round((size.width - piece.frame().size.width) / 2.0),
        round((size.height - piece.frame().size.height) / 2.0)))
    piece.setAutoresizingMask_(NSViewMinXMargin | NSViewMaxXMargin)
    bar.addSubview_(piece)


_APP_ICONS = {}


def app_icon(name):
    """The icon of the application a clipping came from, cached by name.

    Only the application's NAME is recorded with a clipping, so the icon is
    looked up from that.  A name that no longer resolves — the app moved or
    was removed — caches None and is not asked about again.
    """
    if not name:
        return None
    if name in _APP_ICONS:
        return _APP_ICONS[name]
    icon = None
    try:
        workspace = NSWorkspace.sharedWorkspace()
        path = workspace.fullPathForApplication_(name)
        if path:
            icon = workspace.iconForFile_(path)
    except Exception:
        icon = None
    _APP_ICONS[name] = icon
    return icon


_OWN_ICON = []


def own_icon():
    """This app's icon, read from its own bundle.

    Not NSApp.applicationIconImage: a bundle launchd starts by running
    Contents/MacOS/Stache directly, rather than opening the bundle through
    LaunchServices, does not reliably inherit its own icon — the alerts came
    up wearing a mark that is nowhere in this bundle. Reading the icns is the
    one route that cannot pick up somebody else's.
    """
    if _OWN_ICON:
        return _OWN_ICON[0]
    path = NSBundle.mainBundle().pathForResource_ofType_("Stache", "icns")
    if path is None:                          # running from source
        local = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "icon", "Stache.icns")
        path = local if os.path.exists(local) else None
    icon = NSImage.alloc().initWithContentsOfFile_(path) if path else None
    _OWN_ICON.append(icon)
    return icon


def _alert(title, body):
    alert = NSAlert.alloc().init()
    alert.setMessageText_(title)
    alert.setInformativeText_(body)
    icon = own_icon()
    if icon is not None:
        alert.setIcon_(icon)
    alert.addButtonWithTitle_("OK")
    alert.runModal()


def _ask_name(path, suggestion):
    """A modal asking for the short name; the name, or None on Cancel."""
    alert = NSAlert.alloc().init()
    alert.setMessageText_("Save this location for go")
    alert.setInformativeText_(path)
    icon = own_icon()
    if icon is not None:
        alert.setIcon_(icon)
    alert.addButtonWithTitle_("Save")
    alert.addButtonWithTitle_("Cancel")
    field = NSTextField.alloc().initWithFrame_(NSMakeRect(0, 0, 260, 24))
    field.setStringValue_(suggestion)
    alert.setAccessoryView_(field)
    alert.window().setInitialFirstResponder_(field)
    if alert.runModal() != 1000:               # NSAlertFirstButtonReturn
        return None
    return str(field.stringValue())


# ---------------------------------------------------------------------------
# Updates
# ---------------------------------------------------------------------------

RELEASES_API = "https://api.github.com/repos/spurious-cox/stache/releases/latest"
RELEASES_PAGE = "https://github.com/spurious-cox/stache/releases/latest"
CASK = "spurious-cox/tap/stache"


def latest_release(seconds=10):
    """(version, page url) of the newest published release, or None when
    GitHub cannot be reached or answers with something unexpected.

    curl rather than urllib: it uses the system's certificate store, which
    a bundled Python does not have.
    """
    try:
        out = subprocess.run(
            ["/usr/bin/curl", "-sfL", "--max-time", str(seconds),
             "-H", "Accept: application/vnd.github+json", RELEASES_API],
            capture_output=True, timeout=seconds + 5, check=True).stdout
        data = json.loads(out)
        return [str(data["tag_name"]).lstrip("v"),
                str(data.get("html_url") or RELEASES_PAGE)]
    except (OSError, subprocess.SubprocessError, ValueError, KeyError,
            TypeError):
        return None


def version_tuple(text):
    return tuple(int(part) for part in re.findall(r"\d+", str(text)))


def quiet_update_line():
    """"Update available: X.Y.Z - brew upgrade --cask stache", or "".

    The check every PixPro app makes when it opens: asked at most once a day
    (the answer is kept in preferences), three seconds at the longest, and
    silent when this build is current or GitHub cannot be reached.
    """
    today = time.strftime("%Y-%m-%d")
    store = defaults()
    if str(store.stringForKey_(DEF_UPDATE_DAY) or "") == today:
        tag = str(store.stringForKey_(DEF_UPDATE_TAG) or "")
    else:
        found = latest_release(3)
        if not found:
            return ""
        tag = found[0]
        store.setObject_forKey_(tag, DEF_UPDATE_TAG)
        store.setObject_forKey_(today, DEF_UPDATE_DAY)
    if not tag or version_tuple(tag) <= version_tuple(APP_VERSION):
        return ""
    return "Update available: %s  \u2014  brew upgrade --cask stache" % tag


def update_alert(found):
    """Say what the check found. Returns the page to open, or None."""
    alert = NSAlert.alloc().init()
    icon = own_icon()
    if icon is not None:
        alert.setIcon_(icon)
    if not found:
        alert.setMessageText_("Couldn’t check for updates")
        alert.setInformativeText_(
            "GitHub could not be reached. Check the network connection and "
            "try again.")
        alert.addButtonWithTitle_("OK")
        alert.runModal()
        return None
    latest, page = found[0], found[1]
    if version_tuple(latest) <= version_tuple(APP_VERSION):
        alert.setMessageText_("Stache is up to date")
        alert.setInformativeText_("You have %s, the newest version."
                                  % APP_VERSION)
        alert.addButtonWithTitle_("OK")
        alert.runModal()
        return None
    alert.setMessageText_("Stache %s is available" % latest)
    alert.setInformativeText_(
        "You have %s. Quit Stache before installing the new version.\n\n"
        "Installed with Homebrew? Run:\nbrew upgrade --cask %s"
        % (APP_VERSION, CASK))
    alert.addButtonWithTitle_("Open Download Page")
    alert.addButtonWithTitle_("Later")
    return page if alert.runModal() == 1000 else None


# ---------------------------------------------------------------------------
# Login item
# ---------------------------------------------------------------------------

def _executable_path():
    """The program launchd should run: the bundle's own launcher,
    Contents/MacOS/Stache.  sys.argv[0] is the script under Contents/Resources
    when the bundled app runs, so it cannot name the launcher; it is used
    only when there is no bundle (running from source)."""
    path = NSBundle.mainBundle().executablePath()
    if path and os.path.basename(str(path)) == APP_NAME:
        return str(path)
    return os.path.join(
        os.path.abspath(os.path.join(sys.argv[0], "..")), APP_NAME)


def _main_app_service():
    """The system login item for this app (App Store edition only)."""
    import ServiceManagement
    return ServiceManagement.SMAppService.mainAppService()


def login_item_enabled():
    """Whether Stache opens at login, by whichever mechanism this build uses."""
    if not APP_STORE:
        return os.path.exists(AGENT_PLIST)
    import ServiceManagement
    return (_main_app_service().status()
            == ServiceManagement.SMAppServiceStatusEnabled)


def install_login_item():
    """A LaunchAgent rather than a Login Item.

    The App Store edition cannot write one, so it registers with the
    system's login items instead (SMAppService).

    launchd relaunches the agent if it ever dies, which a Login Item does
    not, and a background clipboard watcher that silently stops watching is
    worse than one that never started.
    """
    if APP_STORE:
        _main_app_service().registerAndReturnError_(None)
        return
    import plistlib
    os.makedirs(os.path.dirname(AGENT_PLIST), exist_ok=True)
    plist = {
        "Label": BUNDLE_ID,
        "ProgramArguments": [_executable_path()],
        "RunAtLoad": True,
        "KeepAlive": {"SuccessfulExit": False},
        "ProcessType": "Interactive",
    }
    with open(AGENT_PLIST, "wb") as fh:
        plistlib.dump(plist, fh)
    target = "gui/%d" % os.getuid()
    subprocess.run(["/bin/launchctl", "bootout", target + "/" + BUNDLE_ID],
                   capture_output=True)
    subprocess.run(["/bin/launchctl", "bootstrap", target, AGENT_PLIST],
                   capture_output=True)


def remove_login_item():
    if APP_STORE:
        _main_app_service().unregisterAndReturnError_(None)
        return
    subprocess.run(["/bin/launchctl", "bootout",
                    "gui/%d/%s" % (os.getuid(), BUNDLE_ID)],
                   capture_output=True)
    _unlink(AGENT_PLIST)



# ---------------------------------------------------------------------------
# Open With: a file handed to Stache by the Finder
# ---------------------------------------------------------------------------

MAX_OPENED_TEXT = 5 * 1024 * 1024        # a larger text file is not a clipping


def read_opened_file(path):
    """What a file opened with Stache is: ("image", png, w, h), ("text",
    string), or None for anything Stache cannot hold."""
    try:
        if not os.path.isfile(path) or os.path.getsize(path) > MAX_OPENED_TEXT:
            return None
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError:
        return None
    if not raw:
        return None
    if b"\0" not in raw[:4096]:
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("mac_roman", errors="replace")
        if text.strip():
            return ("text", text)
    rep = NSBitmapImageRep.imageRepWithData_(NSData.dataWithBytes_length_(
        raw, len(raw)))
    if rep is None:
        return None
    width, height = int(rep.pixelsWide()), int(rep.pixelsHigh())
    if width <= 0 or height <= 0:
        return None
    png = rep.representationUsingType_properties_(NSBitmapImageFileTypePNG, {})
    if png is None:
        return None
    return ("image", bytes(png), width, height)


# ---------------------------------------------------------------------------
# Saving a Finder location into go's bookmark file
# ---------------------------------------------------------------------------
#
# ~/.go_locations is shared with the `go` shell tool and its browser, so the
# file is theirs and Stache is a guest: it only ever appends one line, in
# their format, and replaces the file whole (atomically) so a crash cannot
# leave it half-written.  Format, from goclaude's write_locations: the name
# padded to 12, a space, 'path' padded to 60, a space, yymmdd.hhmmss, a space,
# and a type letter (d for a folder).

GO_LOCATIONS = os.path.expanduser("~/.go_locations")


class GoLocationError(Exception):
    pass


def go_line(name, path, when, kind="d"):
    field = "'%s'" % path
    return "%-12s %s%s %s %s\n" % (
        name, field, " " * max(1, 60 - len(field)),
        when.strftime("%y%m%d.%H%M%S"), kind)


def go_names(text):
    """Every mnemonic in the file, lowercased, a commented-out one included
    (go parks a location as '#name', and reusing the name would collide when
    it is switched back on)."""
    names = set()
    for line in text.splitlines():
        parts = line.split()
        if parts:
            names.add(parts[0].lstrip("#").lower())
    return names


def suggest_go_name(path):
    base = os.path.basename(path.rstrip("/")) or "root"
    return "".join(ch for ch in base.lower() if not ch.isspace() and ch != "'")


def add_go_location(name, path, when=None, store=None):
    """Append `name 'path' stamp d` to the bookmark file.  Raises
    GoLocationError, with words fit to show the user, instead of touching
    the file when the name or path will not do."""
    name = (name or "").strip()
    if not name:
        raise GoLocationError("Give the location a name.")
    if any(ch.isspace() for ch in name) or "'" in name or name.startswith("#"):
        raise GoLocationError(
            "A name is one word, with no spaces or quotes, and not starting "
            "with #.")
    if "'" in path:
        raise GoLocationError(
            "go cannot store a path containing an apostrophe:\n%s" % path)
    store = os.path.realpath(store or GO_LOCATIONS)
    try:
        with open(store, "r", encoding="utf-8") as fh:
            current = fh.read()
    except FileNotFoundError:
        current = ""
    except (OSError, UnicodeDecodeError) as exc:
        raise GoLocationError("Could not read %s: %s" % (store, exc))
    if name.lower() in go_names(current):
        raise GoLocationError("\u201c%s\u201d is already a location in go." % name)
    if current and not current.endswith("\n"):
        current += "\n"
    updated = current + go_line(name, path, when or datetime.now())
    fd, tmp = tempfile.mkstemp(prefix=".go_locations.",
                               dir=os.path.dirname(store))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(updated)
        if os.path.exists(store):
            shutil.copymode(store, tmp)
        os.replace(tmp, store)
    except OSError as exc:
        _unlink(tmp)
        raise GoLocationError("Could not write %s: %s" % (store, exc))


FINDER_FOLDER_SCRIPT = """
tell application "Finder"
    if (count of Finder windows) is 0 then return ""
    return POSIX path of (target of front Finder window as alias)
end tell
"""


def front_finder_folder():
    """The folder shown by the front Finder window: (path, None), or
    (None, reason).  NSAppleScript runs inside this process, so macOS asks
    to let *Stache* control Finder, once."""
    script = NSAppleScript.alloc().initWithSource_(FINDER_FOLDER_SCRIPT)
    result, error = script.executeAndReturnError_(None)
    if result is None:
        number = int(error.get("NSAppleScriptErrorNumber", 0)) if error else 0
        if number == -1743:
            return None, ("Stache is not allowed to control Finder. Turn it "
                          "on in System Settings \u2192 Privacy & Security "
                          "\u2192 Automation.")
        return None, "Finder did not answer (%s)." % (
            error.get("NSAppleScriptErrorMessage", "unknown error")
            if error else "unknown error")
    path = str(result.stringValue() or "")
    if not path:
        return None, "No Finder window is open."
    if len(path) > 1:
        path = path.rstrip("/")
    return path, None


# ---------------------------------------------------------------------------
# The application
# ---------------------------------------------------------------------------

class StacheApp(NSObject):

    def applicationDidFinishLaunching_(self, note):
        apply_card_size()
        self._adoptOwnIcon()
        self.store = Store()
        self.paused = False
        self.last_change = int(NSPasteboard.generalPasteboard().changeCount())
        self.store.prune(pref(DEF_MAX_ITEMS), pref(DEF_MAX_DAYS))

        self._installEditMenu()

        self.picker = PickerController.alloc().initWithApp_(self)
        self.prefs = PrefsController.alloc().initWithApp_(self)
        self.help = HelpController.alloc().initWithApp_(self)

        self._buildStatusItem()
        self.checkQuietly()
        early, self._early_files = getattr(self, "_early_files", []), []

        self.hotkey = HotKey(self.hotkeyPressed, 1)
        self.loc_hotkey = HotKey(self.saveFinderLocation, 2)
        if not self.applyHotkey():
            self._hotkeyFailed()

        # The run loop keeps polling while menus are tracking and while a
        # window is being resized, which is why the timer goes in as a common
        # mode: a copy made during either would otherwise be missed.
        self.timer = NSTimer.timerWithTimeInterval_target_selector_userInfo_repeats_(
            POLL_SECONDS, self, "pollPasteboard:", None, True)
        NSRunLoop.currentRunLoop().addTimer_forMode_(
            self.timer, NSRunLoopCommonModes)
        if early:
            self.takeFiles(early)

    def _adoptOwnIcon(self):
        icon = own_icon()
        if icon is not None:
            NSApp.setApplicationIconImage_(icon)

    def applicationShouldTerminate_(self, sender):
        self.store.close()
        return 1

    # -- status item ------------------------------------------------------

    def _keyWindowUndoManager(self):
        window = NSApp.keyWindow()
        return window.undoManager() if window is not None else None

    def undo_(self, sender):
        """Undo in whichever window has focus.

        Nothing in this app's responder chain answered undo: — measured with
        targetForAction:, which came back nil while the key window's undo
        manager had edits waiting. That mismatch is the beep: the menu item
        fires and no one handles it. A document-based app gets this link for
        free from NSDocument; an agent with plain windows does not, so the
        app delegate, last in the chain, supplies it. Both the note editor
        and the single-line fields register their edits with the window's
        manager, so this one route covers both.
        """
        manager = self._keyWindowUndoManager()
        if manager is not None and manager.canUndo():
            manager.undo()

    def redo_(self, sender):
        manager = self._keyWindowUndoManager()
        if manager is not None and manager.canRedo():
            manager.redo()

    def validateMenuItem_(self, item):
        action = str(item.action() or "")
        if action in ("undo:", "redo:"):
            manager = self._keyWindowUndoManager()
            if manager is None:
                return False
            return bool(manager.canUndo() if action == "undo:"
                        else manager.canRedo())
        return True

    def _installEditMenu(self):
        """Give the standard edit commands their key equivalents.

        Cmd-V is not handled by a text view. AppKit matches it against the
        main menu and sends `paste:` down the responder chain from there, so
        an app with no main menu has nothing to match against and the
        keystroke never arrives. This app is LSUIElement, which owns no menu
        bar, and had no main menu at all -- so the note editor could be typed
        into but not pasted into, and the same was true of every other text
        field in the app.

        The menu is never drawn. It exists so the key equivalents resolve.
        The items target nil, which means "whatever is first responder".
        """
        main = NSMenu.alloc().init()

        app_item = NSMenuItem.alloc().init()
        main.addItem_(app_item)
        app_menu = NSMenu.alloc().initWithTitle_(APP_NAME)
        app_menu.addItemWithTitle_action_keyEquivalent_(
            "Quit " + APP_NAME, "terminate:", "q")
        app_item.setSubmenu_(app_menu)

        edit_item = NSMenuItem.alloc().init()
        main.addItem_(edit_item)
        edit = NSMenu.alloc().initWithTitle_("Edit")
        for title, action, key in (("Undo", "undo:", "z"),
                                   ("Redo", "redo:", "Z"),
                                   (None, None, None),
                                   ("Cut", "cut:", "x"),
                                   ("Copy", "copy:", "c"),
                                   ("Paste", "paste:", "v"),
                                   ("Paste and Match Style",
                                    "pasteAsPlainText:", "V"),
                                   (None, None, None),
                                   ("Select All", "selectAll:", "a")):
            if title is None:
                edit.addItem_(NSMenuItem.separatorItem())
                continue
            item = edit.addItemWithTitle_action_keyEquivalent_(
                title, action, key)
            # An uppercase key equivalent carries the shift itself, but the
            # mask is set explicitly so the shortcut reads correctly wherever
            # macOS displays it.
            if key.isupper():
                item.setKeyEquivalentModifierMask_(
                    NSEventModifierFlagCommand | NSEventModifierFlagShift)
        edit_item.setSubmenu_(edit)

        NSApp.setMainMenu_(main)

    def _buildStatusItem(self):
        bar = NSStatusBar.systemStatusBar()
        self.status_item = bar.statusItemWithLength_(NSVariableStatusItemLength)
        button = self.status_item.button()
        image = _menu_bar_glyph()
        if image is None:
            for symbol in ("mustache.fill", "list.clipboard"):
                image = NSImage.\
                    imageWithSystemSymbolName_accessibilityDescription_(
                        symbol, "Stache")
                if image is not None:
                    break
        if image is None:
            button.setTitle_("S")
        else:
            # A template image is tinted by macOS, so it stays right in a
            # light menu bar, a dark one, and while the menu is open.
            image.setTemplate_(True)
            button.setImage_(image)
        button.setToolTip_("Stache")

        # No clippings in this menu. It used to list the ten newest with
        # ⌘1 – ⌘9 against them, which put the contents of the history — the
        # very thing the Hidden filter exists to keep out of sight — into a
        # menu that opens with one click and no authentication. The picker
        # is where clippings live.
        menu = NSMenu.alloc().initWithTitle_(APP_NAME)
        # The delegate exists to hold the picker open while this menu is
        # down — see menuWillOpen_.
        menu.setDelegate_(self)
        about = menu.addItemWithTitle_action_keyEquivalent_(
            "About Stache", "menuHelp:", "")
        about.setTarget_(self)
        prefs = menu.addItemWithTitle_action_keyEquivalent_(
            "Preferences…", "menuPrefs:", ",")
        prefs.setTarget_(self)
        help_item = menu.addItemWithTitle_action_keyEquivalent_(
            "Help…", "menuHelp:", "/")
        help_item.setTarget_(self)
        if not APP_STORE:
            updates = menu.addItemWithTitle_action_keyEquivalent_(
                "Check for Updates…", "menuCheckUpdates:", "")
            updates.setTarget_(self)
            cli_item = menu.addItemWithTitle_action_keyEquivalent_(
                "Install Command-Line Tool\u2026", "menuInstallCLI:", "")
            cli_item.setTarget_(self)
        # Hidden until the quiet check at launch finds something newer; then
        # it is the first line of the menu.
        self.update_item = menu.insertItemWithTitle_action_keyEquivalent_atIndex_(
            "", "menuOpenRelease:", "", 0)
        self.update_item.setTarget_(self)
        self.update_item.setHidden_(True)
        self.update_rule = NSMenuItem.separatorItem()
        self.update_rule.setHidden_(True)
        menu.insertItem_atIndex_(self.update_rule, 1)
        menu.addItem_(NSMenuItem.separatorItem())
        self.open_item = menu.addItemWithTitle_action_keyEquivalent_(
            "Open Stache", "menuOpen:", "")
        self.open_item.setTarget_(self)
        menu.addItem_(NSMenuItem.separatorItem())
        self.loc_item = None
        if not APP_STORE:
            self.loc_item = menu.addItemWithTitle_action_keyEquivalent_(
                "Save Finder Location…", "menuSaveLocation:", "")
            self.loc_item.setTarget_(self)
        self.pause_item = menu.addItemWithTitle_action_keyEquivalent_(
            "Pause Capturing", "menuPause:", "")
        self.pause_item.setTarget_(self)
        menu.addItem_(NSMenuItem.separatorItem())
        quit_item = menu.addItemWithTitle_action_keyEquivalent_(
            "Quit Stache", "menuQuit:", "q")
        quit_item.setTarget_(self)
        self.status_item.setMenu_(menu)
        del _STATUS_MENU[:]
        _STATUS_MENU.append(menu)
        self.refreshMenu()

    # -- the menu bar menu ------------------------------------------------

    def menuWillOpen_(self, menu):
        """Opening this menu must not dismiss the picker.

        The picker closes when it loses key focus, which is right for a
        click into another application and wrong for a click on our own
        menu bar item: reaching Preferences to change the layout meant
        watching the picker vanish on the way, which reads as a crash.
        """
        if getattr(self, "picker", None) is not None:
            self.picker.holdOpen()

    def menuDidClose_(self, menu):
        """Release the hold a beat later.

        Immediately would be too soon: choosing Preferences closes the menu
        BEFORE the preferences window becomes key, and the resign delivered
        in that gap would take the picker with it.
        """
        if getattr(self, "picker", None) is not None:
            self.picker.performSelector_withObject_afterDelay_(
                "_releaseHold:", None, 0.35)

    def refreshMenu(self):
        self.open_item.setTitle_(
            "Open Stache    %s"
            % hotkey_label(pref(DEF_HOTKEY_CODE), pref(DEF_HOTKEY_MODS)))
        if self.loc_item is not None:
            self.loc_item.setTitle_(
                "Save Finder Location…    %s"
                % hotkey_label(pref(DEF_LOC_CODE), pref(DEF_LOC_MODS)))
        self.pause_item.setTitle_(
            "Resume Capturing" if self.paused else "Pause Capturing")

    # -- hotkey -----------------------------------------------------------

    def applyHotkey(self):
        ok = self.hotkey.register(pref(DEF_HOTKEY_CODE), pref(DEF_HOTKEY_MODS))
        # The location chord failing is not worth an alert at launch; the
        # menu item still does the job.
        if not APP_STORE:
            self.loc_hotkey.register(pref(DEF_LOC_CODE), pref(DEF_LOC_MODS))
        self.refreshMenu()
        return ok

    def hotkeyPressed(self):
        self.picker.toggle()

    def _hotkeyFailed(self):
        _alert(
            "Stache could not claim %s"
            % hotkey_label(pref(DEF_HOTKEY_CODE), pref(DEF_HOTKEY_MODS)),
            "Another application already has that chord. Pick a different "
            "one in Preferences — Stache still opens from its menu bar item "
            "in the meantime.")

    # -- capture ----------------------------------------------------------

    def pollPasteboard_(self, timer):
        if self.paused:
            return
        pb = NSPasteboard.generalPasteboard()
        count = int(pb.changeCount())
        if count == self.last_change:
            return
        self.last_change = count

        types = [str(t) for t in (pb.types() or [])]
        if any(t in types for t in PRIVATE_TYPES):
            return                       # a password manager's write

        front = NSWorkspace.sharedWorkspace().frontmostApplication()
        app_name = str(front.localizedName() or "") if front else ""

        string = pb.stringForType_(NSPasteboardTypeString)
        string = str(string) if string else ""

        if pref(DEF_CAPTURE_IMAGES) and \
                pb.availableTypeFromArray_(list(IMAGE_TYPES)) is not None:
            png, width, height = png_from_pasteboard(pb)
            if png:
                self.store.add_image(png, width, height, app_name,
                                     string or None)
                self._afterCapture()
                return

        if not string.strip():
            string = _file_paths(pb)
        if string.strip():
            self.store.add_text(string, app_name)
            self._afterCapture()

    def _afterCapture(self):
        self.store.prune(pref(DEF_MAX_ITEMS), pref(DEF_MAX_DAYS))
        if self.picker.panel.isVisible():
            self.picker.reload()

    # -- recall -----------------------------------------------------------

    def copyToPasteboard_(self, item):
        """Put an item back so the next Cmd-V (or `pbpaste`) yields it."""
        pb = NSPasteboard.generalPasteboard()
        if item.kind == "image" and item.blob_path and \
                os.path.exists(item.blob_path):
            data = NSData.dataWithContentsOfFile_(item.blob_path)
            rep = NSBitmapImageRep.imageRepWithData_(data)
            types = [NSPasteboardTypePNG]
            tiff = rep.TIFFRepresentation() if rep is not None else None
            if tiff is not None:
                types.append(NSPasteboardTypeTIFF)
            pb.declareTypes_owner_(types, None)
            pb.setData_forType_(data, NSPasteboardTypePNG)
            if tiff is not None:
                pb.setData_forType_(tiff, NSPasteboardTypeTIFF)
        else:
            pb.declareTypes_owner_([NSPasteboardTypeString], None)
            pb.setString_forType_(item.body or item.preview,
                                  NSPasteboardTypeString)
        # Our own write must not be recorded as a new capture; bumping the
        # item's timestamp instead is what moves it back to the front.
        self.last_change = int(pb.changeCount())
        self.store.touch(item.id)

    def copyStringToPasteboard_(self, text):
        pb = NSPasteboard.generalPasteboard()
        pb.declareTypes_owner_([NSPasteboardTypeString], None)
        pb.setString_forType_(text, NSPasteboardTypeString)
        self.last_change = int(pb.changeCount())

    # -- Open With --------------------------------------------------------

    def application_openFiles_(self, app, filenames):
        """Finder's Open With, or a file dropped on the app.  This can arrive
        before applicationDidFinishLaunching_ has built the store (the open
        is what launched us), so early files wait in a list."""
        own = str(NSBundle.mainBundle().bundlePath()).rstrip("/") + "/"
        files = [str(f) for f in filenames
                 if not os.path.abspath(str(f)).startswith(own)]
        if not files:
            # The bundle's launcher hands launchd's copy its own script path
            # as an argument; a path inside Stache is never a file to keep.
            app.replyToOpenOrPrint_(0)
            return
        if getattr(self, "store", None) is None:
            self._early_files = getattr(self, "_early_files", []) + files
        else:
            self.takeFiles(files)
        app.replyToOpenOrPrint_(0)

    @objc.python_method
    def takeFiles(self, files):
        last = None
        skipped = []
        for path in files:
            found = read_opened_file(path)
            if found is None:
                skipped.append(os.path.basename(path))
                continue
            if found[0] == "image":
                self.store.add_image(found[1], found[2], found[3],
                                     "Open With", None)
            else:
                self.store.add_text(found[1], "Open With")
            last = found
        if last is not None:
            self.putOnPasteboard(last)
            self._afterCapture()
        if skipped:
            NSApp.activateIgnoringOtherApps_(True)
            _alert("Stache could not use %s" % (
                       skipped[0] if len(skipped) == 1
                       else "%d of those files" % len(skipped)),
                   "Stache keeps images and text. An empty file, a binary "
                   "file or one over 5 MB is left alone.")

    @objc.python_method
    def putOnPasteboard(self, found):
        pb = NSPasteboard.generalPasteboard()
        if found[0] == "image":
            data = NSData.dataWithBytes_length_(found[1], len(found[1]))
            rep = NSBitmapImageRep.imageRepWithData_(data)
            tiff = rep.TIFFRepresentation() if rep is not None else None
            pb.declareTypes_owner_(
                [NSPasteboardTypePNG] + ([NSPasteboardTypeTIFF] if tiff else []),
                None)
            pb.setData_forType_(data, NSPasteboardTypePNG)
            if tiff:
                pb.setData_forType_(tiff, NSPasteboardTypeTIFF)
        else:
            pb.declareTypes_owner_([NSPasteboardTypeString], None)
            pb.setString_forType_(found[1], NSPasteboardTypeString)
        # Already recorded by takeFiles; the poll must not record it twice.
        self.last_change = int(pb.changeCount())

    # -- Save Finder location ---------------------------------------------

    def menuSaveLocation_(self, sender):
        self.saveFinderLocation()

    def saveFinderLocation(self):
        """The location hotkey: front Finder window -> a name -> go's file."""
        path, problem = front_finder_folder()
        NSApp.activateIgnoringOtherApps_(True)
        if self.picker is not None:
            self.picker.holdOpen()
        try:
            if path is None:
                _alert("Could not save the location", problem)
                return
            name = suggest_go_name(path)
            while True:
                name = _ask_name(path, name)
                if name is None:
                    return
                try:
                    add_go_location(name, path)
                except GoLocationError as exc:
                    _alert("Not saved", str(exc))
                    continue
                return
        finally:
            if self.picker is not None:
                self.picker.releaseHold()

    # -- menu actions -----------------------------------------------------

    def rebuildPicker(self):
        """Swap the picker for one built to the new preferences — and if it
        was on screen, put it straight back, showing the change.

        It used to just vanish: every preference change ordered the panel
        out and built a replacement that nobody showed. In strip layout that
        was survivable, since the strip sits out of the way; in a column it
        looked exactly like a crash.

        The old panel is NOT hidden through hide(), which would save its
        frame — by this point the layout preference has already changed, so
        the frame key has too, and a strip's geometry would be written into
        the column's slot.
        """
        old = self.picker
        was_visible = old is not None and old.panel.isVisible()
        query, kind = "", 0
        if old is not None:
            query = str(old.search.stringValue() or "")
            kind = old.selectedKindIndex()
            # Retired properly, not merely hidden. orderOut_ alone leaves the
            # old controller as the panel's delegate and leaves the window
            # alive, so anything still holding that controller — a pending
            # performSelector, a timer — can put it back on screen, and two
            # pickers end up visible at once.
            old.removeShortcuts()
            old.panel.setDelegate_(None)
            old.panel.orderOut_(None)
            old.panel.close()
        self.picker = PickerController.alloc().initWithApp_(self)
        if was_visible:
            self.picker.reopenAfterRebuild_kind_(query, kind)

    def rebuildAfterDrag_(self, _):
        self.rebuildPicker()

    def menuOpen_(self, sender):
        self.picker.show()

    def menuPause_(self, sender):
        self.paused = not self.paused
        if not self.paused:
            self.last_change = int(
                NSPasteboard.generalPasteboard().changeCount())
        self.refreshMenu()

    def menuPrefs_(self, sender):
        # Opening Preferences takes key from the picker, and the picker
        # dismisses itself when it loses key. Losing it to one of our own
        # windows is not clicking away.
        if self.picker is not None:
            self.picker.holdOpen()
        self.prefs.show()
        # Bring the picker up behind the panel when it is not on screen, so
        # layout, size and colour changes can be watched as they are made.
        # Ordered front without taking key: Preferences keeps the focus.
        if self.picker is not None and not self.picker.panel.isVisible():
            self.picker.reopenAfterRebuild_kind_("", 0)

    def showHelp(self):
        if self.picker is not None:
            self.picker.holdOpen()
        self.help.show()

    def menuHelp_(self, sender):
        self.showHelp()

    def menuAbout_(self, sender):
        NSApp.activateIgnoringOtherApps_(True)
        _alert(
            "Stache %s" % APP_VERSION,
            "Clipboard history for macOS.\n\n"
            "%d clipping%s, %s on disk.\n%s\n\n"
            "© 2026 Tim McCoy."
            % (self.store.count(), "" if self.store.count() == 1 else "s",
               _human_bytes(self.store.disk_bytes()), SUPPORT_DIR))

    def checkQuietly(self):
        """Once, in the background, when the app starts. See quiet_update_line."""
        if APP_STORE:
            return                       # the App Store delivers updates

        def work():
            line = quiet_update_line()
            if line:
                self.performSelectorOnMainThread_withObject_waitUntilDone_(
                    "showUpdateLine:", line, False)
        threading.Thread(target=work, daemon=True).start()

    def showUpdateLine_(self, line):
        self.update_item.setTitle_(line)
        self.update_item.setHidden_(False)
        self.update_rule.setHidden_(False)

    def menuOpenRelease_(self, sender):
        NSWorkspace.sharedWorkspace().openURL_(
            NSURL.URLWithString_(RELEASES_PAGE))

    def menuInstallCLI_(self, sender):
        """Link the bundled stache command into /usr/local/bin."""
        src = os.path.join(str(NSBundle.mainBundle().resourcePath()),
                           "stache-cli")
        target = "/usr/local/bin/stache"
        NSApp.activateIgnoringOtherApps_(True)
        alert = NSAlert.alloc().init()
        alert.addButtonWithTitle_("OK")
        if not os.path.exists(src):
            alert.setMessageText_("The command-line tool is not in this copy")
            alert.runModal()
            return
        if os.path.realpath(target) == os.path.realpath(src):
            alert.setMessageText_("The stache command is already installed")
            alert.setInformativeText_("Open Terminal and type: stache")
            alert.runModal()
            return
        try:
            os.makedirs("/usr/local/bin", exist_ok=True)
            if os.path.lexists(target):
                os.remove(target)
            os.symlink(src, target)
            done = True
        except OSError:
            done = False
        if not done:
            # The folder needs an administrator; ask the way the system does.
            import shlex
            shell = "mkdir -p /usr/local/bin && ln -sf %s %s" % (
                shlex.quote(src), shlex.quote(target))
            script = 'do shell script "%s" with administrator privileges' % (
                shell.replace("\\", "\\\\").replace('"', '\\"'))
            done = subprocess.run(["osascript", "-e", script],
                                  capture_output=True).returncode == 0
        if done:
            alert.setMessageText_("The stache command is installed")
            alert.setInformativeText_(
                "Open Terminal and type: stache\n\n%s -> the app, so it "
                "updates with Stache." % target)
        else:
            alert.setMessageText_("The stache command was not installed")
        alert.runModal()

    def menuCheckUpdates_(self, sender):
        # The request can take seconds on a slow network; the menu bar and
        # the picker stay live meanwhile.
        threading.Thread(target=self._fetchLatest, daemon=True).start()

    def _fetchLatest(self):
        self.performSelectorOnMainThread_withObject_waitUntilDone_(
            "showLatest:", latest_release(), False)

    def showLatest_(self, found):
        if self.picker is not None:
            self.picker.holdOpen()
        NSApp.activateIgnoringOtherApps_(True)
        page = update_alert(found)
        if page:
            NSWorkspace.sharedWorkspace().openURL_(
                NSURL.URLWithString_(page))
        if self.picker is not None:
            self.picker.releaseHold()

    def menuQuit_(self, sender):
        NSApp.terminate_(None)


MENU_TITLE_CHARS = 46


MENU_BAR_HEIGHT = 18.0           # points; the PNG is rendered at 2x


def _menu_bar_glyph():
    """The Old English S from the app icon, as a menu bar template image.

    Shipped as a PNG rather than drawn from the font at runtime, so the app
    does not depend on "Old English Five" being installed.
    """
    path = NSBundle.mainBundle().pathForResource_ofType_("Stache_glyph", "png")
    if path is None:                       # running from source
        local = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "icon", "Stache_glyph.png")
        path = local if os.path.exists(local) else None
    if path is None:
        return None
    image = NSImage.alloc().initWithContentsOfFile_(path)
    if image is None:
        return None
    size = image.size()
    if size.height > 0:
        image.setSize_(NSMakeSize(
            round(size.width * MENU_BAR_HEIGHT / size.height),
            MENU_BAR_HEIGHT))
    return image


def _menu_title(item):
    if item.kind == "image":
        return "Image  %d × %d" % (item.width, item.height)
    text = " ".join((item.body or item.preview or "").split())
    if len(text) > MENU_TITLE_CHARS:
        text = text[:MENU_TITLE_CHARS - 1] + "…"
    return text or "(empty)"


def _file_paths(pb):
    """Copying files in the Finder puts no string on the pasteboard, only
    URLs.  Recording their paths makes those copies recallable as text."""
    try:
        objects = pb.readObjectsForClasses_options_([NSURL], None) or []
    except Exception:
        return ""
    paths = [str(u.path()) for u in objects if u.isFileURL()]
    return "\n".join(paths)


# ---------------------------------------------------------------------------

def main():
    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(1)                 # accessory: no Dock icon
    delegate = StacheApp.alloc().init()
    app.setDelegate_(delegate)
    app.run()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Render the Stache screenshots for the Mac App Store - v1.0.0

    ./venv/bin/python AppStore/make_shots.py      draws the raw panels into AppStore/raw/
    /usr/bin/python3 AppStore/compose_shots.py     lays them on 2880x1800 backgrounds

The panels are drawn by the real picker, preferences and help windows, offscreen
(cacheDisplayInRect, as test_stache.py does), from made-up sample clippings in a
scratch folder.  Nothing here reads or writes the real Stache data or preferences.
"""

import os
import sqlite3
import sys
import tempfile
import time

SCRATCH = tempfile.mkdtemp(prefix="stache-shots-")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import stache

stache.SUPPORT_DIR = SCRATCH
stache.BLOB_DIR = os.path.join(SCRATCH, "blobs")
stache.THUMB_DIR = os.path.join(SCRATCH, "thumbs")
stache.EXPORT_DIR = os.path.join(SCRATCH, "exports")
stache.DB_PATH = os.path.join(SCRATCH, "stache.sqlite3")
_real = os.path.expanduser("~/Library/Application Support/Stache")
for _name in ("SUPPORT_DIR", "BLOB_DIR", "THUMB_DIR", "EXPORT_DIR", "DB_PATH"):
    if getattr(stache, _name).startswith(_real):
        raise SystemExit("make_shots: %s still points at live data" % _name)

# The App Store edition, and preferences that never touch the real ones.
stache.APP_STORE = True
_overrides = {stache.DEF_LAYOUT: "grid"}
_real_pref = stache.pref
stache.pref = lambda key: _overrides.get(key, _real_pref(key))

# A grid picker with no saved frame asks for self.panel before it exists
# (plannedWidth, called from _build).  Give it the width this shot uses.
stache.PickerController.plannedWidth = lambda self: 1500

from AppKit import (NSApplication, NSAppearance, NSBezierPath,
                    NSBitmapImageFileTypePNG, NSBitmapImageRep, NSColor,
                    NSDeviceRGBColorSpace, NSGradient, NSGraphicsContext,
                    NSMakeRect)

RAW = os.path.join(HERE, "raw")
os.makedirs(RAW, exist_ok=True)


def art_png(width, height, top, bottom, sun=None):
    """A soft gradient picture, drawn through AppKit like a small illustration."""
    rep = NSBitmapImageRep.alloc().\
        initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(
            None, width, height, 8, 4, True, False, NSDeviceRGBColorSpace, 0, 0)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.setCurrentContext_(
        NSGraphicsContext.graphicsContextWithBitmapImageRep_(rep))

    def color(c):
        return NSColor.colorWithCalibratedRed_green_blue_alpha_(c[0], c[1], c[2], 1.0)

    NSGradient.alloc().initWithStartingColor_endingColor_(
        color(top), color(bottom)).drawInRect_angle_(
            NSMakeRect(0, 0, width, height), 90)
    if sun:
        color(sun).setFill()
        r = height * 0.16
        NSBezierPath.bezierPathWithOvalInRect_(
            NSMakeRect(width * 0.68, height * 0.58, r * 2, r * 2)).fill()
        color((bottom[0] * 0.55, bottom[1] * 0.55, bottom[2] * 0.55)).setFill()
        hills = NSBezierPath.bezierPath()
        hills.moveToPoint_((0, 0))
        hills.lineToPoint_((0, height * 0.32))
        hills.curveToPoint_controlPoint1_controlPoint2_(
            (width * 0.55, height * 0.28), (width * 0.18, height * 0.5),
            (width * 0.38, height * 0.1))
        hills.curveToPoint_controlPoint1_controlPoint2_(
            (width, height * 0.36), (width * 0.75, height * 0.46),
            (width * 0.9, height * 0.2))
        hills.lineToPoint_((width, 0))
        hills.closePath()
        hills.fill()
    NSGraphicsContext.restoreGraphicsState()
    return bytes(rep.representationUsingType_properties_(
        NSBitmapImageFileTypePNG, {}))


class FakeApp(object):
    def __init__(self, store):
        self.store = store

    def copyToPasteboard_(self, item):
        pass

    def copyStringToPasteboard_(self, text):
        pass

    def showHelp(self):
        pass


def render(view, name, appearance="NSAppearanceNameAqua"):
    view.window().setAppearance_(NSAppearance.appearanceNamed_(appearance))

    def dirty(v):
        v.setNeedsDisplay_(True)
        for sub in v.subviews():
            dirty(sub)
    dirty(view)
    view.displayIfNeeded()
    rep = view.bitmapImageRepForCachingDisplayInRect_(view.bounds())
    view.cacheDisplayInRect_toBitmapImageRep_(view.bounds(), rep)
    data = rep.representationUsingType_properties_(NSBitmapImageFileTypePNG, {})
    path = os.path.join(RAW, name)
    data.writeToFile_atomically_(path, True)
    print("wrote", path)


def main():
    NSApplication.sharedApplication()
    store = stache.Store(stache.DB_PATH)
    day = 86400

    texts = [
        ("Meeting moved to Thursday at 2:30 in the small conference room.", "Messages", 0.1),
        ("https://developer.apple.com/documentation/swiftui", "Safari", 0.3),
        ("git commit -m \"Fix scrolling in the sidebar\"", "Terminal", 0.6),
        ("Thanks for sending the final numbers. I'll fold them into the "
         "quarterly summary tonight and send the draft around in the morning.",
         "Mail", 1.2),
        ("1 cup flour\n2 eggs\n1/2 cup sugar\na pinch of salt\n1 tsp vanilla", "Notes", 1.5),
        ("Package 1Z999AA10123456784 is out for delivery.", "Safari", 2.2),
        ("The lighthouse keeper climbed the stairs each evening, lit the lamp, "
         "and wrote the weather in a small green notebook.", "Pages", 3.0),
        ("brew upgrade --cask", "Terminal", 4.1),
        ("Table for four at 7:30, window seat if they have one.", "Messages", 6.0),
    ]
    pics = [
        ("Preview", (0.98, 0.62, 0.38), (0.55, 0.28, 0.5), (1.0, 0.9, 0.6), 0.45, 960, 600),
        ("Preview", (0.45, 0.72, 0.95), (0.15, 0.3, 0.6), (1.0, 1.0, 0.9), 0.9, 960, 600),
        ("Preview", (0.62, 0.85, 0.7), (0.12, 0.4, 0.35), (1.0, 0.95, 0.75), 2.6, 960, 600),
    ]
    made = []
    for body, app, age in texts:
        item_id = store.add_text(body, app=app)
        made.append((item_id, age))
    for app, top, bottom, sun, age, w, h in pics:
        item_id = store.add_image(art_png(w, h, top, bottom, sun), w, h, app=app)
        made.append((item_id, age))
    note = store.add_note("Ideas for the weekend: farmers market, long walk, finish the book.")
    made.append((note, 1.8))
    store.close()

    # Spread the capture times over the past week, newest first.
    now = time.time()
    db = sqlite3.connect(stache.DB_PATH)
    for item_id, age in made:
        if item_id:
            db.execute("UPDATE items SET created = ? WHERE id = ?",
                       (now - age * day, item_id))
    db.execute("UPDATE items SET used = NULL")      # no "used ..." line on the cards
    db.commit()
    db.close()

    store = stache.Store(stache.DB_PATH)
    pinned = [i for i in store.items() if "Package" in (i.body or "") or "lighthouse" in (i.body or "")]
    for item in pinned[:1]:
        store.set_pinned(item.id, True)
    stache.apply_card_size()

    picker = stache.PickerController.alloc().initWithApp_(FakeApp(store))
    picker.panel.setFrame_display_(NSMakeRect(0, 0, 1500, 800), False)
    picker.reload()
    picker.grid.relayout()
    render(picker.panel.contentView(), "picker-grid.png")

    picker.panel.setFrame_display_(NSMakeRect(0, 0, 1500, 480), False)
    picker.search.setStringValue_("yesterday")
    picker.reload()
    picker.grid.relayout()
    print("search shows", len(picker.grid.items()), "clippings")
    render(picker.panel.contentView(), "picker-search.png")
    picker.search.setStringValue_("")

    _overrides[stache.DEF_LAYOUT] = "strip"
    strip = stache.PickerController.alloc().initWithApp_(FakeApp(store))
    strip.panel.setFrame_display_(
        NSMakeRect(0, 0, 1500, stache.STRIP_CONTENT_H + strip._chrome_(strip.panel)),
        False)
    strip.reload()
    strip.grid.relayout()
    render(strip.panel.contentView(), "picker-strip.png")

    class Fake(object):
        pass
    Fake.store = store
    prefs = stache.PrefsController.alloc().initWithApp_(Fake())
    prefs.refresh()
    render(prefs.panel.contentView(), "prefs.png")

    helper = stache.HelpController.alloc().initWithApp_(FakeApp(store))
    render(helper.panel.contentView(), "help.png")


if __name__ == "__main__":
    main()

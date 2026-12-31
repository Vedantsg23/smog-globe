"""Cut the station-board fonts down to the letters the city names need (3 MB becomes about 100 KB).

    pip install fonttools brotli uharfbuzz && npm install && python scripts/fonts.py
"""
import io
import re
import unicodedata
from pathlib import Path

import uharfbuzz as hb
from fontTools import subset
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "node_modules" / "@fontsource-variable"
OUT = ROOT / "public" / "fonts"
SCRIPTS = {"bangla": "bengali", "gujarati": "gujarati", "gurmukhi": "gurmukhi", "kannada": "kannada",
           "malayalam": "malayalam", "tamil": "tamil", "telugu": "telugu", "devanagari": "devanagari"}


def as_bytes(font: TTFont) -> bytes:
    font.flavor = None
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()


def shape(data: bytes, text: str) -> tuple[list[str], list[tuple]]:
    """How a text is really set: Indian scripts join and reorder letters. Gives the glyphs, and the
    outline box and position of each."""
    font, buffer = hb.Font(hb.Face(data)), hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer)
    order = TTFont(io.BytesIO(data)).getGlyphOrder()
    glyphs = [i.codepoint for i in buffer.glyph_infos]
    boxes = [tuple(font.get_glyph_extents(g)) for g in glyphs]
    return [order[g] for g in glyphs], [(box, p.x_advance, p.x_offset, p.y_offset) for box, p in zip(boxes, buffer.glyph_positions)]


def keep_classes(font: TTFont):
    """The cutter drops the table that says which glyphs are marks when none are left in it. Browsers
    then guess, take Kannada and Telugu vowel signs for marks, and stop joining them to their letter."""
    if "GDEF" in font and font["GDEF"].table.GlyphClassDef:
        return
    if "GDEF" not in font:
        font["GDEF"] = newTable("GDEF")
        font["GDEF"].table = otTables.GDEF()
        font["GDEF"].table.Version = 0x00010000
        for part in ("AttachList", "LigCaretList", "MarkAttachClassDef"):
            setattr(font["GDEF"].table, part, None)
    font["GDEF"].table.GlyphClassDef = otTables.GlyphClassDef()
    font["GDEF"].table.GlyphClassDef.classDefs = {".notdef": 1}


rows = re.findall(r'hi: "([^"]+)"(?:, local: "([^"]+)", script: "(\w+)")?', (ROOT / "lib" / "cities.ts").read_text())
names: dict[str, list[str]] = {script: [] for script in [*SCRIPTS, "urdu"]}
for hindi, local, script in rows:
    names["devanagari"].append(hindi)
    if local:
        names[script].append(local)

OUT.mkdir(parents=True, exist_ok=True)
for script, words in names.items():
    if script == "urdu":
        src, axes = FONTS / "noto-nastaliq-urdu/files/noto-nastaliq-urdu-arabic-wght-normal.woff2", {"wght": 700}
    else:
        src, axes = FONTS / f"anek-{script}/files/anek-{script}-{SCRIPTS[script]}-standard-normal.woff2", {"wght": 700, "wdth": 100}
    full = as_bytes(instancer.instantiateVariableFont(TTFont(src), axes))
    before = [shape(full, w) for w in words]

    font = TTFont(io.BytesIO(full))
    options = subset.Options(layout_features=["*"], layout_scripts=["*"], notdef_outline=True)
    cutter = subset.Subsetter(options)
    # the letters, the parts that two-piece vowel signs split into, and every joined form
    text = "".join(words)
    cutter.populate(text=text + unicodedata.normalize("NFD", text) + " \u200c\u200d", glyphs={g for glyphs, _ in before for g in glyphs})
    cutter.subset(font)
    keep_classes(font)
    data = as_bytes(font)
    for word, (_, look) in zip(words, before):
        assert shape(data, word)[1] == look, f"{word} is set differently after cutting"
    font.flavor = "woff2"
    font.save(OUT / f"board-{script}.woff2")
    print(f"{script:11} {len(words):3} names  {(OUT / f'board-{script}.woff2').stat().st_size / 1024:.1f} KB")

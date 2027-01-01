"""Ant Sans 1.200. Fit Latin letters for UI text at the original optical size."""
from math import radians, tan
from fontTools.misc.roundTools import otRound

# Advance reduction per class. Keep the sidebearings of broad letters,
# the stems of i/l/I, all combining marks, punctuation and figure widths.
RATES = {
    **dict.fromkeys("abcegdnophqu", .035),
    **dict.fromkeys("mw", .038),
    **dict.fromkeys("frtJ", .020),
    **dict.fromkeys(["AE", "OE", "ae", "oe", "oslash", "Oslash", "Eth",
                     "dcroat", "eth", "hbar", "Hbar", "Lslash", "lslash",
                     "Eng", "eng", "germandbls", "uni1E9E", "Thorn", "thorn",
                     "uni0259", "uni018F", "fi"], .030),
}
LETTERS = set("ABCDEFGHJKLMNOPQRSTUVWXYZabcdefghkmnopqrstuvwxyz") | set(RATES)
RIGHT_MARKS = {"uni031B", "uni0328", "uni0328.case", "periodcentered",
               "uni030C.alt", "uni0315"}


def compact_latin(font):
    """Run once on the cleaned, flattened 1.100 geometry, before serialization."""
    glyf, metrics = font["glyf"], font["hmtx"].metrics
    weight = font["OS/2"].usWeightClass
    # Give the heaviest cuts extra counter space.
    factor = 1 - .24 * max(0, weight - 700) / 300
    slant = tan(radians(10)) if font["post"].italicAngle else 0
    cuts = {}
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        base = name.split(".ss")[0]
        if base not in LETTERS or glyph.isComposite() or glyph.numberOfContours < 1:
            continue
        advance = metrics[name][0]
        cut = otRound(advance * RATES.get(base, .030) * factor)
        cuts[name] = cut
        # Work across the unslanted shape. Leave two edge bands at their
        # original thickness and take space out of the middle of each bowl.
        points = glyph.coordinates
        xs = [x - slant * y for x, y in points]
        left, right = min(xs), max(xs)
        band = min(.36, .16 + .00020 * weight)
        for i, raw in enumerate(xs):
            t = (raw - left) / (right - left)
            if base == "m":
                # Each shoulder contributes half, holding the centre stem.
                side = int(t >= .5)
                shift = (side + min(1, max(0, (2*t-side-.31)/.38))) / 2
            elif base in "aobcegdhnopquODGCHU":
                shift = min(1, max(0, (t-band)/(1-2*band)))
            else:
                shift = t
            x, y = points[i]
            points[i] = (x - otRound(shift * cut), y)
        glyph.recalcBounds(glyf)
        metrics[name] = (advance - cut, glyph.xMin)

    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if not glyph.isComposite():
            continue
        parts = glyph.components
        cut = cuts.get(parts[0].glyphName, 0)
        if name in ("IJ", "ij", "fl", "uni20A8"):
            parts[1].x -= cut
            cut += cuts.get(parts[1].glyphName, 0)
        elif cut:
            for part in parts[1:]:
                # Horn follows the right shoulder. Keep stacked marks together.
                part.x -= cut if part.glyphName in RIGHT_MARKS else otRound(cut / 2)
        if cut:
            glyph.recalcBounds(glyf)
            metrics[name] = (metrics[name][0] - cut, glyph.xMin)
            cuts[name] = cut

    # Apply the corresponding offsets to mark-to-base anchors. Copy on
    # write because several glyphs may share a single anchor record.
    from copy import deepcopy
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for st in lookup.SubTable:
            st = getattr(st, "ExtSubTable", st)
            if st.LookupType != 4:
                continue
            for i, name in enumerate(st.BaseCoverage.glyphs):
                if name not in cuts:
                    continue
                rec = deepcopy(st.BaseArray.BaseRecord[i])
                for anchor in rec.BaseAnchor:
                    if anchor:
                        anchor.XCoordinate -= otRound(cuts[name] / 2)
                st.BaseArray.BaseRecord[i] = rec

#pragma once

namespace four::ui
{
/** The bar's ink mode. Light ink (white) on dark plates, dark ink (black) on light plates (TOP_BAR_SPEC §4, §6). */
enum class InkMode { light, dark };

/** Shared drawing rules of the bar and the menu: fonts, ink, the 75-degree cut, tracked text, pixel snapping. */
struct Style
{
    // -- fonts (embedded; a system font is never used) --------------------------------------------------------
    static juce::Typeface::Ptr uiTypeface();    // Archivo Narrow 600
    static juce::Typeface::Ptr monoTypeface();  // IBM Plex Mono 500
    static juce::Font uiFont (float sizePx);
    static juce::Font monoFont (float sizePx);

    /** A run of text with CSS-style letter spacing (added after every character, the last included). */
    struct Text
    {
        juce::Font font { juce::FontOptions{} };
        juce::String text;
        float trackingPx = 0.0f;
        float width() const;
        juce::Path path (float x, float baselineY) const;
        /** Baseline that centres a CSS line box (line-height 1) on centreY. */
        float baselineFor (float centreY) const;
    };
    static Text uiText (const juce::String& s, float sizePx = topbar::kFontUiSize, float trackingEm = topbar::kFontUiTrackingEm);
    static Text nameText (const juce::String& s);
    static Text monoText (const juce::String& s, float sizePx = topbar::kFontPresetSize);
    /** The text with "..." at the end so it fits maxWidth (CSS text-overflow: ellipsis). */
    static Text ellipsised (Text t, float maxWidth);

    // -- ink -------------------------------------------------------------------------------------------------
    static juce::Colour ink (InkMode m)            { return juce::Colour (m == InkMode::light ? topbar::lightInk::kInk : topbar::darkInk::kInk); }
    static juce::Colour argb (unsigned v)          { return juce::Colour ((juce::uint32) v); }
    static void drawInkPath (juce::Graphics&, const juce::Path&, juce::Colour fill, InkMode, bool withShadow);

    // -- the 75-degree cut -----------------------------------------------------------------------------------
    /** Parallelogram (0,0) (W-c,0) (W,H) (c,H), c = cutOffset * H / controlHeight, inset by `inset` on every side. */
    static juce::Path cutBox (juce::Rectangle<float> r, float inset = 0.0f);
    /** Outline + optional fill, the stroke snapped to whole device pixels (TOP_BAR_SPEC §7). */
    static void drawCutFrame (juce::Graphics&, juce::Rectangle<float> r, juce::Colour stroke, juce::Colour fill, bool outline);

    /** Device pixels per logical pixel of this context (host scale x display scale). */
    static float deviceScale (juce::Graphics& g);
    /** Outline width in logical px: 1 device px at 100 and 125 %, 2 at 150 and 200 %. */
    static float strokeFor (juce::Graphics& g);
    /** Moves a rectangle so its edges sit on device pixel boundaries (outlines then stay crisp). */
    static juce::Rectangle<float> snap (juce::Graphics& g, juce::Rectangle<float> r);

    /** Gaussian blur with standard deviation sigma px, edges clamped (CSS backdrop-filter: blur(sigma)). */
    static juce::Image blurred (const juce::Image& src, float sigma);

    // -- icons (14 x 14 viewbox, from the reference page) ----------------------------------------------------
    static void drawIcon (juce::Graphics&, const juce::String& name, juce::Rectangle<float> box, juce::Colour);
    static void drawGlyph (juce::Graphics&, juce::juce_wchar ch, juce::Rectangle<float> box, juce::Colour, float strokePx = 1.4f);
};
} // namespace four::ui

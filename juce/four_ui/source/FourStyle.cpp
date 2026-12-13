namespace four::ui
{
static juce::Typeface::Ptr loadTypeface (const unsigned char* data, size_t size)
{
    return juce::Typeface::createSystemTypefaceFor (data, size);
}

juce::Typeface::Ptr Style::uiTypeface()
{
    static juce::Typeface::Ptr t = loadTypeface (fontdata::archivoNarrow600, fontdata::archivoNarrow600Size);
    return t;
}

juce::Typeface::Ptr Style::monoTypeface()
{
    static juce::Typeface::Ptr t = loadTypeface (fontdata::ibmPlexMono500, fontdata::ibmPlexMono500Size);
    return t;
}

// CSS font-size is the em size: JUCE's point height is the same measure.
juce::Font Style::uiFont (float px)   { return juce::Font (juce::FontOptions{}.withTypeface (uiTypeface()).withPointHeight (px).withMetricsKind (juce::TypefaceMetricsKind::portable)); }
juce::Font Style::monoFont (float px) { return juce::Font (juce::FontOptions{}.withTypeface (monoTypeface()).withPointHeight (px).withMetricsKind (juce::TypefaceMetricsKind::portable)); }

float Style::Text::width() const
{
    return juce::GlyphArrangement::getStringWidth (font, text) + trackingPx * (float) text.length();
}

juce::Path Style::Text::path (float x, float baselineY) const
{
    juce::GlyphArrangement ga;
    ga.addLineOfText (font, text, x, baselineY);
    for (int i = 1; i < ga.getNumGlyphs(); ++i)
        ga.moveRangeOfGlyphs (i, 1, trackingPx * (float) i, 0.0f);
    juce::Path p;
    ga.createPath (p);
    return p;
}

float Style::Text::baselineFor (float centreY) const
{
    // CSS line-height 1: the em box is centred, the baseline sits at centre + (ascent - descent) / 2
    return centreY + (font.getAscent() - font.getDescent()) * 0.5f;
}

Style::Text Style::uiText (const juce::String& s, float px, float em)
{
    return { uiFont (px), topbar::kFontUiUpper ? s.toUpperCase() : s, em * px };
}

Style::Text Style::nameText (const juce::String& s)
{
    return { uiFont (topbar::kFontNameSize), s.toUpperCase(), topbar::kFontNameTrackingEm * topbar::kFontNameSize };
}

Style::Text Style::monoText (const juce::String& s, float px)
{
    return { monoFont (px), s, topbar::kFontPresetTrackingEm * px };
}

Style::Text Style::ellipsised (Text t, float maxWidth)
{
    if (t.width() <= maxWidth + 0.01f)
        return t;
    const juce::String dots = juce::String::charToString ((juce::juce_wchar) 0x2026);
    juce::String s = t.text;
    while (s.isNotEmpty())
    {
        s = s.dropLastCharacters (1);
        Text c = t;
        c.text = s.trimEnd() + dots;
        if (c.width() <= maxWidth + 0.01f)
            return c;
    }
    t.text = dots;
    return t;
}

void Style::drawInkPath (juce::Graphics& g, const juce::Path& p, juce::Colour fill, InkMode m, bool withShadow)
{
    if (withShadow)
    {
        const bool light = m == InkMode::light;
        const auto col = argb (light ? topbar::lightInk::kTextShadowArgb : topbar::darkInk::kTextShadowArgb);
        const float dx = light ? topbar::lightInk::kTextShadowX : topbar::darkInk::kTextShadowX;
        const float dy = light ? topbar::lightInk::kTextShadowY : topbar::darkInk::kTextShadowY;
        const float blur = light ? topbar::lightInk::kTextShadowBlur : topbar::darkInk::kTextShadowBlur;
        if (blur > 0.0f)
            juce::DropShadow (col, juce::jmax (1, juce::roundToInt (blur)), { juce::roundToInt (dx), juce::roundToInt (dy) }).drawForPath (g, p);
        else
        {
            g.setColour (col);
            g.fillPath (p, juce::AffineTransform::translation (dx, dy));
        }
    }
    g.setColour (fill);
    g.fillPath (p);
}

juce::Path Style::cutBox (juce::Rectangle<float> r, float s)
{
    const float c = topbar::kCutOffset * r.getHeight() / topbar::kControlHeight;
    juce::Path p;
    p.startNewSubPath (r.getX() + s, r.getY() + s);
    p.lineTo (r.getRight() - c - s, r.getY() + s);
    p.lineTo (r.getRight() - s, r.getBottom() - s);
    p.lineTo (r.getX() + c + s, r.getBottom() - s);
    p.closeSubPath();
    return p;
}

float Style::deviceScale (juce::Graphics& g)
{
    return juce::jmax (0.25f, g.getInternalContext().getPhysicalPixelScaleFactor());
}

float Style::strokeFor (juce::Graphics& g)
{
    const float s = deviceScale (g);
    return juce::jmax (1.0f, std::round (topbar::kStroke * s)) / s;
}

juce::Rectangle<float> Style::snap (juce::Graphics& g, juce::Rectangle<float> r)
{
    const float s = deviceScale (g);
    const float x0 = std::round (r.getX() * s) / s, y0 = std::round (r.getY() * s) / s;
    const float x1 = std::round (r.getRight() * s) / s, y1 = std::round (r.getBottom() * s) / s;
    return { x0, y0, x1 - x0, y1 - y0 };
}

void Style::drawCutFrame (juce::Graphics& g, juce::Rectangle<float> r, juce::Colour stroke, juce::Colour fill, bool outline)
{
    const float sw = strokeFor (g);
    const auto p = cutBox (snap (g, r), sw * 0.5f);
    if (! fill.isTransparent())
    {
        g.setColour (fill);
        g.fillPath (p);
    }
    if (outline)
    {
        g.setColour (stroke);
        g.strokePath (p, juce::PathStrokeType (sw));
    }
}

void Style::drawIcon (juce::Graphics& g, const juce::String& name, juce::Rectangle<float> box, juce::Colour c)
{
    struct Stroke { const char* d; float w; };
    static const std::map<juce::String, std::vector<Stroke>> strokes {
        { "chevron-left",  { { "M9 2 4 7l5 5", 1.8f } } },
        { "chevron-right", { { "m5 2 5 5-5 5", 1.8f } } },
        { "disk",          { { "M2 2h8l2 2v8H2z M4.5 2v3.5h5V2 M4 12V8.5h6V12", 1.3f } } },
        { "revert",        { { "M3.5 4.5A4.5 4.5 0 1 1 2.6 8.6", 1.5f }, { "M1.5 1.8v3.6h3.6", 1.5f } } },
        { "gear",          { { "M9.2 7A2.2 2.2 0 1 1 4.8 7A2.2 2.2 0 1 1 9.2 7z", 1.4f },
                             { "M7 1v2.2M7 10.8V13M1 7h2.2M10.8 7H13M2.8 2.8l1.6 1.6M9.6 9.6l1.6 1.6M2.8 11.2l1.6-1.6M9.6 4.4l1.6-1.6", 1.4f } } },
    };
    const auto t = juce::AffineTransform::scale (box.getWidth() / 14.0f, box.getHeight() / 14.0f).translated (box.getX(), box.getY());
    g.setColour (c);
    if (name == "dots")
    {
        for (float cx : { 3.0f, 7.0f, 11.0f })
        {
            juce::Path p;
            p.addEllipse (cx - 1.3f, 7.0f - 1.3f, 2.6f, 2.6f);
            g.fillPath (p, t);
        }
        return;
    }
    auto it = strokes.find (name);
    if (it == strokes.end())
        return;
    for (auto& s : it->second)
    {
        auto p = juce::Drawable::parseSVGPath (s.d);
        g.strokePath (p, juce::PathStrokeType (s.w * box.getWidth() / 14.0f, juce::PathStrokeType::mitered, juce::PathStrokeType::butt), t);
    }
}

void Style::drawGlyph (juce::Graphics& g, juce::juce_wchar ch, juce::Rectangle<float> b, juce::Colour c, float strokePx)
{
    // shapes for the few symbols the two fonts lack (the browser reference takes them from a fallback font)
    g.setColour (c);
    juce::Path p;
    if (ch == 0x25BC)        // down-pointing triangle
    {
        p.addTriangle (b.getX(), b.getY(), b.getRight(), b.getY(), b.getCentreX(), b.getBottom());
        g.fillPath (p);
    }
    else if (ch == 0x2715)   // multiplication x
    {
        p.startNewSubPath (b.getTopLeft()); p.lineTo (b.getBottomRight());
        p.startNewSubPath (b.getTopRight()); p.lineTo (b.getBottomLeft());
        g.strokePath (p, juce::PathStrokeType (strokePx));
    }
    else if (ch == 0x2605)   // black star
    {
        p.addStar (b.getCentre(), 5, b.getWidth() * 0.21f, b.getWidth() * 0.5f, 0.0f);
        g.fillPath (p);
    }
}

juce::Image Style::blurred (const juce::Image& src, float sigma)
{
    // separable gaussian (CSS backdrop-filter: blur(sigma))
    if (! src.isValid() || sigma <= 0.0f)
        return src;
    const int r = (int) std::ceil (sigma * 3.0f), w = src.getWidth(), h = src.getHeight();
    std::vector<float> k ((size_t) (2 * r + 1));
    float sum = 0;
    for (int i = -r; i <= r; ++i) sum += k[(size_t) (i + r)] = std::exp (-(float) (i * i) / (2 * sigma * sigma));
    for (auto& v : k) v /= sum;
    std::vector<float> a ((size_t) (w * h * 4)), b (a.size());
    {
        const juce::Image::BitmapData d (src, juce::Image::BitmapData::readOnly);
        for (int y = 0; y < h; ++y)
            for (int x = 0; x < w; ++x)
            {
                const auto c = d.getPixelColour (x, y);
                float* p = &a[(size_t) ((y * w + x) * 4)];
                p[0] = c.getFloatRed(); p[1] = c.getFloatGreen(); p[2] = c.getFloatBlue(); p[3] = c.getFloatAlpha();
            }
    }
    auto pass = [&] (const std::vector<float>& in, std::vector<float>& out, bool horiz)
    {
        for (int y = 0; y < h; ++y)
            for (int x = 0; x < w; ++x)
                for (int ch = 0; ch < 4; ++ch)
                {
                    float s = 0;
                    for (int i = -r; i <= r; ++i)
                    {
                        const int xx = horiz ? juce::jlimit (0, w - 1, x + i) : x, yy = horiz ? y : juce::jlimit (0, h - 1, y + i);
                        s += in[(size_t) ((yy * w + xx) * 4 + ch)] * k[(size_t) (i + r)];
                    }
                    out[(size_t) ((y * w + x) * 4 + ch)] = s;
                }
    };
    pass (a, b, true);
    pass (b, a, false);
    juce::Image out (juce::Image::ARGB, w, h, false);
    juce::Image::BitmapData d (out, juce::Image::BitmapData::writeOnly);
    for (int y = 0; y < h; ++y)
        for (int x = 0; x < w; ++x)
        {
            const float* p = &a[(size_t) ((y * w + x) * 4)];
            d.setPixelColour (x, y, juce::Colour::fromFloatRGBA (p[0], p[1], p[2], p[3]));
        }
    return out;
}
} // namespace four::ui

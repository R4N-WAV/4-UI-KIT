namespace four::ui
{
namespace
{
    // fixed spacing inside items, as in reference/top_bar/index.html (not separate tokens)
    constexpr float kLabelGap = 7.0f;        // LED to "BYPASS"
    constexpr float kArrowGap = 6.0f;        // preset name to the arrow
    constexpr float kArrowAdvanceEm = 0.78f; // width of the arrow glyph box, in em of its size

    bool inList (const char* const* list, int n, const juce::String& id)
    {
        for (int i = 0; i < n; ++i)
            if (id == list[i])
                return true;
        return false;
    }
    bool isPairSecond (const juce::String& id, const juce::String& prev)
    {
        for (int i = 0; i + 1 < topbar::kPairsCount; i += 2)
            if (id == topbar::kPairs[i + 1] && prev == topbar::kPairs[i])
                return true;
        return false;
    }
}

juce::String TopBar::labelFor (const juce::String& id)
{
    for (int i = 0; i < topbar::kLabelIdsCount; ++i)
        if (id == topbar::kLabelIds[i])
            return juce::String::fromUTF8 (topbar::kLabels[i]);
    return id;
}

juce::String TopBar::accessibleName (const juce::String& id)
{
    static const std::map<juce::String, juce::String> n {
        { "prev", "Previous preset" }, { "next", "Next preset" }, { "preset", "Preset menu" }, { "save", "Save preset" },
        { "revert", "Revert preset" }, { "a", "Compare slot A" }, { "b", "Compare slot B" }, { "copy", "Copy slot" },
        { "paste", "Paste slot" }, { "settings", "Settings" }, { "menu", "More" }, { "bypass", "Bypass plugin" } };
    auto it = n.find (id);
    return it != n.end() ? it->second : id;
}

//==============================================================================================================
class TopBar::Key : public juce::Button
{
public:
    Key (TopBar& b, const juce::String& keyId) : juce::Button (keyId), bar (b), id (keyId)
    {
        setTitle (accessibleName (id));
        setWantsKeyboardFocus (true);
        setMouseClickGrabsKeyboardFocus (false);   // the focus ring is for keyboard use
        setTriggeredOnMouseDown (false);
    }

    float contentWidth() const
    {
        if (id == "preset")
            return 0.0f;
        const auto label = labelFor (id);
        if (label.startsWith ("icon:"))
            return topbar::kIconSize;
        float w = Style::uiText (label).width();
        if (id == "bypass")
            w += topbar::kLedWidth + kLabelGap;
        return w;
    }

    float preferredWidth() const { return juce::jmax (topbar::kKeyMinWidth, 2.0f * topbar::kKeyPadX + contentWidth()); }

    bool isOn() const
    {
        return (id == "a" && bar.activeSlot == 0) || (id == "b" && bar.activeSlot == 1) || (id == "bypass" && bar.bypassed);
    }

    using juce::Button::clicked;
    void clicked() override { bar.keyClicked (id); }

    bool keyPressed (const juce::KeyPress& k) override
    {
        if (id == "preset" && k.isKeyCode (juce::KeyPress::leftKey))  { bar.keyClicked ("prev"); return true; }
        if (id == "preset" && k.isKeyCode (juce::KeyPress::rightKey)) { bar.keyClicked ("next"); return true; }
        if (k.isKeyCode (juce::KeyPress::returnKey) || k.isKeyCode (juce::KeyPress::spaceKey)) { triggerClick(); return true; }
        return juce::Button::keyPressed (k);
    }

    void paintButton (juce::Graphics& g, bool over, bool down) override
    {
        const auto inkC = bar.inkColour();
        const bool on = isOn();
        over = (over && isEnabled()) || bar.forcedHover == id;
        down = (down && isEnabled()) || bar.forcedPressed == id;
        const auto r = frame;

        juce::Colour fill = juce::Colours::transparentBlack;
        if (id == "preset")
            fill = Style::argb (bar.ink == InkMode::light ? topbar::lightInk::kPresetFillArgb : topbar::darkInk::kPresetFillArgb);
        if (over) fill = inkC.withAlpha (topbar::kHoverFillOpacity);
        if (down) fill = inkC.withAlpha (topbar::kPressedFillOpacity);
        if (on)   fill = inkC;
        Style::drawCutFrame (g, r, inkC, fill, true);

        const auto c = on ? bar.plateBase : inkC;
        const float cy = r.getCentreY();
        if (id == "preset")
        {
            paintPreset (g, r, c);
            return;
        }
        const auto label = labelFor (id);
        const float w = contentWidth();
        float x = r.getCentreX() - w * 0.5f;
        if (label.startsWith ("icon:"))
        {
            Style::drawIcon (g, label.substring (5), { x, cy - topbar::kIconSize * 0.5f, topbar::kIconSize, topbar::kIconSize }, c);
            return;
        }
        if (id == "bypass")
        {
            const float lw = topbar::kLedWidth, lh = topbar::kLedHeight, lc = lh * topbar::kCutOffset / topbar::kControlHeight;
            const float ly = cy - lh * 0.5f;
            juce::Path led;
            led.startNewSubPath (x, ly); led.lineTo (x + lw - lc, ly); led.lineTo (x + lw, ly + lh); led.lineTo (x + lc, ly + lh); led.closeSubPath();
            if (bar.bypassed)
            {
                juce::DropShadow (Style::argb (topbar::kLed), (int) topbar::kLedGlowBlur, {}).drawForPath (g, led);
                g.setColour (Style::argb (topbar::kLed));
            }
            else
                g.setColour (Style::argb (bar.ink == InkMode::light ? topbar::lightInk::kLedOffArgb : topbar::darkInk::kLedOffArgb));
            g.fillPath (led);
            x += lw + kLabelGap;
        }
        const auto t = Style::uiText (label);
        Style::drawInkPath (g, t.path (x, t.baselineFor (cy)), c, bar.ink, ! on);
    }

    void paintPreset (juce::Graphics& g, juce::Rectangle<float> r, juce::Colour c)
    {
        const auto inner = r.reduced (topbar::kPresetPadX, 0.0f);
        const float cy = r.getCentreY();
        const float arrowW = kArrowAdvanceEm * topbar::kFontPresetArrowSize;
        const auto edited = Style::monoText (bar.presetEdited ? labelFor ("presetEdited") : juce::String());
        const auto name = Style::ellipsised (Style::monoText (bar.presetName),
                                             inner.getWidth() - edited.width() - kArrowGap - arrowW);
        const float base = name.baselineFor (cy);
        Style::drawInkPath (g, name.path (inner.getX(), base), c, bar.ink, true);
        if (bar.presetEdited)
            Style::drawInkPath (g, edited.path (inner.getX() + name.width(), base), c, bar.ink, true);
        // the arrow: a triangle in the glyph box, on the text baseline band
        const float s = topbar::kFontPresetArrowSize;
        const juce::Rectangle<float> box (inner.getRight() - arrowW + 0.12f * s, cy - 0.22f * s, arrowW - 0.24f * s, 0.48f * s);
        Style::drawGlyph (g, 0x25BC, box, c.withMultipliedAlpha (topbar::kFontPresetArrowOpacity));
    }

    /** The exact (fractional) item box in this component's coordinates: the component itself is whole pixels. */
    juce::Rectangle<float> frame;

private:
    TopBar& bar;
    juce::String id;
};

//==============================================================================================================
TopBar::TopBar()
{
    setOpaque (false);
    setInterceptsMouseClicks (false, true);
    for (int i = 0; i < topbar::kOrderCount; ++i)
    {
        const juce::String id (topbar::kOrder[i]);
        if (id == "mark" || id == "name" || id == "separator" || id == "spacer" || keys.count (id))
            continue;
        auto k = std::make_unique<Key> (*this, id);
        addAndMakeVisible (*k);
        keys[id] = std::move (k);
    }
    keys["paste"]->setEnabled (false);
    keys["paste"]->setAlpha (topbar::kDisabledOpacity);
}

TopBar::~TopBar() = default;

void TopBar::setInkMode (InkMode m)                 { ink = m; repaint(); for (auto& k : keys) k.second->repaint(); }
void TopBar::setPlateBase (juce::Colour c)          { plateBase = c; repaint(); for (auto& k : keys) k.second->repaint(); }
void TopBar::setProductName (const juce::String& n) { productName = n; resized(); repaint(); }
void TopBar::setMarkImages (juce::Image w, juce::Image b) { markWhite = w; markBlack = b; resized(); repaint(); }
void TopBar::setPresetName (const juce::String& n, bool e) { presetName = n; presetEdited = e; keys["preset"]->repaint(); }
void TopBar::setActiveSlot (int s)                  { activeSlot = s; keys["a"]->repaint(); keys["b"]->repaint(); }
void TopBar::setBypassed (bool b)                   { bypassed = b; keys["bypass"]->repaint(); }
void TopBar::setPasteEnabled (bool e)
{
    keys["paste"]->setEnabled (e);
    keys["paste"]->setAlpha (e ? 1.0f : topbar::kDisabledOpacity);
}

void TopBar::attachBypassParameter (juce::RangedAudioParameter& p, juce::UndoManager* um)
{
    bypassAttachment = std::make_unique<juce::ParameterAttachment> (p, [this] (float v) { setBypassed (v >= 0.5f); }, um);
    bypassAttachment->sendInitialUpdate();
}

void TopBar::setForcedState (const juce::String& h, const juce::String& p, const juce::String& f)
{
    forcedHover = h; forcedPressed = p; forcedFocus = f;
    repaint();
    for (auto& k : keys) k.second->repaint();
}

void TopBar::keyClicked (const juce::String& id)
{
    auto call = [] (auto& fn) { if (fn) fn(); };
    if (id == "prev") call (onPrevPreset);
    else if (id == "next") call (onNextPreset);
    else if (id == "preset") call (onOpenPresetMenu);
    else if (id == "save") call (onSavePreset);
    else if (id == "revert") call (onRevertPreset);
    else if (id == "copy") call (onCopySlot);
    else if (id == "paste") call (onPasteSlot);
    else if (id == "settings") call (onSettings);
    else if (id == "menu") call (onMenu);
    else if (id == "a" || id == "b")
    {
        setActiveSlot (id == "a" ? 0 : 1);
        if (onSelectSlot) onSelectSlot (activeSlot);
    }
    else if (id == "bypass")
    {
        if (bypassAttachment)
            bypassAttachment->setValueAsCompleteGesture (bypassed ? 0.0f : 1.0f);   // one automation gesture
        else
        {
            setBypassed (! bypassed);
            if (onBypassChanged) onBypassChanged (bypassed);
        }
    }
}

void TopBar::addCompactItemsTo (juce::PopupMenu& m)
{
    if (! compact)
        return;
    m.addItem ("Revert preset", [this] { keyClicked ("revert"); });
    m.addItem ("Copy slot", [this] { keyClicked ("copy"); });
    m.addItem ("Paste slot", keys["paste"]->isEnabled(), false, [this] { keyClicked ("paste"); });
    m.addItem ("Settings", [this] { keyClicked ("settings"); });
    m.addSeparator();
}

juce::Rectangle<int> TopBar::getPresetWindowBounds() const { return keys.at ("preset")->getBounds(); }

float TopBar::markWidth() const
{
    const auto& img = markWhite.isValid() ? markWhite : markBlack;
    if (! img.isValid())
        return 0.0f;
    return topbar::kMarkHeight * (float) img.getWidth() / (float) img.getHeight();
}

void TopBar::layoutItems()
{
    const float W = (float) getWidth(), cy = topbar::kBarHeight * 0.5f;
    compact = W < topbar::kCompactBreakpoint;
    struct L { juce::String id; float w, ml, mr, h; };
    std::vector<L> v;
    juce::String prev;
    for (int i = 0; i < topbar::kOrderCount; ++i)
    {
        const juce::String id (topbar::kOrder[i]);
        if (compact && inList (topbar::kCompactHidden, topbar::kCompactHiddenCount, id))
            continue;
        L l { id, 0.0f, 0.0f, 0.0f, topbar::kControlHeight };
        if (id == "mark")           { l.w = markWidth(); l.mr = topbar::kMarkGapRight; l.h = topbar::kMarkHeight; }
        else if (id == "name")      { l.w = Style::nameText (productName).width(); l.ml = l.mr = topbar::kNameGapX; l.h = topbar::kFontNameSize; }
        else if (id == "separator") { l.w = topbar::kSeparatorBox; }
        else if (id == "spacer")    { l.h = 0.0f; }
        else if (id == "preset")    { l.w = compact ? 0.0f : juce::jmin (topbar::kPresetMaxWidth, W * topbar::kPresetWidthFraction); }
        else                        { l.w = keys[id]->preferredWidth(); }
        if (isPairSecond (id, prev))
            l.ml += topbar::kPairGap - topbar::kItemGap;
        prev = id;
        v.push_back (l);
    }
    float used = topbar::kItemGap * (float) (v.size() - 1);
    for (auto& l : v) used += l.w + l.ml + l.mr;
    const float free = W - 2.0f * topbar::kPadX - used;
    for (auto& l : v)
    {
        if (! compact && l.id == "spacer") l.w = juce::jmax (0.0f, free);
        if (compact && l.id == "preset")   l.w = juce::jmax (topbar::kCompactPresetMinWidth, free);
    }
    items.clear();
    float x = topbar::kPadX;
    for (auto& l : v)
    {
        x += l.ml;
        items.push_back ({ l.id, { x, cy - l.h * 0.5f, l.w, l.h } });
        x += l.w + l.mr + topbar::kItemGap;
    }
}

bool TopBar::fits() const
{
    if (items.empty())
        return true;
    const float W = (float) getWidth();
    bool ok = items.back().bounds.getRight() <= W - topbar::kPadX + 0.5f;
    for (size_t i = 0; i + 1 < items.size(); ++i)
        if (items[i].id == "preset")
            ok = ok && items[i].bounds.getRight() <= items[i + 1].bounds.getX() + 0.01f;
    return ok;
}

void TopBar::resized()
{
    layoutItems();
    for (auto& k : keys)
        k.second->setVisible (false);
    for (auto& it : items)
        if (auto f = keys.find (it.id); f != keys.end())
        {
            const auto ib = it.bounds.getSmallestIntegerContainer();
            f->second->setBounds (ib);
            f->second->frame = it.bounds - ib.getPosition().toFloat();
            f->second->setVisible (true);
        }
}

void TopBar::paint (juce::Graphics& g)
{
    const float W = (float) getWidth(), H = topbar::kBarHeight;
    const bool light = ink == InkMode::light;
    // the legibility shade (the bar has no surface of its own)
    g.setGradientFill (juce::ColourGradient (Style::argb (light ? topbar::lightInk::kShadeTopArgb : topbar::darkInk::kShadeTopArgb), 0, 0,
                                             Style::argb (light ? topbar::lightInk::kShadeBottomArgb : topbar::darkInk::kShadeBottomArgb), 0, H, false));
    g.fillRect (0.0f, 0.0f, W, H);
    // the bottom rule, snapped to whole device pixels
    const float t = Style::strokeFor (g) * topbar::kRuleThickness;
    g.setColour (inkColour().withAlpha (topbar::kRuleOpacity));
    g.fillRect (Style::snap (g, { topbar::kRuleInsetX, H - t, W - 2.0f * topbar::kRuleInsetX, t }));

    for (auto& it : items)
    {
        const auto b = it.bounds;
        if (it.id == "mark")
        {
            const auto& img = light ? markWhite : markBlack;
            if (img.isValid())
            {
                g.setImageResamplingQuality (juce::Graphics::highResamplingQuality);
                g.setOpacity (1.0f);   // drawImage takes the current colour's opacity
                g.drawImage (img, b, juce::RectanglePlacement::stretchToFit);
            }
        }
        else if (it.id == "name")
        {
            const auto n = Style::nameText (productName);
            Style::drawInkPath (g, n.path (b.getX(), n.baselineFor (b.getCentreY())), inkColour(), ink, true);
        }
        else if (it.id == "separator")
        {
            juce::Path p;
            const float s = topbar::kSeparatorStroke, c = topbar::kCutOffset;
            p.startNewSubPath (b.getX(), b.getY()); p.lineTo (b.getX() + s, b.getY());
            p.lineTo (b.getX() + c + s, b.getBottom()); p.lineTo (b.getX() + c, b.getBottom()); p.closeSubPath();
            g.setColour (inkColour().withAlpha (topbar::kSeparatorOpacity));
            g.fillPath (p);
        }
    }
}

void TopBar::paintOverChildren (juce::Graphics& g)
{
    for (auto& k : keys)
    {
        if (! k.second->isVisible())
            continue;
        if (k.second->hasKeyboardFocus (false) || forcedFocus == k.first)
        {
            const auto r = (k.second->frame + k.second->getPosition().toFloat()).expanded (topbar::kFocusOffset);
            Style::drawCutFrame (g, r, inkColour().withAlpha (topbar::kFocusOpacity), juce::Colours::transparentBlack, true);
        }
    }
}

bool TopBar::chooseInkMode (const juce::Image& zone, InkMode& result)
{
    auto lum = [] (float c) { return c <= 0.04045f ? c / 12.92f : std::pow ((c + 0.055f) / 1.055f, 2.4f); };
    const int h = juce::jmin (zone.getHeight(), (int) topbar::kPlateZoneHeight), w = zone.getWidth();
    if (w <= 0 || h <= 0)
        return false;
    const juce::Image::BitmapData px (zone, juce::Image::BitmapData::readOnly);
    double passLight = 0, passDark = 0, n = 0;
    for (int y = 0; y < h; ++y)
    {
        const float a = 0.10f * (1.0f - (float) y / topbar::kBarHeight);   // the shade, top to bottom
        for (int x = 0; x < w; ++x)
        {
            const auto c = px.getPixelColour (x, y);
            auto L = [&] (float shadeTo)
            {
                const float r = c.getFloatRed() * (1 - a) + shadeTo * a, gg = c.getFloatGreen() * (1 - a) + shadeTo * a, b = c.getFloatBlue() * (1 - a) + shadeTo * a;
                return 0.2126f * lum (r) + 0.7152f * lum (gg) + 0.0722f * lum (b);
            };
            passLight += (1.05f / (L (0.0f) + 0.05f)) >= topbar::kPlateMinContrastWithInk;
            passDark  += ((L (1.0f) + 0.05f) / 0.05f) >= topbar::kPlateMinContrastWithInk;
            n += 1;
        }
    }
    const bool l = passLight / n >= topbar::kPlateCoverage, d = passDark / n >= topbar::kPlateCoverage;
    if (! l && ! d)
        return false;
    result = (l && (! d || passLight >= passDark)) ? InkMode::light : InkMode::dark;
    return true;
}
} // namespace four::ui

namespace four::ui
{
namespace
{
    // fixed spacing inside items, as in reference/top_bar/index.html (not separate tokens)
    constexpr float kLabelGap = 7.0f;        // LED to "BYPASS"
    constexpr float kArrowGap = 6.0f;        // preset name to the arrow
    constexpr float kArrowAdvanceEm = 0.78f; // width of the arrow glyph box, in em of its size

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
        { "revert", "Revert preset" }, { "ab", "Compare A/B" }, { "copy", "Copy slot" },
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

    // the A/B key: two cells ("A", "B"), each padded by keyPadX, split at the 75 degree cut
    float abCellWidth (int i) const
    {
        const auto parts = juce::StringArray::fromTokens (labelFor ("ab"), "|", "");
        return 2.0f * topbar::kKeyPadX + Style::uiText (parts[i]).width();
    }

    float contentWidth() const
    {
        if (id == "preset")
            return 0.0f;
        if (id == "ab")
            return abCellWidth (0) + abCellWidth (1) - 2.0f * topbar::kKeyPadX;   // preferredWidth adds the padding back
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
        return id == "bypass" && bar.bypassed;   // the A/B key shows its active half instead (paintAB)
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
        if (bar.capturing)
            return;
        const auto inkC = bar.inkColour();
        const bool on = isOn();
        over = (over && isEnabled()) || bar.forcedHover == id;
        down = (down && isEnabled()) || bar.forcedPressed == id;
        g.addTransform (juce::AffineTransform::scale (bar.uiScale));   // below kScaleBelowWidth everything is scaled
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
        if (id == "ab")
        {
            paintAB (g, r, inkC);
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

    void paintAB (juce::Graphics& g, juce::Rectangle<float> r, juce::Colour inkC)
    {
        const auto parts = juce::StringArray::fromTokens (labelFor ("ab"), "|", "");
        const float c = topbar::kCutOffset * r.getHeight() / topbar::kControlHeight;
        const float xs = r.getX() + abCellWidth (0);              // the split: top at xs, bottom at xs + c (parallel to the cut)
        const int act = bar.activeSlot == 1 ? 1 : 0;
        juce::Path half;
        if (act == 0) { half.startNewSubPath (r.getX(), r.getY()); half.lineTo (xs, r.getY()); half.lineTo (xs + c, r.getBottom()); half.lineTo (r.getX() + c, r.getBottom()); }
        else          { half.startNewSubPath (xs, r.getY()); half.lineTo (r.getRight() - c, r.getY()); half.lineTo (r.getRight(), r.getBottom()); half.lineTo (xs + c, r.getBottom()); }
        half.closeSubPath();
        g.setColour (inkC);
        g.fillPath (half);
        g.drawLine (xs, r.getY(), xs + c, r.getBottom(), topbar::kStroke);
        const float cy = r.getCentreY();
        for (int i = 0; i < 2; ++i)
        {
            const auto t = Style::uiText (parts[i]);
            const float cellX = i == 0 ? r.getX() : xs;
            const float x = cellX + (abCellWidth (i) - t.width()) * 0.5f;
            const bool on = i == act;
            Style::drawInkPath (g, t.path (x, t.baselineFor (cy)), on ? bar.plateBase : inkC, bar.ink, ! on);
        }
    }

    void updateAccessibleTitle()
    {
        if (id == "ab")
            setTitle (bar.activeSlot == 1 ? "Compare, B active, switch to A" : "Compare, A active, switch to B");
    }

    /** The exact (fractional) item box in layout px, relative to this component's origin divided by the bar's scale:
        the component itself sits on whole pixels. */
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
    keys["ab"]->updateAccessibleTitle();
}

TopBar::~TopBar() = default;

void TopBar::setInkMode (InkMode m)                 { ink = m; repaint(); for (auto& k : keys) k.second->repaint(); }
void TopBar::setPlateBase (juce::Colour c)          { plateBase = c; repaint(); for (auto& k : keys) k.second->repaint(); }
void TopBar::setProductName (const juce::String& n) { productName = n; resized(); repaint(); }
void TopBar::setMarkImages (juce::Image w, juce::Image b) { markWhite = w; markBlack = b; resized(); repaint(); }
void TopBar::setPresetName (const juce::String& n, bool e) { presetName = n; presetEdited = e; keys["preset"]->repaint(); }
void TopBar::setActiveSlot (int s)
{
    activeSlot = s;
    keys["ab"]->updateAccessibleTitle();
    keys["ab"]->repaint();
}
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
    else if (id == "ab")
    {
        // one accepted click (or Space / Return) = one switch to the other slot; the host's callback decides
        // whether the recall succeeded and confirms the shown slot with setActiveSlot
        const int target = activeSlot == 1 ? 0 : 1;
        if (onSelectSlot) onSelectSlot (target);
        else setActiveSlot (target);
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

int TopBar::getHeightForWidth (int w) const
{
    std::vector<Item> tmp;
    float sc = 1.0f;
    const int r = layoutFor ((float) w, tmp, sc);
    return juce::roundToInt ((float) r * topbar::kRowHeight * sc);
}

juce::Rectangle<int> TopBar::getPresetWindowBounds() const { return keys.at ("preset")->getBounds(); }

float TopBar::markWidth() const
{
    const auto& img = markWhite.isValid() ? markWhite : markBlack;
    if (! img.isValid())
        return 0.0f;
    return topbar::kMarkHeight * (float) img.getWidth() / (float) img.getHeight();
}

// The wrap rule (TOP_BAR_SPEC section 3), step for step as reference/top_bar/layout.js.
int TopBar::layoutFor (float realW, std::vector<Item>& out, float& scale) const
{
    using G = juce::String;
    scale = realW < topbar::kScaleBelowWidth ? juce::jmax (0.01f, realW / topbar::kScaleBelowWidth) : 1.0f;
    const float LW = realW / scale, avail = LW - 2.0f * topbar::kPadX;
    auto margin = [] (const G& id) { return id == "name" ? std::pair<float, float> (topbar::kNameGapX, topbar::kNameGapX)
                                          : id == "mark" ? std::pair<float, float> (0.0f, topbar::kMarkGapRight) : std::pair<float, float> (0.0f, 0.0f); };
    auto height = [] (const G& id) { return id == "mark" ? topbar::kMarkHeight : id == "name" ? topbar::kFontNameSize : topbar::kControlHeight; };
    auto widthOf = [this] (const G& id, float presetW)
    {
        if (id == "preset") return presetW;
        if (id == "mark") return markWidth();
        if (id == "name") return Style::nameText (productName).width();
        return keys.at (id)->preferredWidth();
    };
    auto orderIndex = [] (const G& id) { for (int i = 0; i < topbar::kOrderCount; ++i) if (id == topbar::kOrder[i]) return i; return -1; };

    struct Unit { juce::StringArray items; G before; int group; };
    std::vector<Unit> groups;
    for (int i = 0; i < topbar::kGroupItemsCount; ++i)
    {
        if (groups.empty() || groups.back().group != topbar::kGroupOf[i])
            groups.push_back ({ {}, {}, topbar::kGroupOf[i] });
        groups.back().items.add (topbar::kGroupItems[i]);
    }
    int spacerAt = -1;
    for (size_t g = 1; g < groups.size(); ++g)
    {
        const int a = orderIndex (groups[g - 1].items[groups[g - 1].items.size() - 1]), b = orderIndex (groups[g].items[0]);
        for (int k = a + 1; k < b; ++k)
        {
            if (G (topbar::kOrder[k]) == "spacer") groups[g].before = "spacer";
            else if (G (topbar::kOrder[k]) == "separator" && groups[g].before.isEmpty()) groups[g].before = "separator";
        }
        if (groups[g].before == "spacer" && spacerAt < 0) spacerAt = (int) g;
    }
    auto groupW = [&] (const Unit& u, float presetW)
    {
        float w = 0;
        for (int i = 0; i < u.items.size(); ++i)
        {
            const auto m = margin (u.items[i]);
            w += widthOf (u.items[i], presetW) + m.first + m.second;
            if (i) w += isPairSecond (u.items[i], u.items[i - 1]) ? topbar::kPairGap : topbar::kItemGap;
        }
        return w;
    };
    auto joinW = [] (const Unit& u) { return u.before == "separator" ? 2 * topbar::kItemGap + topbar::kSeparatorBox
                                           : u.before == "spacer" ? 2 * topbar::kItemGap : topbar::kItemGap; };
    auto rowW = [&] (const std::vector<Unit>& row, float presetW)
    {
        float w = 0;
        for (size_t i = 0; i < row.size(); ++i) w += (i ? joinW (row[i]) : 0.0f) + groupW (row[i], presetW);
        return w;
    };
    const float pmin = topbar::kPresetMinWidth;

    std::vector<std::vector<Unit>> rowsOut { groups };
    if (rowW (groups, pmin) > avail + 0.01f)
    {
        std::vector<Unit> units;
        for (auto& g : groups)
        {
            const int k = g.items.indexOf ("preset");
            if (k >= 0 && groupW (g, pmin) > avail + 0.01f)   // only this group may split
            {
                juce::StringArray a, c;
                for (int i = 0; i < g.items.size(); ++i) (i < k ? a : c).add (g.items[i]);
                c.remove (0);
                if (! a.isEmpty()) units.push_back ({ a, g.before, -1 });
                units.push_back ({ juce::StringArray { "preset" }, a.isEmpty() ? g.before : G(), -1 });
                if (! c.isEmpty()) units.push_back ({ c, {}, -1 });
            }
            else
                units.push_back (g);
        }
        // the fewest rows (greedy)...
        rowsOut.clear();
        std::vector<Unit> cur;
        for (auto& u : units)
        {
            auto test = cur; test.push_back (u);
            if (! cur.empty() && rowW (test, pmin) > avail + 0.01f) { rowsOut.push_back (cur); cur.clear(); }
            cur.push_back (u);
        }
        rowsOut.push_back (cur);
        // ...then the most even split, breaks away from a separator or the spacer costing kBreakPenalty
        const int n = (int) units.size(), R = (int) rowsOut.size();
        float bestCost = 1e30f;
        std::vector<std::vector<Unit>> best;
        std::function<void (int, int, std::vector<int>)> tryBreaks = [&] (int start, int left, std::vector<int> cuts)
        {
            if (left == 1)
            {
                std::vector<int> bounds { 0 };
                bounds.insert (bounds.end(), cuts.begin(), cuts.end());
                bounds.push_back (n);
                std::vector<std::vector<Unit>> rs;
                float widest = 0;
                for (int r = 0; r < R; ++r)
                {
                    rs.emplace_back (units.begin() + bounds[(size_t) r], units.begin() + bounds[(size_t) r + 1]);
                    widest = juce::jmax (widest, rowW (rs.back(), pmin));
                }
                if (widest > avail + 0.01f) return;
                float cost = widest;
                for (int c : cuts) if (units[(size_t) c].before.isEmpty()) cost += topbar::kBreakPenalty;
                if (cost < bestCost - 0.001f) { bestCost = cost; best = rs; }
                return;
            }
            for (int c = start + 1; c <= n - left + 1; ++c) { auto next = cuts; next.push_back (c); tryBreaks (c, left - 1, next); }
        };
        tryBreaks (0, R, {});
        if (! best.empty()) rowsOut = best;
    }

    out.clear();
    for (size_t r = 0; r < rowsOut.size(); ++r)
    {
        const auto& row = rowsOut[r];
        bool hasPreset = false;
        for (auto& u : row) hasPreset = hasPreset || u.items.contains ("preset");
        float presetW = pmin, free = avail - rowW (row, pmin), spacerW = 0, lead = 0;
        int firstPost = -1;
        for (size_t i = 0; i < row.size() && firstPost < 0; ++i)
            if (row[i].before == "spacer" || (spacerAt >= 0 && row[i].group > groups[(size_t) spacerAt].group))
                firstPost = (int) i;
        if (rowsOut.size() == 1)
        {
            const float pref = juce::jmin (topbar::kPresetMaxWidth, LW * topbar::kPresetWidthFraction);
            presetW = juce::jmin (pref, pmin + free);
            spacerW = juce::jmax (0.0f, free - (presetW - pmin));
        }
        else if (hasPreset) presetW += free;
        else if (firstPost == 0) lead = free;
        else if (firstPost > 0) spacerW = free;
        float x = topbar::kPadX + lead;
        const float cy = (float) r * topbar::kRowHeight + topbar::kBarHeight * 0.5f;
        for (size_t gi = 0; gi < row.size(); ++gi)
        {
            const auto& u = row[gi];
            if (gi)
            {
                if (u.before == "separator") { x += topbar::kItemGap; out.push_back ({ "separator", { x, cy - topbar::kControlHeight * 0.5f, topbar::kSeparatorBox, topbar::kControlHeight } }); x += topbar::kSeparatorBox; }
                if (u.before == "spacer" || ((int) gi == firstPost && spacerW > 0)) { x += topbar::kItemGap; out.push_back ({ "spacer", { x, cy, spacerW, 0.0f } }); x += spacerW; }
                x += topbar::kItemGap;
            }
            for (int i = 0; i < u.items.size(); ++i)
            {
                const auto& id = u.items[i];
                if (i) x += isPairSecond (id, u.items[i - 1]) ? topbar::kPairGap : topbar::kItemGap;
                const auto m = margin (id);
                const float w = widthOf (id, presetW), h = height (id);
                x += m.first;
                out.push_back ({ id, { x, cy - h * 0.5f, w, h } });
                x += w + m.second;
            }
        }
    }
    return (int) rowsOut.size();
}

void TopBar::layoutItems()
{
    rows = layoutFor ((float) getWidth(), items, uiScale);
}

bool TopBar::fits() const
{
    const float W = (float) getWidth() / uiScale;
    bool ok = true;
    const Item* prev = nullptr;
    for (auto& it : items)
    {
        if (it.id == "spacer") continue;
        ok = ok && it.bounds.getX() >= topbar::kPadX - 0.5f && it.bounds.getRight() <= W - topbar::kPadX + 0.5f;
        if (prev != nullptr && std::abs (prev->bounds.getCentreY() - it.bounds.getCentreY()) < 1.0f)
            ok = ok && it.bounds.getX() >= prev->bounds.getRight() - 0.01f;
        prev = &it;
    }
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
            const auto ib = (it.bounds * uiScale).getSmallestIntegerContainer();
            f->second->setBounds (ib);
            f->second->frame = it.bounds - ib.getPosition().toFloat() / uiScale;
            f->second->setVisible (true);
        }
}

void TopBar::paint (juce::Graphics& g)
{
    g.addTransform (juce::AffineTransform::scale (uiScale));
    const float W = (float) getWidth() / uiScale, H = (float) rows * topbar::kRowHeight;
    const bool light = ink == InkMode::light;
    if (capturing)
        return;
    // smoked glass: the face behind, blurred, then the tint and the sheen
    if (backdrop.isValid() && backdrop.getWidth() == getWidth() && backdrop.getHeight() == getHeight())
    {
        juce::Graphics::ScopedSaveState s (g);
        g.addTransform (juce::AffineTransform::scale (1.0f / uiScale));
        g.setOpacity (1.0f);
        g.drawImageAt (backdrop, 0, 0);
    }
    else if (! backdropPending && getParentComponent() != nullptr)
    {
        backdropPending = true;   // not yet taken (or the size changed): take it after this paint
        juce::MessageManager::callAsync ([sp = juce::Component::SafePointer<TopBar> (this)] { if (sp != nullptr) sp->refreshBackdrop(); });
    }
    g.setColour (Style::argb (light ? topbar::lightInk::kGlassFillArgb : topbar::darkInk::kGlassFillArgb));
    g.fillRect (0.0f, 0.0f, W, H);
    {
        // the sheen: a CSS linear-gradient(<angle>deg, sheen, transparent <stop>) across the bar
        const float a = juce::degreesToRadians (topbar::kGlassSheenAngleDeg);
        const juce::Point<float> dir (std::sin (a), -std::cos (a));
        const float len = std::abs (W * dir.x) + std::abs (H * dir.y);
        const auto p0 = juce::Point<float> (W * 0.5f, H * 0.5f) - dir * (len * 0.5f);
        const auto sheen = Style::argb (light ? topbar::lightInk::kGlassSheenArgb : topbar::darkInk::kGlassSheenArgb);
        g.setGradientFill (juce::ColourGradient (sheen, p0, sheen.withAlpha (0.0f), p0 + dir * (len * topbar::kGlassSheenStop), false));
        g.fillRect (0.0f, 0.0f, W, H);
    }
    // the legibility shade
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

void TopBar::refreshBackdrop()
{
    backdropPending = false;
    auto* parent = getParentComponent();
    if (parent == nullptr || getWidth() <= 0 || getHeight() <= 0)
    {
        backdrop = {};
        return;
    }
    // the face behind the bar, without the bar: the bar and its keys draw nothing while it is captured
    const juce::ScopedValueSetter<bool> svs (capturing, true);
    const auto face = parent->createComponentSnapshot (getBounds(), true, 1.0f);
    backdrop = Style::blurred (face, topbar::kGlassBlur * uiScale);
    repaint();
}

void TopBar::parentHierarchyChanged()
{
    backdrop = {};
    repaint();
}

void TopBar::paintOverChildren (juce::Graphics& g)
{
    if (capturing)
        return;
    g.addTransform (juce::AffineTransform::scale (uiScale));
    for (auto& k : keys)
    {
        if (! k.second->isVisible())
            continue;
        if (k.second->hasKeyboardFocus (false) || forcedFocus == k.first)
        {
            const auto r = (k.second->frame + k.second->getPosition().toFloat() / uiScale).expanded (topbar::kFocusOffset);
            Style::drawCutFrame (g, r, inkColour().withAlpha (topbar::kFocusOpacity), juce::Colours::transparentBlack, true);
        }
    }
}

bool TopBar::chooseInkMode (const juce::Image& zoneIn, InkMode& result)
{
    auto lum = [] (float c) { return c <= 0.04045f ? c / 12.92f : std::pow ((c + 0.055f) / 1.055f, 2.4f); };
    const int h = juce::jmin (zoneIn.getHeight(), (int) topbar::kPlateZoneHeight), w = zoneIn.getWidth();
    if (w <= 0 || h <= 0)
        return false;
    // the whole glass, as the bar draws it: blur, tint, sheen, shade (composited like the browser, in sRGB values)
    const auto zone = Style::blurred (zoneIn, topbar::kGlassBlur);
    const juce::Image::BitmapData px (zone, juce::Image::BitmapData::readOnly);
    const float a = juce::degreesToRadians (topbar::kGlassSheenAngleDeg);
    const juce::Point<float> dir (std::sin (a), -std::cos (a));
    const float W = (float) w, H = topbar::kBarHeight, len = std::abs (W * dir.x) + std::abs (H * dir.y);
    const auto p0 = juce::Point<float> (W * 0.5f, H * 0.5f) - dir * (len * 0.5f);
    auto glassL = [&] (juce::Colour c, bool light, float x, float y)
    {
        float r = c.getFloatRed(), gg = c.getFloatGreen(), b = c.getFloatBlue();
        auto over = [&] (juce::Colour l, float al) { r += (l.getFloatRed() - r) * al; gg += (l.getFloatGreen() - gg) * al; b += (l.getFloatBlue() - b) * al; };
        const auto fill  = Style::argb (light ? topbar::lightInk::kGlassFillArgb : topbar::darkInk::kGlassFillArgb);
        const auto sheen = Style::argb (light ? topbar::lightInk::kGlassSheenArgb : topbar::darkInk::kGlassSheenArgb);
        const auto shade = Style::argb (light ? topbar::lightInk::kShadeTopArgb : topbar::darkInk::kShadeTopArgb);
        over (fill, fill.getFloatAlpha());
        const float t = juce::jlimit (0.0f, 1.0f, ((juce::Point<float> (x + 0.5f, y + 0.5f) - p0).getDotProduct (dir)) / (len * topbar::kGlassSheenStop));
        over (sheen, sheen.getFloatAlpha() * (1.0f - t));
        over (shade, shade.getFloatAlpha() * (1.0f - (y + 0.5f) / H));
        return 0.2126f * lum (r) + 0.7152f * lum (gg) + 0.0722f * lum (b);
    };
    double passLight = 0, passDark = 0, n = 0;
    for (int y = 0; y < h; ++y)
        for (int x = 0; x < w; ++x)
        {
            const auto c = px.getPixelColour (x, y);
            passLight += (1.05f / (glassL (c, true, (float) x, (float) y) + 0.05f)) >= topbar::kPlateMinContrastWithInk;
            passDark  += ((glassL (c, false, (float) x, (float) y) + 0.05f) / 0.05f) >= topbar::kPlateMinContrastWithInk;
            n += 1;
        }
    const bool l = passLight / n >= topbar::kPlateCoverage, d = passDark / n >= topbar::kPlateCoverage;
    if (! l && ! d)
        return false;
    result = (l && (! d || passLight >= passDark)) ? InkMode::light : InkMode::dark;
    return true;
}
} // namespace four::ui

namespace four::ui
{
namespace pm = presetmenu;
namespace
{
    // fixed spacing inside the sheet, as in reference/preset_menu/menu.js (not separate tokens)
    constexpr float kRowPadX = 14.0f, kRowGap = 8.0f, kStarBox = 9.0f, kKeyPadX = 12.0f;
    constexpr float kHeaderGap = 6.0f, kFooterGap = 4.0f, kSearchPadX = 14.0f, kHeadPadBottom = 3.0f;
    constexpr float kNoteSize = 10.0f, kNoteOpacity = 0.55f, kShadowMargin = 16.0f, kHeadGap = 4.0f;

    // The fonts lack the star and the close cross; JUCE draws shapes in a glyph box as wide as the browser
    // reference's fallback glyph (Chromium on Linux), so the layout matches. Plus the 0.1 em tracking.
    float symbolWidth (juce::juce_wchar ch)
    {
        const float em = ch == 0x2605 ? 1.045f : 0.839f;
        return (em + topbar::kFontUiTrackingEm) * topbar::kFontUiSize;
    }

    juce::Image blurred (const juce::Image& src, float sigma)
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
}

PresetMenu::PresetMenu()
{
    setWantsKeyboardFocus (true);
    setOpaque (false);
}

PresetMenu::~PresetMenu()
{
    if (outsideListener != nullptr)
        if (auto* p = getParentComponent())
            p->removeMouseListener (outsideListener.get());
}

void PresetMenu::setInkMode (InkMode m) { ink = m; repaint(); }

void PresetMenu::setPresets (std::vector<PresetInfo> p, juce::StringArray order)
{
    presets = std::move (p);
    categories = order;
    layout(); repaint();
}

void PresetMenu::setCurrent (const juce::String& n, bool e) { current = n; edited = e; repaint(); }

void PresetMenu::setView (const juce::String& s, const juce::String& c, const juce::String& src, const juce::String& sel, const juce::String& lv)
{
    search = s; category = c.isEmpty() ? "All" : c; source = src.isEmpty() ? "All" : src; selection = sel;
    level = lv.isEmpty() ? juce::String ("presets") : lv;
    listScroll = 0; layout(); repaint();
}

// -- geometry ----------------------------------------------------------------------------------------------------
juce::Rectangle<float> PresetMenu::sheetBoundsFor (float W, float H, float barHeight)
{
    const float s = scaleFor (W), VW = W / s, VH = H / s, vb = barHeight / s;
    const float sw = juce::jmin (VW - 2.0f * pm::kSheetInsetX, pm::kSheetMaxWidth);
    const float sh = juce::jmin (VH - vb - pm::kSheetGapBelowBar - pm::kSheetInsetBottom, pm::kSheetMaxHeight);
    return { pm::kSheetInsetX * s, (vb + pm::kSheetGapBelowBar) * s, sw * s, sh * s };
}

float PresetMenu::barHeightIn (juce::Component& editor)
{
    for (auto* c : editor.getChildren())
        if (auto* bar = dynamic_cast<TopBar*> (c))
            return (float) bar->getRows() * topbar::kRowHeight * bar->getScale();   // exact: the bar may have wrapped and be scaled
    return topbar::kBarHeight * scaleFor ((float) editor.getWidth());
}

juce::Rectangle<float> PresetMenu::sheetInParent() const
{
    auto* p = getParentComponent();
    if (p == nullptr)
        return sheetBoundsFor ((float) getWidth(), (float) getHeight(), topbar::kBarHeight);
    return sheetBoundsFor ((float) p->getWidth(), (float) p->getHeight(), barHeightIn (*p));
}

juce::Point<float> PresetMenu::toSheet (juce::Point<float> local) const
{
    const auto sh = sheetInParent();
    return (local + getPosition().toFloat() - sh.getPosition()) / uiScale;
}

class OutsideClick : public juce::MouseListener
{
public:
    explicit OutsideClick (PresetMenu& m) : menu (m) {}
    void mouseDown (const juce::MouseEvent& e) override
    {
        if (e.eventComponent != &menu && ! menu.isParentOf (e.eventComponent))
            juce::MessageManager::callAsync ([sp = juce::Component::SafePointer<PresetMenu> (&menu)] { if (sp) sp->close(); });
    }
    PresetMenu& menu;
};

void PresetMenu::showIn (juce::Component& editor)
{
    for (auto& p : presets)
        if (p.name == current)
            category = p.factory ? p.category : juce::String ("User");
    search.clear(); source = "All"; selection.clear(); level = "presets"; listScroll = catScroll = 0;
    const auto s = sheetBoundsFor ((float) editor.getWidth(), (float) editor.getHeight(), barHeightIn (editor));
    setBounds (s.expanded (kShadowMargin).getIntersection (editor.getLocalBounds().toFloat()).getSmallestIntegerContainer());
    captureBackdrop (editor);
    editor.addAndMakeVisible (this);
    layout();
    toFront (true);
    grabKeyboardFocus();
    if (proposedClosing)
    {
        outsideListener = std::make_unique<OutsideClick> (*this);
        editor.addMouseListener (outsideListener.get(), true);
    }
}

void PresetMenu::parentSizeChanged()
{
    if (auto* p = getParentComponent())
    {
        const auto s = sheetBoundsFor ((float) p->getWidth(), (float) p->getHeight(), barHeightIn (*p));
        setBounds (s.expanded (kShadowMargin).getIntersection (p->getLocalBounds().toFloat()).getSmallestIntegerContainer());
    }
}

void PresetMenu::close()
{
    if (auto* p = getParentComponent())
    {
        if (outsideListener != nullptr)
            p->removeMouseListener (outsideListener.get());
        p->removeChildComponent (this);
    }
    outsideListener.reset();
    if (onClosed) onClosed();
}

void PresetMenu::captureBackdrop (juce::Component& editor)
{
    const auto s = sheetBoundsFor ((float) editor.getWidth(), (float) editor.getHeight(), barHeightIn (editor)).getSmallestIntegerContainer();
    const bool wasVisible = isVisible();
    setVisible (false);
    backdrop = blurred (editor.createComponentSnapshot (s, true, 1.0f), pm::kSurfacesBackdropBlur * scaleFor ((float) editor.getWidth()));
    setVisible (wasVisible);
}

bool PresetMenu::currentIsFactory() const
{
    for (auto& p : presets)
        if (p.name == current)
            return p.factory;
    return false;
}

juce::StringArray PresetMenu::categoryRows() const
{
    juce::StringArray c { "All" };
    c.addArray (categories);
    c.add ("User");
    return c;
}

std::vector<std::pair<juce::String, juce::String>> PresetMenu::listedItems() const
{
    std::vector<std::pair<juce::String, juce::String>> out;
    auto sourceOk = [this] (const PresetInfo& p)
    {
        if (source == "Factory") return p.factory;
        if (source == "User") return ! p.factory;
        if (source == juce::String::fromUTF8 ("\xe2\x98\x85")) return p.favourite;
        return true;
    };
    if (search.isNotEmpty())
    {
        // across all categories and sources, factory banks first in bank order, then user presets
        for (auto& c : categories)
            for (auto& p : presets)
                if (p.factory && p.category == c && sourceOk (p) && p.name.containsIgnoreCase (search)) out.push_back ({ p.name, c });
        for (auto& p : presets)
            if (! p.factory && sourceOk (p) && p.name.containsIgnoreCase (search)) out.push_back ({ p.name, "User" });
        return out;
    }
    for (auto& c : categories)
        for (auto& p : presets)
            if (sourceOk (p) && p.factory && p.category == c && (category == "All" || category == c)) out.push_back ({ p.name, {} });
    for (auto& p : presets)
        if (sourceOk (p) && ! p.factory && (category == "All" || category == "User")) out.push_back ({ p.name, {} });
    return out;
}

void PresetMenu::resized() { layout(); }

// -- layout (as reference/preset_menu/menu.js) ----------------------------------------------------------------------
void PresetMenu::layout()
{
    boxes.clear();
    auto* parent = getParentComponent();
    const float W = parent ? (float) parent->getWidth() : (float) getWidth();
    uiScale = scaleFor (W);
    narrow = W / uiScale < pm::kSheetNarrowBelowWindowWidth;
    const auto win = sheetInParent();
    const float sw = win.getWidth() / uiScale, sh = win.getHeight() / uiScale;
    boxes.push_back ({ "sheet", {}, {}, { 0, 0, sw, sh } });

    // header: search, source tabs, close. Narrow: search + close, the tabs wrap onto rows below
    const float cyH = pm::kLayoutHeaderHeight * 0.5f, closeW = symbolWidth (0x2715) + 2 * kKeyPadX;
    const float searchW = narrow ? juce::jmax (pm::kNarrowSearchMinWidth, sw - 2 * pm::kLayoutPadX - kHeaderGap - closeW)
                                 : juce::jlimit (pm::kLayoutSearchMinWidth, pm::kLayoutSearchMaxWidth, sw * pm::kLayoutSearchWidthFraction);
    boxes.push_back ({ "search", search, {}, { pm::kLayoutPadX, cyH - topbar::kControlHeight * 0.5f, searchW, topbar::kControlHeight } });
    float headerH = pm::kLayoutHeaderHeight;
    {
        float x = narrow ? pm::kLayoutPadX : pm::kLayoutPadX + searchW + kHeaderGap;
        int row = 0;
        for (int i = 0; i < pm::kLayoutTabsCount; ++i)
        {
            const auto t = juce::String::fromUTF8 (pm::kLayoutTabs[i]);
            const float w = (t.length() == 1 && t[0] > 127 ? symbolWidth (t[0]) : Style::uiText (t).width()) + 2 * kKeyPadX;
            if (narrow && x > pm::kLayoutPadX + 0.01f && x + w > sw - pm::kLayoutPadX + 0.01f) { ++row; x = pm::kLayoutPadX; }
            const float y = narrow ? pm::kLayoutHeaderHeight + (float) row * pm::kNarrowExtraRowHeight + (pm::kNarrowExtraRowHeight - pm::kLayoutActionHeight) * 0.5f
                                   : cyH - pm::kLayoutActionHeight * 0.5f;
            boxes.push_back ({ "tab", t, {}, { x, y, w, pm::kLayoutActionHeight } });
            x += w + kHeaderGap;
        }
        if (narrow) headerH += (float) (row + 1) * pm::kNarrowExtraRowHeight;
    }
    boxes.push_back ({ "close", juce::String::fromUTF8 ("\xe2\x9c\x95"), {}, { sw - pm::kLayoutPadX - closeW, cyH - pm::kLayoutTabHeight * 0.5f, closeW, pm::kLayoutTabHeight } });
    lay.header = { 0, 0, sw, headerH };

    // footer: actions right-aligned, wrapping onto more lines when they don't fit (nothing hidden)
    {
        std::vector<float> ws;
        for (int i = 0; i < pm::kLayoutFooterActionsCount; ++i)
            ws.push_back (Style::uiText (juce::String::fromUTF8 (pm::kLayoutFooterActions[i])).width() + 2 * kKeyPadX);
        std::vector<std::vector<int>> lines { {} };
        float lineW = 0;
        for (int i = 0; i < (int) ws.size(); ++i)
        {
            const float add = (lines.back().empty() ? 0.0f : kFooterGap) + ws[(size_t) i];
            if (! lines.back().empty() && lineW + add > sw - 2 * pm::kLayoutPadX + 0.01f) { lines.push_back ({}); lineW = 0; }
            lineW += (lines.back().empty() ? 0.0f : kFooterGap) + ws[(size_t) i];
            lines.back().push_back (i);
        }
        const float n = (float) lines.size(), footerH = pm::kLayoutFooterHeight + (n - 1) * pm::kNarrowExtraRowHeight;
        lay.footer = { 0, sh - footerH, sw, footerH };
        const float top = lay.footer.getY() + 1.0f + (footerH - 1.0f - n * pm::kNarrowExtraRowHeight) * 0.5f;
        for (size_t k = 0; k < lines.size(); ++k)
        {
            float total = 0;
            for (size_t j = 0; j < lines[k].size(); ++j) total += ws[(size_t) lines[k][j]] + (j ? kFooterGap : 0.0f);
            float fx = pm::kLayoutFooterAlignRight ? sw - pm::kLayoutPadX - total : pm::kLayoutPadX;
            const float y = top + (float) k * pm::kNarrowExtraRowHeight + (pm::kNarrowExtraRowHeight - pm::kLayoutActionHeight) * 0.5f;
            for (int i : lines[k])
            {
                boxes.push_back ({ "action", juce::String::fromUTF8 (pm::kLayoutFooterActions[i]), {}, { fx, y, ws[(size_t) i], pm::kLayoutActionHeight } });
                fx += ws[(size_t) i] + kFooterGap;
            }
        }
    }

    // body: category column (wide) + list
    lay.body = { 0, headerH, sw, lay.footer.getY() - headerH };
    const float cw = narrow ? 0.0f : juce::jlimit (pm::kLayoutCategoryMinWidth, pm::kLayoutCategoryMaxWidth, sw * pm::kLayoutCategoryWidthFraction);
    lay.cats = lay.body.withWidth (cw);
    lay.list = lay.body.withTrimmedLeft (cw);
    if (! narrow)
    {
        float y = lay.cats.getY() - catScroll;
        boxes.push_back ({ "head", "Category", {}, { 0, y, cw - 1, pm::kLayoutSectionHeadHeight } });
        y += pm::kLayoutSectionHeadHeight;
        for (auto& c : categoryRows())
        {
            boxes.push_back ({ "category", c, {}, { 0, y, cw - 1, pm::kLayoutRowHeight } });
            y += pm::kLayoutRowHeight;
        }
        lay.catsContent = pm::kLayoutSectionHeadHeight + (float) categoryRows().size() * pm::kLayoutRowHeight;
    }
    const float lx = lay.list.getX(), lw = lay.list.getWidth();
    float y = lay.list.getY() - listScroll;
    if (narrow && level == "categories" && search.isEmpty())
    {
        // the categories as rows; one opens in place
        boxes.push_back ({ "head", "Category", {}, { lx, y, lw, pm::kLayoutSectionHeadHeight } });
        y += pm::kLayoutSectionHeadHeight;
        const auto rows = categoryRows();
        for (auto& c : rows)
        {
            Box b { "category", c, {}, { lx, y, lw, pm::kLayoutRowHeight } };
            b.chevron = true;
            boxes.push_back (b);
            y += pm::kLayoutRowHeight;
        }
        lay.twoColumns = false;
        lay.perColumn = rows.size();
    }
    else
    {
        const auto items = listedItems();
        lay.twoColumns = ! narrow && sw >= pm::kLayoutTwoColumnListFromWidth;
        lay.perColumn = lay.twoColumns ? (int) std::ceil ((double) items.size() / 2.0) : (int) items.size();
        Box h { "head", search.isNotEmpty() ? juce::String ((int) items.size()) + " matches" : category, {}, { lx, y, lw, pm::kLayoutSectionHeadHeight } };
        h.back = narrow && search.isEmpty();   // "< VOCALS" goes back to the categories
        boxes.push_back (h);
        y += pm::kLayoutSectionHeadHeight;
        const float colW = lay.twoColumns ? lw * 0.5f : lw;
        for (size_t i = 0; i < items.size(); ++i)
        {
            const int col = lay.perColumn > 0 ? (int) i / lay.perColumn : 0, row = lay.perColumn > 0 ? (int) i % lay.perColumn : 0;
            boxes.push_back ({ "preset", items[i].first, items[i].second, { lx + (float) col * colW, y + (float) row * pm::kLayoutRowHeight, colW, pm::kLayoutRowHeight } });
        }
    }
    lay.listContent = pm::kLayoutSectionHeadHeight + (float) lay.perColumn * pm::kLayoutRowHeight;
}

PresetMenu::Fit PresetMenu::fitFor (float W, float H) const
{
    Fit f;
    auto* p = getParentComponent();
    const auto s = sheetBoundsFor (W, H, p ? barHeightIn (*p) : topbar::kBarHeight * scaleFor (W));
    f.inside = s.getX() >= -0.5f && s.getRight() <= W + 0.5f && s.getBottom() <= H + 0.5f && s.getHeight() > 0;
    const float sw = s.getWidth() / uiScale;
    float beforeClose = 0, closeL = 0, closeR = 0, firstAct = 1e9f, tabsRight = 0, searchW = 0;
    for (auto& b : boxes)
    {
        if (b.kind == "tab") tabsRight = juce::jmax (tabsRight, b.bounds.getRight());
        if (b.kind == "search") { searchW = b.bounds.getWidth(); beforeClose = b.bounds.getRight(); }
        if (b.kind == "tab" && ! narrow) beforeClose = juce::jmax (beforeClose, b.bounds.getRight());
        if (b.kind == "close") { closeL = b.bounds.getX(); closeR = b.bounds.getRight(); }
        if (b.kind == "action") firstAct = juce::jmin (firstAct, b.bounds.getX());
    }
    f.header = beforeClose <= closeL - 4.0f && closeR <= sw - pm::kLayoutPadX + 0.5f && tabsRight <= sw - pm::kLayoutPadX + 0.5f
               && (! narrow || searchW >= pm::kNarrowSearchMinWidth - 0.5f);
    f.footer = firstAct >= pm::kLayoutPadX - 0.5f;
    f.visibleRows = (int) std::floor ((lay.list.getHeight() - pm::kLayoutSectionHeadHeight) / pm::kLayoutRowHeight + 1e-6f) * (lay.twoColumns ? 2 : 1);
    f.rows = (float) f.visibleRows >= pm::kSheetMinVisibleRows;
    return f;
}

//==============================================================================================================
void PresetMenu::paint (juce::Graphics& g)
{
    const auto win = sheetInParent();
    g.addTransform (juce::AffineTransform::translation (getParentComponent() ? win.getPosition() - getPosition().toFloat() : juce::Point<float>()));
    g.addTransform (juce::AffineTransform::scale (uiScale));   // below kScaleBelowWidth everything is scaled with the bar
    const float sw = win.getWidth() / uiScale, sh = win.getHeight() / uiScale;
    const bool light = ink == InkMode::light;
    const auto inkC = inkColour();
    const auto stampText = Style::argb (light ? pm::lightInk::kStampText : pm::darkInk::kStampText);
    const juce::Rectangle<float> sheet (0, 0, sw, sh);

    // shadow to the lower right, blurred face behind, glass, sheen, edge
    {
        juce::Path p; p.addRectangle (sheet);
        juce::DropShadow (Style::argb (light ? pm::lightInk::kShadowArgb : pm::darkInk::kShadowArgb), (int) pm::lightInk::kShadowBlur,
                          { (int) pm::lightInk::kShadowX, (int) pm::lightInk::kShadowY }).drawForPath (g, p);
    }
    if (backdrop.isValid())
        g.drawImage (backdrop, sheet);
    g.setColour (Style::argb (light ? pm::lightInk::kFillArgb : pm::darkInk::kFillArgb));
    g.fillRect (sheet);
    {
        const float a = juce::degreesToRadians (160.0f);
        const juce::Point<float> dir (std::sin (a), -std::cos (a));
        const float len = std::abs (sw * dir.x) + std::abs (sh * dir.y);
        const auto p0 = sheet.getCentre() - dir * (len * 0.5f);
        const auto sheen = Style::argb (light ? pm::lightInk::kSheenArgb : pm::darkInk::kSheenArgb);
        g.setGradientFill (juce::ColourGradient (sheen, p0, sheen.withAlpha (0.0f), p0 + dir * (len * 0.4f), false));
        g.fillRect (sheet);
    }
    g.setColour (inkC.withAlpha (light ? pm::lightInk::kEdgeOpacity : pm::darkInk::kEdgeOpacity));
    g.drawRect (sheet, 1.0f);

    const auto divider = (light ? juce::Colours::black : juce::Colours::white).withAlpha (pm::kLayoutDividerOpacity);
    g.setColour (divider);
    if (! narrow)
        g.fillRect (lay.cats.getRight() - 1.0f, lay.body.getY(), 1.0f, lay.body.getHeight());
    g.fillRect (0.0f, lay.footer.getY(), sw, 1.0f);

    const bool factoryCurrent = currentIsFactory();
    auto key = [&] (const Box& b, bool on, bool dim)
    {
        const float alpha = dim ? topbar::kDisabledOpacity : 1.0f;
        juce::Colour fill = on ? inkC : (hover == b.kind + b.label && ! dim ? inkC.withAlpha (topbar::kHoverFillOpacity) : juce::Colours::transparentBlack);
        Style::drawCutFrame (g, b.bounds, inkC.withMultipliedAlpha (alpha), fill.withMultipliedAlpha (alpha), true);
        const auto c = (on ? stampText : inkC).withMultipliedAlpha (alpha);
        const auto lab = b.label;
        if (lab.length() == 1 && lab[0] > 127)
        {
            const float s = topbar::kFontUiSize * 0.9f;
            Style::drawGlyph (g, lab[0], juce::Rectangle<float> (s, s).withCentre (b.bounds.getCentre()).reduced (lab[0] == 0x2715 ? 1.5f : 0.0f), c, 1.3f);
            return;
        }
        const auto t = Style::uiText (lab);
        Style::drawInkPath (g, t.path (b.bounds.getCentreX() - t.width() * 0.5f, t.baselineFor (b.bounds.getCentreY())), c, ink, ! on);
    };

    for (auto& b : boxes)
    {
        if (b.kind == "search")
        {
            Style::drawCutFrame (g, b.bounds, inkC, Style::argb (light ? pm::lightInk::kSearchFillArgb : pm::darkInk::kSearchFillArgb), true);
            auto t = Style::monoText (search.isEmpty() ? juce::String ("Type to search") : search);
            t = Style::ellipsised (t, b.bounds.getWidth() - 2 * kSearchPadX);
            Style::drawInkPath (g, t.path (b.bounds.getX() + kSearchPadX, t.baselineFor (b.bounds.getCentreY())),
                                inkC.withMultipliedAlpha (search.isEmpty() ? 0.5f : 1.0f), ink, true);
        }
        else if (b.kind == "tab")    key (b, b.label == source, false);
        else if (b.kind == "close")  key (b, false, false);
        else if (b.kind == "action") key (b, false, factoryCurrent && (b.label == "Rename" || b.label == "Delete"));
    }

    // body: clipped columns
    auto drawRows = [&] (juce::Rectangle<float> clip, bool isList)
    {
        juce::Graphics::ScopedSaveState ss (g);
        g.reduceClipRegion (clip.getSmallestIntegerContainer());
        for (auto& b : boxes)
        {
            const bool inList = b.bounds.getX() >= lay.list.getX() - 0.5f;
            if (inList != isList || ! b.bounds.intersects (clip))
                continue;
            if (b.kind == "head")
            {
                const auto t = Style::uiText (b.label, pm::kLayoutSectionHeadSize);
                const float cy = b.bounds.getBottom() - kHeadPadBottom - pm::kLayoutSectionHeadSize * 0.5f;
                const auto c = inkC.withMultipliedAlpha (pm::kLayoutSectionHeadOpacity);
                float x = b.bounds.getX() + kRowPadX;
                if (b.back)
                {
                    const float cs = pm::kNarrowChevronSize;
                    Style::drawIcon (g, "chevron-left", { x, cy - cs * 0.5f, cs, cs }, c);
                    x += cs + kHeadGap;
                }
                Style::drawInkPath (g, t.path (x, t.baselineFor (cy)), c, ink, true);
                continue;
            }
            const bool isCat = b.kind == "category", isPreset = b.kind == "preset";
            if (! isCat && ! isPreset)
                continue;
            const bool on = isCat ? (! narrow && search.isEmpty() && b.label == category) : b.label == current;
            const bool sel = ! on && (isPreset ? (b.label == selection || hover == b.kind + b.label)
                                               : (hover == b.kind + b.label || (narrow && b.label == (selection.isNotEmpty() ? selection : category))));
            if (on || sel)
            {
                g.setColour (on ? inkC : inkC.withAlpha (topbar::kHoverFillOpacity));
                g.fillPath (Style::cutBox (b.bounds, 0.5f));
            }
            const auto c = on ? stampText : inkC;
            float x = b.bounds.getX() + kRowPadX;
            const float cy = b.bounds.getCentreY();
            bool fav = false;
            for (auto& p : presets) if (isPreset && p.name == b.label) fav = p.favourite;
            if (fav)
            {
                juce::Path star;   // a 9 x 9 parallelogram in LED amber
                const float y0 = cy - kStarBox * 0.5f;
                star.startNewSubPath (x + 2.4f, y0); star.lineTo (x + 9.0f, y0); star.lineTo (x + 6.6f, y0 + 9.0f); star.lineTo (x, y0 + 9.0f); star.closeSubPath();
                g.setColour (Style::argb (topbar::kLed));
                g.fillPath (star);
            }
            x += kStarBox + kRowGap;
            float right = b.bounds.getRight() - kRowPadX;
            if (b.chevron)
            {
                const float cs = pm::kNarrowChevronSize;
                Style::drawIcon (g, "chevron-right", { right - cs, cy - cs * 0.5f, cs, cs }, c.withMultipliedAlpha (kNoteOpacity));
                right -= cs + kRowGap;
            }
            if (b.note.isNotEmpty())
            {
                const auto n = Style::uiText (b.note, kNoteSize);
                right -= n.width();
                Style::drawInkPath (g, n.path (right, n.baselineFor (cy)), c.withMultipliedAlpha (kNoteOpacity), ink, ! on);
                right -= kRowGap;
            }
            auto label = isCat ? Style::uiText (b.label) : Style::monoText (b.label + (b.label == current && edited ? juce::String (" *") : juce::String()));
            label = Style::ellipsised (label, right - x);
            Style::drawInkPath (g, label.path (x, label.baselineFor (cy)), c, ink, ! on);
        }
    };
    if (! narrow)
        drawRows (lay.cats.withTrimmedRight (1.0f), false);
    drawRows (lay.list, true);

    // scroll marks where a column overflows
    auto mark = [&] (juce::Rectangle<float> box, float contentH, float scroll)
    {
        if (contentH <= box.getHeight() + 1.0f)
            return;
        const float hb = box.getHeight(), h = juce::jmax (16.0f, (hb - 4.0f) * hb / contentH);
        const float y = box.getY() + 2.0f + (hb - 4.0f - h) * juce::jlimit (0.0f, 1.0f, scroll / (contentH - hb));
        g.setColour (inkC.withAlpha (pm::kLayoutScrollBarOpacity));
        g.fillRect (box.getRight() - 2.0f - pm::kLayoutScrollBarWidth, y, pm::kLayoutScrollBarWidth, h);
    };
    if (! narrow)
        mark (lay.cats.withTrimmedRight (1.0f), lay.catsContent, catScroll);
    mark (lay.list, lay.listContent, listScroll);
}

//==============================================================================================================
const PresetMenu::Box* PresetMenu::hit (juce::Point<float> local) const
{
    if (getParentComponent() == nullptr)
        return nullptr;
    const auto p = toSheet (local);
    for (auto& b : boxes)
    {
        if (b.kind == "sheet" || (b.kind == "head" && ! b.back) || ! b.bounds.contains (p))
            continue;
        const bool inCats = ! narrow && b.kind == "category";
        if ((inCats && ! lay.cats.contains (p)) || ((b.kind == "preset" || b.kind == "head" || (narrow && b.kind == "category")) && ! lay.list.contains (p)))
            continue;
        return &b;
    }
    return nullptr;
}

void PresetMenu::mouseMove (const juce::MouseEvent& e)
{
    const auto* b = hit (e.position);
    const juce::String h = b ? b->kind + b->label : juce::String();
    if (h != hover) { hover = h; repaint(); }
}

void PresetMenu::mouseExit (const juce::MouseEvent&) { hover.clear(); repaint(); }

void PresetMenu::runAction (const juce::String& label)
{
    const bool dim = currentIsFactory() && (label == "Rename" || label == "Delete");
    auto call = [] (auto& fn) { if (fn) fn(); };
    if (dim) return;
    if (label == "Rename") call (onRename);
    else if (label == "Delete") call (onDelete);
    else if (label == "Show folder") call (onShowFolder);
    else call (onSaveAs);
}

void PresetMenu::mouseUp (const juce::MouseEvent& e)
{
    const auto* b = hit (e.position);
    if (b == nullptr || e.mouseWasDraggedSinceMouseDown())
        return;
    const auto kind = b->kind, label = b->label;
    const bool back = b->back;
    if (kind == "preset") { load (label, true); return; }        // single click: load and close (owner)
    if (kind == "head" && back) { level = "categories"; selection = category; listScroll = 0; }
    else if (kind == "category" && narrow) { level = "presets"; category = label; selection.clear(); listScroll = 0; }
    else if (kind == "category") { category = label; search.clear(); listScroll = 0; }
    else if (kind == "tab") { source = label; listScroll = 0; }
    else if (kind == "close") { close(); return; }
    else if (kind == "action") { runAction (label); return; }
    layout(); repaint();
}

void PresetMenu::mouseWheelMove (const juce::MouseEvent& e, const juce::MouseWheelDetails& w)
{
    if (getParentComponent() == nullptr)
        return;
    const auto p = toSheet (e.position);
    const float d = -w.deltaY * 120.0f;
    if (! narrow && lay.cats.contains (p))
        catScroll = juce::jlimit (0.0f, juce::jmax (0.0f, lay.catsContent - lay.cats.getHeight()), catScroll + d);
    else
        listScroll = juce::jlimit (0.0f, juce::jmax (0.0f, lay.listContent - lay.list.getHeight()), listScroll + d);
    layout(); repaint();
}

void PresetMenu::load (const juce::String& name, bool thenClose)
{
    current = name; edited = false; selection = name;
    if (onLoad) onLoad (name);
    if (thenClose) close();
    else { layout(); repaint(); }
}

void PresetMenu::ensureVisible (int index)
{
    if (lay.perColumn <= 0)
        return;
    const float rowTop = pm::kLayoutSectionHeadHeight + (float) (index % lay.perColumn) * pm::kLayoutRowHeight;
    const float h = lay.list.getHeight();
    if (rowTop - listScroll < pm::kLayoutSectionHeadHeight) listScroll = rowTop - pm::kLayoutSectionHeadHeight;
    if (rowTop + pm::kLayoutRowHeight - listScroll > h) listScroll = rowTop + pm::kLayoutRowHeight - h;
    listScroll = juce::jmax (0.0f, listScroll);
}

void PresetMenu::moveSelection (int delta)
{
    const auto items = listedItems();
    if (items.empty())
        return;
    int i = -1;
    const auto from = selection.isNotEmpty() ? selection : current;
    for (size_t k = 0; k < items.size(); ++k) if (items[k].first == from) i = (int) k;
    i = juce::jlimit (0, (int) items.size() - 1, i < 0 ? 0 : i + delta);
    layout();
    ensureVisible (i);
    load (items[(size_t) i].first, false);   // arrow keys load immediately; the menu stays open (owner)
}

bool PresetMenu::keyPressed (const juce::KeyPress& k)
{
    // narrow layout, categories level: arrows choose a category, Right or Return opens it
    if (narrow && level == "categories" && search.isEmpty())
    {
        const auto rows = categoryRows();
        const int at = juce::jmax (0, rows.indexOf (selection.isNotEmpty() ? selection : category));
        if (k.isKeyCode (juce::KeyPress::downKey) || k.isKeyCode (juce::KeyPress::upKey))
        {
            selection = rows[juce::jlimit (0, rows.size() - 1, at + (k.isKeyCode (juce::KeyPress::downKey) ? 1 : -1))];
            ensureVisible (rows.indexOf (selection)); layout(); repaint();
            return true;
        }
        if (k.isKeyCode (juce::KeyPress::rightKey) || k.isKeyCode (juce::KeyPress::returnKey))
        {
            category = rows[at]; level = "presets"; selection.clear(); listScroll = 0; layout(); repaint();
            return true;
        }
    }
    if (narrow && level == "presets" && search.isEmpty() && k.isKeyCode (juce::KeyPress::leftKey))
    {
        level = "categories"; selection = category; listScroll = 0; layout(); repaint();
        return true;
    }
    const int col = lay.twoColumns ? juce::jmax (1, lay.perColumn) : 0;
    if (k.isKeyCode (juce::KeyPress::downKey))  { moveSelection (1); return true; }
    if (k.isKeyCode (juce::KeyPress::upKey))    { moveSelection (-1); return true; }
    if (col && k.isKeyCode (juce::KeyPress::rightKey)) { moveSelection (col); return true; }
    if (col && k.isKeyCode (juce::KeyPress::leftKey))  { moveSelection (-col); return true; }
    if (k.isKeyCode (juce::KeyPress::returnKey)) { close(); return true; }                 // keeps the loaded preset
    if (k.isKeyCode (juce::KeyPress::escapeKey)) { if (proposedClosing) close(); return true; }
    if (k.isKeyCode (juce::KeyPress::backspaceKey)) { search = search.dropLastCharacters (1); listScroll = 0; layout(); repaint(); return true; }
    const auto ch = k.getTextCharacter();
    if (ch >= ' ' && ! k.getModifiers().isCommandDown() && ! k.getModifiers().isCtrlDown())
    {
        search << juce::String::charToString (ch);   // typing goes to search, across all categories and sources
        listScroll = 0; selection.clear(); layout(); repaint();
        return true;
    }
    return false;
}
} // namespace four::ui

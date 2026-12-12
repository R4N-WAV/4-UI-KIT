// four_ui_snapshot: renders the cases of reference/juce_compare/cases.json with the four_ui module.
// usage: four_ui_snapshot <kit root> <out dir>      or   four_ui_snapshot --behaviour
// writes <out>/<id>_juce.png (at cases.scale) and <out>/juce_boxes.json (every item's box, for compare.js)
#include <four_ui/four_ui.h>

using namespace four::ui;

static juce::Colour css (const juce::String& s, juce::Colour fallback)
{
    return s.startsWith ("#") ? juce::Colour ((juce::uint32) (0xff000000u | (juce::uint32) s.substring (1).getHexValue32())) : fallback;
}

static juce::var rect (juce::Rectangle<float> r)
{
    juce::Array<juce::var> a { r.getX(), r.getY(), r.getWidth(), r.getHeight() };
    return a;
}

struct Editor : public juce::Component
{
    juce::Colour plate;
    void paint (juce::Graphics& g) override { g.fillAll (plate); }
};

int runBehaviour();

int main (int argc, char** argv)
{
    if (argc >= 2 && juce::String (argv[1]) == "--behaviour")
    {
        juce::ScopedJuceInitialiser_GUI gui;
        return runBehaviour();
    }
    if (argc < 3) { std::fprintf (stderr, "usage: four_ui_snapshot <kit root> <out dir>\n"); return 2; }
    juce::ScopedJuceInitialiser_GUI gui;
    const juce::File root (juce::File::getCurrentWorkingDirectory().getChildFile (argv[1]));
    const juce::File out (juce::File::getCurrentWorkingDirectory().getChildFile (argv[2]));
    out.createDirectory();
    const auto cfg = juce::JSON::parse (root.getChildFile ("reference/juce_compare/cases.json"));
    const float scale = (float) cfg["scale"];
    const auto white = juce::ImageFileFormat::loadFrom (root.getChildFile ("reference/top_bar/private/4_white.png"));
    const auto black = juce::ImageFileFormat::loadFrom (root.getChildFile ("reference/top_bar/private/4_black.png"));
    if (! white.isValid()) std::printf ("note: no private 4 images; the bar is laid out without the mark\n");

    // the menu.js sample data
    const auto pd = cfg["presetData"];
    std::vector<PresetInfo> presets;
    juce::StringArray order;
    for (auto& c : *pd["categoryOrder"].getArray()) order.add (c.toString());
    auto isFav = [&] (const juce::String& n) { return pd["favourites"].getArray()->contains (n); };
    for (auto& c : order)
        for (auto& n : *pd["factory"][juce::Identifier (c)].getArray())
            presets.push_back ({ n.toString(), c, true, isFav (n.toString()) });
    for (auto& n : *pd["user"].getArray())
        presets.push_back ({ n.toString(), "User", false, isFav (n.toString()) });

    auto* results = new juce::DynamicObject();
    for (auto& c : *cfg["cases"].getArray())
    {
        const juce::String id = c["id"];
        const int W = c["w"];
        const bool dark = c["ink"].toString() == "dark";
        const auto plateBase = css (c["plateBase"], juce::Colour (0xff202020));

        TopBar bar;
        bar.setInkMode (dark ? InkMode::dark : InkMode::light);
        bar.setPlateBase (plateBase);
        bar.setMarkImages (white, black);
        bar.setProductName (c["name"]);
        bar.setPresetName (c["preset"], (bool) c["edited"]);
        juce::StringArray on;
        if (auto* a = c["on"].getArray()) for (auto& v : *a) on.add (v);
        else on.add ("a");
        bar.setActiveSlot (on.contains ("b") ? 1 : 0);
        if (! on.contains ("a") && ! on.contains ("b")) bar.setActiveSlot (-1);
        bar.setBypassed (on.contains ("bypass"));
        bar.setPasteEnabled (c.hasProperty ("disabled") && ! c["disabled"].getArray()->contains ("paste"));
        bar.setForcedState (c["hover"], c["pressed"], c["focus"]);
        const int barH = bar.getHeightForWidth (W);
        const float sc = W < topbar::kScaleBelowWidth ? (float) W / topbar::kScaleBelowWidth : 1.0f;
        const int H = c.hasProperty ("h") ? (int) c["h"] : juce::roundToInt ((float) barH + 30.0f * sc);   // as the reference page
        Editor ed;
        ed.plate = css (c["plate"], plateBase);
        ed.setSize (W, H);
        ed.addAndMakeVisible (bar);
        bar.setBounds (0, 0, W, barH);

        auto* r = new juce::DynamicObject();
        juce::Array<juce::var> items;
        for (auto& it : bar.getItems())
        {
            auto* o = new juce::DynamicObject();
            o->setProperty ("id", it.id); o->setProperty ("box", rect (it.bounds * bar.getScale()));
            items.add (juce::var (o));
        }
        r->setProperty ("items", items);
        r->setProperty ("fits", bar.fits());
        r->setProperty ("rows", bar.getRows());

        std::unique_ptr<PresetMenu> menu;
        if (c.hasProperty ("menu"))
        {
            const auto m = c["menu"];
            menu = std::make_unique<PresetMenu>();
            menu->setInkMode (dark ? InkMode::dark : InkMode::light);
            menu->setPresets (presets, order);
            const juce::String loaded = m.hasProperty ("loaded") ? m["loaded"].toString() : pd["current"].toString();
            menu->setCurrent (loaded, (bool) m["edited"]);
            menu->showIn (ed);
            menu->setView (m["search"], m.hasProperty ("category") ? m["category"].toString() : juce::String ("Vocals"), {}, m["selection"],
                           m.hasProperty ("level") ? m["level"].toString() : juce::String ("presets"));
            juce::Array<juce::var> boxes;
            for (auto& b : menu->getBoxes())
            {
                auto* o = new juce::DynamicObject();
                o->setProperty ("kind", b.kind); o->setProperty ("label", b.label);
                o->setProperty ("box", rect (b.bounds * menu->getScale()));
                boxes.add (juce::var (o));
            }
            r->setProperty ("menu", boxes);
            const auto f = menu->fitFor ((float) W, (float) H);
            r->setProperty ("menuFit", f.inside && f.header && f.footer && f.rows);
            r->setProperty ("visibleRows", f.visibleRows);
        }

        juce::Image img (juce::Image::ARGB, juce::roundToInt ((float) W * scale), juce::roundToInt ((float) H * scale), true);
        {
            juce::Graphics g (img);
            g.addTransform (juce::AffineTransform::scale (scale));
            ed.paintEntireComponent (g, true);
        }
        juce::FileOutputStream os (out.getChildFile (id + "_juce.png"));
        os.setPosition (0); os.truncate();
        juce::PNGImageFormat().writeImageToStream (img, os);
        results->setProperty (id, juce::var (r));
        std::printf ("%-14s rows=%d fits=%d%s\n", id.toRawUTF8(), bar.getRows(), (int) bar.fits(),
                     menu ? (juce::String (" menuFit=") + juce::String ((int) (bool) r->getProperty ("menuFit"))).toRawUTF8() : "");
        if (menu) menu->close();
    }
    out.getChildFile ("juce_boxes.json").replaceWithText (juce::JSON::toString (juce::var (results)));
    return 0;
}

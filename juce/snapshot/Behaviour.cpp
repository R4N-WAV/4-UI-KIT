// four_ui_snapshot --behaviour: operates the JUCE top bar and preset menu and checks the spec's behaviour rules.
#include <four_ui/four_ui.h>

using namespace four::ui;

namespace
{
struct Proc : juce::AudioProcessor
{
    juce::AudioParameterBool* bypass = new juce::AudioParameterBool ({ "bypass", 1 }, "Bypass", false);
    Proc() { addParameter (bypass); }
    using juce::AudioProcessor::processBlock;
    const juce::String getName() const override { return "test"; }
    void prepareToPlay (double, int) override {}
    void releaseResources() override {}
    void processBlock (juce::AudioBuffer<float>&, juce::MidiBuffer&) override {}
    double getTailLengthSeconds() const override { return 0; }
    bool acceptsMidi() const override { return false; }
    bool producesMidi() const override { return false; }
    juce::AudioProcessorEditor* createEditor() override { return nullptr; }
    bool hasEditor() const override { return false; }
    int getNumPrograms() override { return 1; }
    int getCurrentProgram() override { return 0; }
    void setCurrentProgram (int) override {}
    const juce::String getProgramName (int) override { return {}; }
    void changeProgramName (int, const juce::String&) override {}
    void getStateInformation (juce::MemoryBlock&) override {}
    void setStateInformation (const void*, int) override {}
};

struct Gestures : juce::AudioProcessorParameter::Listener
{
    int begins = 0, ends = 0;
    void parameterValueChanged (int, float) override {}
    void parameterGestureChanged (int, bool starting) override { (starting ? begins : ends)++; }
};

int failures = 0, checks = 0;
void check (bool ok, const char* what)
{
    ++checks;
    if (! ok) ++failures;
    std::printf ("%s  %s\n", ok ? "ok  " : "FAIL", what);
}

juce::Button* key (juce::Component& bar, const juce::String& id)
{
    for (auto* c : bar.getChildren())
        if (auto* b = dynamic_cast<juce::Button*> (c); b != nullptr && b->getName() == id)
            return b;
    return nullptr;
}

void click (juce::Button* b)
{
    if (b == nullptr) return;
    b->triggerClick();
    juce::MessageManager::getInstance()->runDispatchLoopUntil (30);
}

void clickAt (juce::Component& c, juce::Point<float> p)
{
    auto src = juce::Desktop::getInstance().getMainMouseSource();
    const auto now = juce::Time::getCurrentTime();
    juce::MouseEvent e (src, p, {}, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, &c, &c, now, p, now, 1, false);
    c.mouseUp (e);
}

juce::Image flat (juce::Colour col)
{
    juce::Image i (juce::Image::ARGB, 100, 40, true);
    juce::Graphics (i).fillAll (col);
    return i;
}
}

int runBehaviour()
{
    // -- top bar ------------------------------------------------------------------------------------------------
    {
        TopBar bar;
        bar.setBounds (0, 0, 1000, 40);
        int slot = -1, prev = 0, menuOpen = 0;
        bool bypassed = false;
        bar.onSelectSlot = [&] (int s) { slot = s; };
        bar.onPrevPreset = [&] { ++prev; };
        bar.onOpenPresetMenu = [&] { ++menuOpen; };
        bar.onBypassChanged = [&] (bool b) { bypassed = b; };
        click (key (bar, "b"));
        check (slot == 1, "bar: clicking B selects slot B");
        click (key (bar, "prev"));
        check (prev == 1, "bar: the left chevron steps to the previous preset");
        click (key (bar, "preset"));
        check (menuOpen == 1, "bar: clicking the preset window opens the preset menu");
        static_cast<juce::Component*> (key (bar, "preset"))->keyPressed (juce::KeyPress (juce::KeyPress::leftKey));
        check (prev == 2, "bar: the left arrow on the focused preset window steps back");
        click (key (bar, "bypass"));
        check (bypassed, "bar: BYPASS toggles (no parameter attached)");
        check (! key (bar, "paste")->isEnabled(), "bar: Paste starts disabled (nothing copied)");
        const juce::StringArray all { "prev", "next", "preset", "save", "revert", "a", "b", "copy", "paste", "settings", "menu", "bypass" };
        auto allShown = [&] { for (auto& id : all) if (key (bar, id) == nullptr || ! key (bar, id)->isVisible()) return false; return true; };
        check (bar.getRows() == 1 && allShown(), "bar: 1000 px is one row with every key");
        for (int w : { 939, 800, 677, 580, 460, 380, 300, 240, 200, 170, 120 })
        {
            bar.setBounds (0, 0, w, bar.getHeightForWidth (w));
            if (! allShown() || ! bar.fits()) { check (false, (juce::String ("bar: every key shown and fitting at ") + juce::String (w) + " px").toRawUTF8()); break; }
        }
        check (true, "bar: every key shown and fitting from 939 down to 120 px (nothing hidden)");
        bar.setBounds (0, 0, 580, bar.getHeightForWidth (580));
        check (bar.getRows() == 2 && bar.getHeightForWidth (580) == 80, "bar: at 580 px the bar wraps onto 2 rows (80 px)");
        bar.setBounds (0, 0, 120, bar.getHeightForWidth (120));
        check (bar.getScale() < 1.0f && std::abs (bar.getScale() - 120.0f / topbar::kScaleBelowWidth) < 0.001f, "bar: below kScaleBelowWidth the bar is scaled, not cut");
        bar.setBounds (0, 0, 580, bar.getHeightForWidth (580));
        check (bar.fits(), "bar: everything fits at 580 px");
        check (key (bar, "bypass")->getTitle() == "Bypass plugin" && key (bar, "prev")->getTitle() == "Previous preset", "bar: keys have accessible names");
    }
    {
        Proc proc;
        Gestures gl;
        proc.bypass->addListener (&gl);
        TopBar bar;
        bar.setBounds (0, 0, 1000, 40);
        bar.attachBypassParameter (*proc.bypass);
        click (key (bar, "bypass"));
        check (proc.bypass->get() && gl.begins == 1 && gl.ends == 1, "bar: BYPASS sets the host parameter as one gesture");
        proc.bypass->setValueNotifyingHost (0.0f);
        juce::MessageManager::getInstance()->runDispatchLoopUntil (30);
        click (key (bar, "bypass"));
        check (proc.bypass->get() && gl.begins == 2, "bar: a host change is followed, the next click bypasses again");
        proc.bypass->removeListener (&gl);
    }
    {
        InkMode m;
        check (TopBar::chooseInkMode (flat (juce::Colour (0xff202020)), m) && m == InkMode::light, "ink: a dark plate takes light ink");
        check (TopBar::chooseInkMode (flat (juce::Colour (0xffe8edf1)), m) && m == InkMode::dark, "ink: a light plate takes dark ink");
        auto mixed = flat (juce::Colours::black);
        juce::Graphics (mixed).fillRect (0, 0, 50, 40);
        { juce::Graphics g (mixed); g.setColour (juce::Colours::white); g.fillRect (0, 0, 50, 40); }
        check (! TopBar::chooseInkMode (mixed, m), "ink: a half-white, half-black plate passes neither: the plate must change");
    }

    // -- preset menu --------------------------------------------------------------------------------------------
    std::vector<PresetInfo> presets {
        { "Lead Vocal - Gentle", "Vocals" }, { "Lead Vocal - Smooth", "Vocals" }, { "Vocal Bus - Glue", "Vocals" },
        { "Drum Bus - Glue", "Drums", true, true }, { "Kick - Punch", "Drums" }, { "Mix Bus - Warm", "Mix & Master" },
        { "My Vox Chain", "User", false } };
    auto open = [&] (juce::Component& ed, PresetMenu& menu, const juce::String& current)
    {
        menu.setPresets (presets, { "Vocals", "Drums", "Mix & Master" });
        menu.setCurrent (current, false);
        menu.showIn (ed);
    };
    {
        juce::Component ed; ed.setSize (1000, 480);
        PresetMenu menu; juce::StringArray loaded; int closed = 0;
        menu.onLoad = [&] (const juce::String& n) { loaded.add (n); };
        menu.onClosed = [&] { ++closed; };
        open (ed, menu, "Lead Vocal - Gentle");
        menu.keyPressed (juce::KeyPress (juce::KeyPress::downKey));
        check (loaded == juce::StringArray { "Lead Vocal - Smooth" } && menu.getParentComponent() == &ed, "menu: the down arrow loads the next preset and the menu stays open");
        menu.keyPressed (juce::KeyPress (juce::KeyPress::downKey));
        check (loaded[1] == "Vocal Bus - Glue", "menu: arrows walk the open category");
        for (auto ch : juce::String ("bus")) menu.keyPressed (juce::KeyPress (0, {}, ch));
        int matches = 0; juce::String head;
        for (auto& b : menu.getBoxes()) { if (b.kind.startsWith ("preset")) ++matches; if (b.kind == "head" && b.bounds.getX() > 100) head = b.label; }
        check (matches == 3 && head == "3 matches", "menu: typing searches across all categories (3 matches for 'bus')");
        menu.keyPressed (juce::KeyPress (juce::KeyPress::escapeKey));
        check (menu.getParentComponent() == &ed, "menu: Esc does not close while that rule is only proposed");
        menu.keyPressed (juce::KeyPress (juce::KeyPress::returnKey));
        check (menu.getParentComponent() == nullptr && closed == 1, "menu: Return closes, keeping the loaded preset");
    }
    {
        juce::Component ed; ed.setSize (1000, 480);
        PresetMenu menu; juce::String loaded; int closed = 0, renames = 0;
        menu.onLoad = [&] (const juce::String& n) { loaded = n; };
        menu.onClosed = [&] { ++closed; };
        menu.onRename = [&] { ++renames; };
        open (ed, menu, "Lead Vocal - Gentle");
        const auto origin = PresetMenu::sheetBoundsFor (1000, 480, topbar::kBarHeight).getPosition() - menu.getPosition().toFloat();
        auto centreOf = [&] (const juce::String& kind, const juce::String& label)
        {
            for (auto& b : menu.getBoxes()) if (b.kind.startsWith (kind) && b.label == label) return b.bounds.getCentre() + origin;
            return juce::Point<float> (-100, -100);
        };
        clickAt (menu, centreOf ("action", "Rename"));
        check (renames == 0, "menu: Rename is disabled while a factory preset is current");
        clickAt (menu, centreOf ("category", "Drums"));
        clickAt (menu, centreOf ("preset", "Kick - Punch"));
        check (loaded == "Kick - Punch" && menu.getParentComponent() == nullptr && closed == 1, "menu: one click on a preset loads it and closes the menu");
        open (ed, menu, "My Vox Chain");
        clickAt (menu, centreOf ("action", "Rename"));
        check (renames == 1, "menu: Rename works on a user preset");
        menu.setProposedClosing (true);
        menu.keyPressed (juce::KeyPress (juce::KeyPress::escapeKey));
        check (menu.getParentComponent() == nullptr, "menu: with the proposed rules switched on, Esc closes");
    }
    {
        // narrow windows: the menu sits under the wrapped bar, keeps every tab and action, categories open in place
        for (auto [w, h] : { std::pair<int, int> { 580, 290 }, { 300, 440 }, { 200, 540 }, { 120, 460 } })
        {
            juce::Component ed; ed.setSize (w, h);
            TopBar bar; ed.addAndMakeVisible (bar); bar.setBounds (0, 0, w, bar.getHeightForWidth (w));
            PresetMenu menu;
            open (ed, menu, "Lead Vocal - Gentle");
            const auto f = menu.fitFor ((float) w, (float) h);
            int tabs = 0, actions = 0;
            for (auto& b : menu.getBoxes()) { tabs += b.kind == "tab"; actions += b.kind == "action"; }
            const auto msg = juce::String ("menu: ") + juce::String (w) + " x " + juce::String (h) + " fits under the " + juce::String (bar.getRows())
                           + "-row bar with all 4 tabs and all 4 actions";
            check (f.inside && f.header && f.footer && f.rows && tabs == 4 && actions == 4
                   && menu.getBounds().getRight() <= w && menu.getBounds().getBottom() <= h
                   && PresetMenu::sheetBoundsFor ((float) w, (float) h, (float) bar.getHeight()).getY() >= (float) bar.getHeight(), msg.toRawUTF8());
        }
        juce::Component ed; ed.setSize (300, 440);
        TopBar bar; ed.addAndMakeVisible (bar); bar.setBounds (0, 0, 300, bar.getHeightForWidth (300));
        PresetMenu menu; juce::StringArray loaded;
        menu.onLoad = [&] (const juce::String& n) { loaded.add (n); };
        open (ed, menu, "Lead Vocal - Gentle");
        check (menu.isNarrow(), "menu: 300 px uses the narrow layout");
        menu.keyPressed (juce::KeyPress (juce::KeyPress::leftKey));
        int cats = 0; for (auto& b : menu.getBoxes()) cats += b.kind == "category";
        check (cats == 5, "menu narrow: Left goes back to the categories (All, 3 banks, User)");
        menu.keyPressed (juce::KeyPress (juce::KeyPress::downKey));
        menu.keyPressed (juce::KeyPress (juce::KeyPress::returnKey));
        juce::String head; for (auto& b : menu.getBoxes()) if (b.kind == "head") head = b.label;
        check (head == "Drums" && menu.getParentComponent() == &ed, "menu narrow: Down then Return opens the next category in place");
        menu.keyPressed (juce::KeyPress (juce::KeyPress::downKey));
        check (loaded.size() == 1 && loaded[0] == "Drum Bus - Glue", "menu narrow: arrows still audition presets");
    }
    std::printf ("%s (%d checks)\n", failures ? "FAIL" : "PASS", checks);
    return failures ? 1 : 0;
}

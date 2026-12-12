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
        check (! bar.isCompact() && key (bar, "copy")->isVisible(), "bar: 1000 px is the full bar");
        juce::PopupMenu full; bar.addCompactItemsTo (full);
        check (full.getNumItems() == 0, "bar: full mode adds nothing to the ... menu");
        bar.setBounds (0, 0, 939, 40);
        check (bar.isCompact() && ! key (bar, "copy")->isVisible() && ! key (bar, "settings")->isVisible(), "bar: 939 px is compact; Copy and settings move out");
        juce::PopupMenu m; bar.addCompactItemsTo (m);
        check (m.getNumItems() == 4, "bar: compact mode adds Revert, Copy, Paste, Settings to the ... menu");
        bar.setBounds (0, 0, 580, 40);
        check (bar.fits(), "bar: everything fits at the 580 px minimum");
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
        const auto origin = PresetMenu::sheetBoundsFor (1000, 480).getPosition() - menu.getPosition().toFloat();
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
        juce::Component ed; ed.setSize (580, 240);
        PresetMenu menu;
        open (ed, menu, "Lead Vocal - Gentle");
        const auto f = menu.fitFor (580, 240);
        check (f.inside && f.header && f.footer && f.rows, "menu: fits the smallest window, 580 x 240, with 3 rows");
        check (menu.getBounds().getRight() <= 580 && menu.getBounds().getBottom() <= 240, "menu: never extends past the plugin's edge");
    }
    std::printf ("%s (%d checks)\n", failures ? "FAIL" : "PASS", checks);
    return failures ? 1 : 0;
}

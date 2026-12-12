#pragma once

namespace four::ui
{
/** One preset as the menu lists it. */
struct PresetInfo
{
    juce::String name, category;   // category: a factory bank ("Vocals") or anything for user presets
    bool factory = true, favourite = false;
};

/** The 4 preset menu, "Browser sheet" (rules/PRESET_MENU_SPEC.md). Opens from the top bar's preset window and
    always stays inside the plugin window. The product supplies the preset list and does the actual loading. */
class PresetMenu : public juce::Component
{
public:
    PresetMenu();
    ~PresetMenu() override;

    void setInkMode (InkMode);
    /** All presets, and the order of the factory banks (the category column lists ALL, these, USER). */
    void setPresets (std::vector<PresetInfo>, juce::StringArray factoryCategoryOrder);
    /** The loaded preset (shown as a solid stamp; " *" when edited). */
    void setCurrent (const juce::String& name, bool edited);

    /** Opens the sheet inside `editor` (sized and placed per spec section 2) and takes the keyboard focus.
        Opens on the current preset's category. */
    void showIn (juce::Component& editor);
    void close();

    // -- what the menu asks the product to do ---------------------------------------------------------------------
    std::function<void (const juce::String& presetName)> onLoad;   // arrow keys: menu stays open; click: then closes
    std::function<void()> onClosed, onSaveAs, onRename, onDelete, onShowFolder;

    /** Esc and click-outside close the menu. PROPOSED in the spec, not approved: off until the owner decides. */
    void setProposedClosing (bool enabled) { proposedClosing = enabled; }

    /** Sheet bounds in an editor of width W and height H (section 2). */
    static juce::Rectangle<float> sheetBoundsFor (float W, float H);

    // -- for tests and reference snapshots ----------------------------------------------------------------------
    void setView (const juce::String& search, const juce::String& category, const juce::String& source, const juce::String& selection);
    struct Box { juce::String kind, label; juce::Rectangle<float> bounds; };
    /** Every drawn part (sheet, search, tab, close, category row, head, preset row, action), in sheet coordinates. */
    const std::vector<Box>& getBoxes() const noexcept { return boxes; }
    struct Fit { bool inside = false, header = false, footer = false, rows = false; int visibleRows = 0; };
    Fit fitFor (float W, float H) const;

    void paint (juce::Graphics&) override;
    void resized() override;
    bool keyPressed (const juce::KeyPress&) override;
    void mouseMove (const juce::MouseEvent&) override;
    void mouseExit (const juce::MouseEvent&) override;
    void mouseUp (const juce::MouseEvent&) override;
    void mouseWheelMove (const juce::MouseEvent&, const juce::MouseWheelDetails&) override;
    void parentSizeChanged() override;

private:
    InkMode ink = InkMode::light;
    std::vector<PresetInfo> presets;
    juce::StringArray categories;   // factory banks
    juce::String current, search, category { "All" }, source { "All" }, selection, hover;
    bool edited = false, proposedClosing = false;
    float listScroll = 0.0f, catScroll = 0.0f;
    juce::Image backdrop;
    std::vector<Box> boxes;
    struct Layout { juce::Rectangle<float> header, body, footer, cats, list, listRows; bool twoColumns = false; int perColumn = 0; } lay;
    std::unique_ptr<juce::MouseListener> outsideListener;

    std::vector<std::pair<juce::String, juce::String>> listedItems() const;   // name, note
    bool currentIsFactory() const;
    void layout();
    void load (const juce::String& name, bool thenClose);
    void moveSelection (int delta);
    void ensureVisible (int index);
    const Box* hit (juce::Point<float>) const;
    juce::Colour inkColour() const { return Style::ink (ink); }
    void captureBackdrop (juce::Component& editor);

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (PresetMenu)
};
} // namespace four::ui

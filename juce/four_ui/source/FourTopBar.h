#pragma once

namespace four::ui
{
/** The 4 top bar, "Silkscreen" (rules/TOP_BAR_SPEC.md). Identical in every 4 plugin.

    Put it at the top of the editor, full width, kBarHeight tall, over the product's own plate. The bar sits on
    smoked glass: a blur of the face behind it under a translucent tint (TOP_BAR_SPEC section 1). The product supplies its name, preset name, plate colour, ink mode and the two 4 images
    made by tools/make_mark_variants.py; everything else is fixed.
*/
class TopBar : public juce::Component
{
public:
    TopBar();
    ~TopBar() override;

    // -- what the product supplies ----------------------------------------------------------------------------
    void setInkMode (InkMode);
    InkMode getInkMode() const noexcept                  { return ink; }
    /** The product's plateBase colour: the label colour of an "on" key (TOP_BAR_SPEC §6.4). */
    void setPlateBase (juce::Colour);
    void setProductName (const juce::String&);
    /** The 4, white for light ink and black (the master) for dark ink. Never redrawn: images only. */
    void setMarkImages (juce::Image white, juce::Image black);

    // -- state shown by the bar --------------------------------------------------------------------------------
    void setPresetName (const juce::String& name, bool edited);
    void setActiveSlot (int slot);                       // 0 = A, 1 = B
    void setBypassed (bool);
    void setPasteEnabled (bool);
    /** Optional: drive BYPASS from the host bypass parameter (one click = one automation gesture). */
    void attachBypassParameter (juce::RangedAudioParameter&, juce::UndoManager* = nullptr);

    // -- what the bar asks the product to do (all on the message thread) -----------------------------------------
    std::function<void()> onPrevPreset, onNextPreset, onOpenPresetMenu, onSavePreset, onRevertPreset;
    std::function<void (int slot)> onSelectSlot;   // the A/B key asks for the other slot; confirm with setActiveSlot
    std::function<void()> onCopySlot, onPasteSlot, onSettings, onMenu;
    std::function<void (bool bypassed)> onBypassChanged;   // only used when no parameter is attached

    /** Where the preset menu must open: the preset window's bounds in this component. */
    juce::Rectangle<int> getPresetWindowBounds() const;

    // -- layout, for tests and for products that place things relative to the bar --------------------------------
    struct Item { juce::String id; juce::Rectangle<float> bounds; };
    /** Every item of the bar in order, as laid out for the current width (spacers included). */
    const std::vector<Item>& getItems() const noexcept { return items; }
    /** Rows in use: 1, or more when the window is too narrow for one (nothing is ever hidden; TOP_BAR_SPEC section 3). */
    int getRows() const noexcept { return rows; }
    /** Below kScaleBelowWidth the bar is laid out at that width and drawn scaled: this factor (else 1). */
    float getScale() const noexcept { return uiScale; }
    /** The bar's height in a window this wide (rows x kRowHeight, scaled below kScaleBelowWidth). Give the bar this
        height in resized(); the face keeps this zone clear. */
    int getHeightForWidth (int windowWidth) const;
    /** True when everything fits inside the padding and the preset window does not collide (the fit check). */
    bool fits() const;

    /** Takes the blur of the face behind the bar again. The bar does this itself when it is laid out; call it after
        the face under the bar zone changes (a new skin, a plate colour change). Live parts never sit there. */
    void refreshBackdrop();

    /** Reference snapshots only: show an item hovered, pressed or focused without a mouse. */
    void setForcedState (const juce::String& hoverId, const juce::String& pressedId, const juce::String& focusId);

    /** TOP_BAR_SPEC §6.3: which ink the bar zone of a face allows (the whole glass applied, 95 % of pixels at 4.5:1).
        Returns false when neither passes: the plate must change, never the bar. */
    static bool chooseInkMode (const juce::Image& barZone, InkMode& result);

    void paint (juce::Graphics&) override;
    void paintOverChildren (juce::Graphics&) override;
    void parentHierarchyChanged() override;
    void resized() override;

private:
    class Key;
    friend class Key;
    InkMode ink = InkMode::light;
    juce::Colour plateBase { 0xff202020 };
    juce::String productName { "PRODUCT" }, presetName { "Default" };
    bool presetEdited = false, bypassed = false;
    float uiScale = 1.0f;
    int rows = 1;
    int activeSlot = 0;
    juce::Image markWhite, markBlack;
    std::vector<Item> items;
    std::map<juce::String, std::unique_ptr<Key>> keys;   // every key, always shown
    juce::String forcedHover, forcedPressed, forcedFocus;
    std::unique_ptr<juce::ParameterAttachment> bypassAttachment;
    juce::Image backdrop;          // the face behind the bar zone, blurred (TOP_BAR_SPEC section 1)
    bool capturing = false;        // true while the face behind is being captured: the bar draws nothing
    bool backdropPending = false;

    void layoutItems();
    int layoutFor (float windowWidth, std::vector<Item>& out, float& scale) const;
    float markWidth() const;
    void keyClicked (const juce::String& id);
    juce::Colour inkColour() const { return Style::ink (ink); }
    static juce::String labelFor (const juce::String& id);
    static juce::String accessibleName (const juce::String& id);

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (TopBar)
};
} // namespace four::ui

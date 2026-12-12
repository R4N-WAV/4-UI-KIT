// GENERATED from tokens/preset_menu.tokens.json by tools/gen_preset_menu.py. Do not edit.
window.PRESETMENU = {
 "$schema_note": "4 UI KIT preset menu ('Browser sheet') tokens. Inherits ink, type, cut and states from tokens/top_bar.tokens.json. Units: logical px at 100 %. Explained in rules/PRESET_MENU_SPEC.md. Checked by tools/gen_preset_menu.py and reference/preset_menu/fitcheck.js.",
 "component": "preset_menu",
 "name": "Browser sheet",
 "version": "1.1.0",
 "status": "approved 2026-12-12: M2 chosen; always inside the plugin window and proportional to it; surface follows the bar's ink mode; actions Save as / Rename / Delete / Show folder; arrow keys load and keep the menu open, a single click loads and closes; v1.1.0: any plugin width without hiding anything (owner, 2026-12-12): narrow layout below 580 px, wrapping header and footer, scaling with the bar below its scaleBelowWidth",
 "inherits": "tokens/top_bar.tokens.json",
 "sheet": {
  "rule": "always inside the plugin window, never past its edge",
  "insetX": 10,
  "gapBelowBar": 4,
  "insetBottom": 8,
  "maxWidth": 960,
  "maxHeight": 420,
  "narrowBelowWindowWidth": 580,
  "minWindowHeight": 240,
  "minVisibleRows": 3,
  "minWindowHeightRule": "minWindowHeight holds from narrowBelowWindowWidth up; narrower windows need more height for the wrapped bar, header and footer: reference/preset_menu/fitcheck.js lists the minimum height per width"
 },
 "layout": {
  "padX": 10,
  "headerHeight": 38,
  "footerHeight": 34,
  "searchWidthFraction": 0.3,
  "searchMinWidth": 130,
  "searchMaxWidth": 260,
  "tabHeight": 22,
  "tabs": [
   "All",
   "Factory",
   "User",
   "★"
  ],
  "categoryWidthFraction": 0.2,
  "categoryMinWidth": 104,
  "categoryMaxWidth": 170,
  "twoColumnListFromWidth": 720,
  "rowHeight": 24,
  "sectionHeadHeight": 22,
  "sectionHeadSize": 10,
  "sectionHeadOpacity": 0.55,
  "dividerOpacity": 0.18,
  "scrollBarWidth": 2,
  "scrollBarOpacity": 0.45,
  "footerActions": [
   "Save as…",
   "Rename",
   "Delete",
   "Show folder"
  ],
  "footerAlign": "right",
  "actionHeight": 22
 },
 "surfaces": {
  "light": {
   "use": "with the bar's light ink mode (dark plates)",
   "fill": "rgba(16,16,18,0.94)",
   "sheen": "rgba(255,255,255,0.06)",
   "edgeOpacity": 0.45,
   "stampText": "#141416",
   "shadow": "2px 3px 10px rgba(0,0,0,0.55)",
   "searchFill": "rgba(0,0,0,0.45)"
  },
  "dark": {
   "use": "with the bar's dark ink mode (light plates)",
   "fill": "rgba(238,236,232,0.95)",
   "sheen": "rgba(255,255,255,0.35)",
   "edgeOpacity": 0.45,
   "stampText": "#EEECE8",
   "shadow": "2px 3px 10px rgba(0,0,0,0.30)",
   "searchFill": "rgba(255,255,255,0.55)"
  },
  "backdropBlur": 6,
  "rule": "the menu uses the same ink mode as the bar of the plugin it belongs to"
 },
 "rows": {
  "current": "solid ink stamp cut at 75°, text in surfaces.*.stampText; ' *' when edited",
  "selection": "keyboard/hover: ink fill at hoverFillOpacity, cut at 75°",
  "favouriteMark": "9 × 9 parallelogram (75°) in the LED amber",
  "unsavedRow": "while the menu is open and the preset had unsaved edits: first list row '↩ Unsaved: <name> *' (proposed)",
  "factoryReadOnly": "Rename and Delete disabled (disabledOpacity) while a factory preset is current"
 },
 "behaviour": {
  "open": "click the preset window, or Return when it has focus",
  "typing": "goes to the search field; filters across all categories and sources",
  "arrowKeys": "move the selection AND load that preset immediately; the menu stays open (owner, 2026-12-12)",
  "singleClick": "loads the preset and closes the menu (owner, 2026-12-12)",
  "return": "closes the menu, keeping the loaded preset",
  "escape": "closes the menu, keeping the loaded preset (proposed)",
  "clickOutside": "closes the menu (proposed)",
  "unsavedEdits": "kept reachable through the unsaved row until the menu closes (proposed)"
 },
 "narrow": {
  "rule": "below sheet.narrowBelowWindowWidth: one column; the search field fills the first header row with the close key; the source tabs wrap onto the next header row(s); categories become rows of the list and a category opens in place, its head ('< VOCALS') going back; the footer actions wrap onto more rows, right-aligned. Nothing is hidden. Below the bar's scaleBelowWidth the menu is laid out at that width and scaled with the bar.",
  "searchMinWidth": 80,
  "extraRowHeight": 28,
  "chevronSize": 10
 }
};

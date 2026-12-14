#!/usr/bin/env python3
"""Re-apply persistent localStorage autosave to exported RTK index.html.
Artifact builder keeps session-only save; GitHub Pages build persists on device."""
import pathlib, sys
p = pathlib.Path(__file__).with_name('index.html')
s = p.read_text()
if 'rtk_tam_quoc_save_v7' in s:
    print('already patched'); sys.exit(0)
reps = [
 ("          MEM_SAVE_AT = savedAt;\n          return true;",
  "          MEM_SAVE_AT = savedAt;\n"
  "          try { localStorage.setItem('rtk_tam_quoc_save_v7', MEM_SAVE); } catch (e2) {}\n"
  "          return true;"),
 ("      function loadGame() {\n        if (!MEM_SAVE) return false;",
  "      function loadGame() {\n"
  "        if (!MEM_SAVE) { try { MEM_SAVE = localStorage.getItem('rtk_tam_quoc_save_v7'); } catch (e) {} }\n"
  "        if (!MEM_SAVE) return false;"),
 ("function hasSave() { return !!MEM_SAVE; }",
  "function hasSave() { if (MEM_SAVE) return true; try { return !!localStorage.getItem('rtk_tam_quoc_save_v7'); } catch (e) { return false; } }"),
 ("function clearSave() { MEM_SAVE = null; MEM_SAVE_AT = 0; }",
  "function clearSave() { MEM_SAVE = null; MEM_SAVE_AT = 0; try { localStorage.removeItem('rtk_tam_quoc_save_v7'); } catch (e) {} }"),
 ("Chưa có bản lưu trong phiên này", "Chưa có bản lưu tự động"),
 ("Tự lưu trong phiên · ", "Tự lưu trên máy · "),
 ("      newGame();\n      saveGame();\n      refreshTop(); refreshInfo();",
  "      newGame();\n"
  "      var restoredSave = false;\n"
  "      try { restoredSave = loadGame(); } catch (e) { restoredSave = false; }\n"
  "      if (!restoredSave) saveGame();\n"
  "      refreshTop(); refreshInfo();\n"
  "      if (restoredSave) setTimeout(function () { toast('Đã khôi phục ván đang chơi', 2600); }, 600);\n"
  "      try { window.addEventListener('beforeunload', function () { saveGame(); });\n"
  "            document.addEventListener('visibilitychange', function () { if (document.hidden) saveGame(); }); } catch (e) {}"),
]
for old, new in reps:
    n = s.count(old)
    assert n == 1, (n, old[:60])
    s = s.replace(old, new)
p.write_text(s)
print('patched persistent autosave')

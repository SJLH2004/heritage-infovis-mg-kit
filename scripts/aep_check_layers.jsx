/* 检查 AE 工程某合成（默认层数最多的主合成）的图层结构并写日志。
 * 用途：交付前核对主合成层数、音频层 hasAudio / audioActive / enabled / in / out。
 *
 * 用法：
 *   1. 复制本文件为 my_check.jsx，改下面 CFG；
 *   2. "C:\Program Files\Adobe\Adobe After Effects 2023\Support Files\AfterFX.exe" -noui -r my_check.jsx
 *   3. 看 CFG.LOG：先输出 project_items / comps，再逐层输出，最后 END。
 *      不保存工程（仅打开读取），不会改动 AEP。
 */
var CFG = {
    AEP: "C:/work/project.aep",
    COMP: "",            // 留空 = 自动（含音频层的合成里取层数最多者，没有则取层数最多者）
    LOG: "C:/work/aep_check.txt"
};

(function () {
    var log = new File(CFG.LOG);
    log.encoding = "UTF-8";
    log.open("w");
    function ln(s) { log.writeln(s); }
    try {
        var f = new File(CFG.AEP);
        if (!f.exists) throw new Error("AEP not found: " + CFG.AEP);
        app.open(f);
        ln("AEP=" + f.fsName);
        ln("project_items=" + app.project.numItems);

        var comps = [];
        for (var i = 1; i <= app.project.numItems; i++) {
            var it = app.project.item(i);
            if (it instanceof CompItem) {
                comps.push(it.name + "|layers=" + it.numLayers + "|dur=" + it.duration + "|" + it.width + "x" + it.height + "@" + it.frameRate);
            }
        }
        ln("COMPS " + comps.length);
        for (var c = 0; c < comps.length; c++) ln("  " + comps[c]);

        var comp = null;
        if (CFG.COMP) {
            for (var k = 1; k <= app.project.numItems; k++) {
                var ci = app.project.item(k);
                if (ci instanceof CompItem && ci.name == CFG.COMP) { comp = ci; break; }
            }
        } else {
            // 优先取「含音频层且层数最多」的合成（即主合成），否则取层数最多的合成
            var bestAudio = 0, compAudio = null, bestAny = 0;
            for (var j = 1; j <= app.project.numItems; j++) {
                var cj = app.project.item(j);
                if (!(cj instanceof CompItem)) continue;
                if (cj.numLayers > bestAny) { bestAny = cj.numLayers; comp = cj; }
                var hasA2 = false;
                for (var m = 1; m <= cj.numLayers; m++) {
                    try { if (cj.layer(m).hasAudio) { hasA2 = true; break; } } catch (e) {}
                }
                if (hasA2 && cj.numLayers > bestAudio) { bestAudio = cj.numLayers; compAudio = cj; }
            }
            if (compAudio) comp = compAudio;
        }
        if (!comp) throw new Error("Comp not found: " + CFG.COMP);

        ln("MASTER=" + comp.name + " layers=" + comp.numLayers + " dur=" + comp.duration + " " + comp.width + "x" + comp.height + "@" + comp.frameRate);
        ln("--- layers (bottom -> top) ---");
        var audioCount = 0;
        for (var L = 1; L <= comp.numLayers; L++) {
            var layer = comp.layer(L);
            var hasA = 0, actA = 0, en = 0;
            try { hasA = layer.hasAudio ? 1 : 0; } catch (e) {}
            try { actA = layer.audioActive ? 1 : 0; } catch (e) {}
            try { en = layer.enabled ? 1 : 0; } catch (e) {}
            if (hasA) audioCount++;
            var src = "";
            try { src = layer.source ? layer.source.name : ""; } catch (e) {}
            ln("L" + L + "|" + layer.name + "|hasAudio=" + hasA + "|audioActive=" + actA + "|enabled=" + en +
               "|in=" + layer.inPoint + "|out=" + layer.outPoint + "|start=" + layer.startTime + "|src=" + src);
        }
        ln("AUDIO_LAYERS=" + audioCount);
        ln("END");
    } catch (e) {
        ln("ERROR " + e + " line=" + (e.line || "?"));
    }
    log.close();
})();
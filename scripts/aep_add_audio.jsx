/* 将混好的音频导入 After Effects 主合成，另存为新的 AEP（绝不覆盖原工程）。
 *
 * 用法（Windows）：
 *   1. 复制本文件为 my_add_audio.jsx，修改下面 CFG 的路径；
 *   2. 关闭正在编辑同名工程，运行：
 *      "C:\Program Files\Adobe\Adobe After Effects 2023\Support Files\AfterFX.exe" -noui -r my_add_audio.jsx
 *   3. 查看 CFG.LOG 是否出现 SAVED；脚本结束后检查是否残留 AfterFX 进程。
 *
 * 说明：音频从 0 秒铺到 outPoint；每条音轨单独一层，便于用户之后在 AE 里分轨调音量。
 */
var CFG = {
    AEP_IN: "C:/work/ae_user_copy.aep",
    AEP_OUT: "C:/work/ae_with_audio.aep",
    MASTER_COMP: "JIANGYUAN_MG_v5",
    LOG: "C:/work/ae_add_audio.log",
    AUDIO: [
        { path: "C:/work/audio/mix.wav", name: "配乐_主题", inPoint: 0, outPoint: 42 }
        // { path: "C:/work/audio/voice.wav", name: "配音_旁白", inPoint: 0, outPoint: 42 },
        // { path: "C:/work/audio/sfx.wav", name: "音效_SFX", inPoint: 0, outPoint: 42 }
    ]
};

(function () {
    var log = new File(CFG.LOG);
    log.encoding = "UTF-8";
    log.open("w");
    function ln(s) { log.writeln(s); }
    try {
        var inF = new File(CFG.AEP_IN), outF = new File(CFG.AEP_OUT);
        if (inF.fsName === outF.fsName) throw new Error("AEP_OUT 不能等于 AEP_IN，必须另存副本");
        if (!inF.exists) throw new Error("找不到 AEP_IN: " + CFG.AEP_IN);
        app.open(inF);
        var comp = null;
        for (var i = 1; i <= app.project.numItems; i++) {
            var it = app.project.item(i);
            if (it instanceof CompItem && it.name == CFG.MASTER_COMP) { comp = it; break; }
        }
        if (!comp) {
            // 回退：取图层数最多的顶层合成
            var best = 0;
            for (var j = 1; j <= app.project.numItems; j++) {
                var c = app.project.item(j);
                if (c instanceof CompItem && c.numLayers > best) { best = c.numLayers; comp = c; }
            }
        }
        if (!comp) throw new Error("找不到主合成: " + CFG.MASTER_COMP);
        ln("master comp=" + comp.name + " layers_before=" + comp.numLayers);

        for (var k = 0; k < CFG.AUDIO.length; k++) {
            var a = CFG.AUDIO[k];
            var f = new File(a.path);
            if (!f.exists) throw new Error("找不到音频: " + a.path);
            var io = new ImportOptions(f);
            io.importAs = ImportAsType.FOOTAGE;
            var item = app.project.importFile(io);
            var L = comp.layers.add(item);
            L.name = a.name;
            L.startTime = 0;
            L.inPoint = a.inPoint;
            L.outPoint = a.outPoint;
            try { L.audioEnabled = true; } catch (e) {}
            ln("added " + a.name + " <- " + a.path);
        }
        app.project.save(outF);
        ln("SAVED " + outF.fsName + " layers_after=" + comp.numLayers);
    } catch (e) {
        ln("ERROR " + e + " line=" + (e.line || "?"));
    }
    log.close();
})();
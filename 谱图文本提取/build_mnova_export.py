from pathlib import Path
import json

root = Path(__file__).resolve().parent
template = r'''
var wordExportRoot = __ROOT__;
var wordExportStems = ["01_1H", "02_13C", "03_DEPT135", "04_HSQC", "05_COSY", "06_NOESY", "07_HMBC"];

function wordWriteText(path, text) {
    var file = new File(path);
    if (!file.open(File.WriteOnly)) throw new Error("Cannot write " + path);
    var stream = new TextStream(file);
    stream.codec = "UTF-8";
    stream.write(text);
    stream.flush();
    file.close();
}

function wordPeakRows(spec, peaks) {
    var rows = [];
    for (var i = 0; i < peaks.count; i++) {
        var p = new Peak(peaks.at(i));
        var shifts = [];
        var widths = [];
        for (var d = 1; d <= spec.dimCount; d++) {
            shifts.push(p.delta(d));
            widths.push(p.width(d));
        }
        rows.push({id:p.id, shift_ppm:shifts, width_ppm:widths, intensity:p.intensity,
            annotation:p.annotation, compound_label:p.compoundLabel(spec.solvent),
            type:p.type, kind:p.kind, flags:p.flags, mode:p.mode, mode_options:p.modeOptions});
    }
    return rows;
}

function wordDumpSpectrum(spec, prefix) {
    var info = {name:spec.name, title:spec.title, formatted_title:spec.formattedTitle,
        dimensions:spec.dimCount, experiment_type:spec.experimentType, solvent:spec.solvent,
        original_format:spec.originalFormat, spectrum_count:spec.specCount,
        threshold:spec.threshold, is_real:spec.isReal,
        full_scale:spec.getFullScaleLimits(), axes:[], parameters:{},
        original_peaks:wordPeakRows(spec, spec.peaks()),
        original_integrals:[], original_multiplets:[]};
    var names = spec.paramNames();
    for (var p = 0; p < names.length; p++) info.parameters[names[p]] = spec.getParam(names[p]);
    for (var d = 1; d <= spec.dimCount; d++) {
        var size = spec.count(d);
        var axis = [];
        for (var a = 0; a < size; a++) axis.push(spec.unitsToUnits("pt", "ppm", a, d));
        info.axes.push({dimension:d, nucleus:spec.nucleus(d, false), frequency_MHz:spec.frequency(d),
            points:size, first_ppm:axis[0], last_ppm:axis[size-1],
            axis_file:prefix.split('/').pop() + "_axis_F" + d + ".txt"});
        wordWriteText(prefix + "_axis_F" + d + ".txt", axis.join("\n") + "\n");
    }
    var integrals = new Integrals(spec.integrals());
    info.integral_normalization_factor = integrals.normValue;
    for (var i = 0; i < integrals.count; i++) {
        var integral = new Integral(integrals.at(i));
        var mins = [], maxs = [];
        for (var d = 1; d <= spec.dimCount; d++) { mins.push(integral.rangeMin(d)); maxs.push(integral.rangeMax(d)); }
        info.original_integrals.push({id:integral.id, range_min:mins, range_max:maxs,
            raw_value:integral.integralValue(), normalized_value:integral.integralValue(integrals.normValue),
            calculation_parameters:integral.calculationParams});
    }
    var multiplets = new Multiplets(spec.multiplets());
    for (var i = 0; i < multiplets.count; i++) {
        var m = new Multiplet(multiplets.at(i));
        info.original_multiplets.push({id:m.uuid, name:m.name, shift_ppm:m.delta, category:m.category,
            full_category:m.fullCategory, nH:m.nH, range_min:m.rangeMin, range_max:m.rangeMax,
            j_list:String(m.jList(false)), peak_ids:m.peaks});
    }
    if (spec.dimCount == 1) {
        var real = spec.real("all"), imag = spec.imag("all");
        wordWriteText(prefix + "_real.txt", real.join("\n") + "\n");
        if (imag && imag.length) wordWriteText(prefix + "_imag.txt", imag.join("\n") + "\n");
    } else {
        var realFile = new File(prefix + "_real_matrix.tsv");
        if (!realFile.open(File.WriteOnly)) throw new Error("Cannot write real matrix");
        var realStream = new TextStream(realFile);
        var imagFile = new File(prefix + "_imag_matrix.tsv");
        if (!imagFile.open(File.WriteOnly)) throw new Error("Cannot write imag matrix");
        var imagStream = new TextStream(imagFile);
        for (var r = 0; r < spec.count(1); r++) {
            realStream.write(spec.real(r, "all").join("\t") + "\n");
            imagStream.write(spec.imag(r, "all").join("\t") + "\n");
        }
        realStream.flush(); realFile.close();
        imagStream.flush(); imagFile.close();
    }
    wordWriteText(prefix + "_metadata.json", JSON.stringify(info, null, 2));
    var lim = spec.getFullScaleLimits();
    var region = spec.dimCount == 1 ? new SpectrumRegion(lim.fromX, lim.toX) :
        new SpectrumRegion(lim.fromX, lim.toX, lim.fromY, lim.toY);
    var candidates = new Peaks(spec, region);
    wordWriteText(prefix + "_candidate_peaks.json", JSON.stringify({
        method:"MestReNova Peaks(spectrum, full-scale region)", threshold:spec.threshold,
        region:lim, count:candidates.count, peaks:wordPeakRows(spec, candidates)}, null, 2));
    return {prefix:prefix, dimensions:spec.dimCount, axes:info.axes,
        original_peak_count:info.original_peaks.length, candidate_peak_count:candidates.count,
        original_integral_count:info.original_integrals.length, original_multiplet_count:info.original_multiplets.length};
}

function exportWordData(startIndex, endIndex) {
    if (startIndex === undefined) startIndex = 0;
    if (endIndex === undefined) endIndex = wordExportStems.length;
    var log = [];
    for (var f = startIndex; f < endIndex; f++) {
        var stem = wordExportStems[f];
        try {
            if (!serialization.open(wordExportRoot + "/Word\u5185\u5d4c\u539f\u751f\u6570\u636e\u526f\u672c/" + stem + "_MNOVA-CONTENTS.mnova"))
                throw new Error("MestReNova could not open embedded document");
            var dw = new DocumentWindow(Application.mainWindow.activeWindow());
            var spectrumIndex = 0;
            for (var pageIndex = 0; pageIndex < dw.pageCount(); pageIndex++) {
                var page = new Page(dw.page(pageIndex));
                for (var itemIndex = 0; itemIndex < page.itemCount(); itemIndex++) {
                    var spec = new NMRSpectrum(new PageItem(page.item(itemIndex)));
                    if (!spec.isValid()) continue;
                    var suffix = spectrumIndex === 0 ? "" : "_item" + spectrumIndex;
                    log.push(wordDumpSpectrum(spec, wordExportRoot + "/MestReNova\u6587\u672c\u5bfc\u51fa/" + stem + suffix));
                    spectrumIndex++;
                }
            }
            if (spectrumIndex === 0) throw new Error("No NMR spectrum found");
        } catch (e) { log.push({spectrum:stem, error:String(e)}); print(stem + ": " + e); }
        wordWriteText(wordExportRoot + "/MestReNova\u6587\u672c\u5bfc\u51fa/export_log_"+startIndex+"_"+endIndex+".json", JSON.stringify(log, null, 2));
    }
    print("Word embedded spectra export completed");
}
function exportWordDataProbe() { exportWordData(0, 1); }
function exportWordDataRemaining() { exportWordData(1, 7); }
function wordAutoCandidates(startIndex, endIndex) {
    var logs = [];
    for (var i=startIndex; i<endIndex; i++) {
        var stem=wordExportStems[i];
        try {
            if (!serialization.open(wordExportRoot + "/Word\u5185\u5d4c\u539f\u751f\u6570\u636e\u526f\u672c/" + stem + "_MNOVA-CONTENTS.mnova")) throw new Error("Open failed");
            var spec = new NMRSpectrum(nmr.activeSpectrum());
            var original = wordPeakRows(spec, spec.peaks());
            spec.setPeaks(new Peaks());
            var lim=spec.getFullScaleLimits();
            var region=spec.dimCount==1 ? new SpectrumRegion(lim.fromX,lim.toX) : new SpectrumRegion(lim.fromX,lim.toX,lim.fromY,lim.toY);
            var candidates = new Peaks(spec,region);
            var result={method:"MestReNova Peaks(spectrum, full-scale region) with empty recorded peak list in an unsaved copy", threshold:spec.threshold, region:lim, original_peak_count:original.length, count:candidates.count, peaks:wordPeakRows(spec,candidates)};
            wordWriteText(wordExportRoot+"/MestReNova\u6587\u672c\u5bfc\u51fa/"+stem+"_auto_peaks.json",JSON.stringify(result,null,2));
            logs.push({spectrum:stem,original_count:original.length,auto_count:candidates.count});
            spec.setPeaks(new Peaks());
        } catch(e) {logs.push({spectrum:stem,error:String(e)});}
        wordWriteText(wordExportRoot+"/MestReNova\u6587\u672c\u5bfc\u51fa/auto_log_"+startIndex+"_"+endIndex+".json",JSON.stringify(logs,null,2));
    }
}
function autoWordProbe() {wordAutoCandidates(0,1);}
function autoWordRemaining() {wordAutoCandidates(1,7);}
'''
code = template.replace('__ROOT__', json.dumps(root.as_posix(), ensure_ascii=True))
(root/'mnova_word_export.qs').write_text(code, encoding='ascii')
print(root/'mnova_word_export.qs')

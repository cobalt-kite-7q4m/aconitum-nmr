from pathlib import Path
import json

root=Path(__file__).resolve().parent
out=root/'氢数积分核验'
out.mkdir(exist_ok=True)
regions=[
    ['R01_5.30_overlap',5.225,5.435],['R02_5.13_reference',5.075,5.175],
    ['R03_4.18',4.135,4.24],['R04_4.00_overlap',3.935,4.07],
    ['R05_3.37',3.325,3.445],['R06_2.90',2.85,2.965],
    ['R07_2.76_broad',2.70,2.845],['R08_2.32_2.68_overlap',2.32,2.68],
    ['R09_2.13_2.32_impurity_overlap',2.13,2.32],['R10_2.00_2.13_AcOH_overlap',2.00,2.13],
    ['R11_1.85_2.00_overlap',1.85,2.00],['R12_1.69_1.85_water_overlap',1.69,1.85],
    ['R13_1.50_1.69_overlap',1.50,1.69],['R14_1.30_1.50_overlap',1.30,1.50],
    ['R15_1.20_1.30_oil_overlap',1.20,1.30],['R16_1.06_overlap',0.985,1.135],
    ['R17_0.73_methyl',0.665,0.79]]
(out/'积分区间.json').write_text(json.dumps(regions,ensure_ascii=False,indent=2),encoding='utf-8')
code=r'''
var integralRoot=__ROOT__;
var requestedRegions=__REGIONS__;
function nativeWrite(path,text){
    var file=new File(path);if(!file.open(File.WriteOnly))throw new Error("Could not write output");
    var stream=new TextStream(file);stream.codec="UTF-8";stream.write(text);stream.flush();file.close();
}
function integrateWordProtons(){
    var input=integralRoot+"/Word\u5185\u5d4c\u539f\u751f\u6570\u636e\u526f\u672c/01_1H_MNOVA-CONTENTS.mnova";
    if(!serialization.open(input))throw new Error("Could not open Word embedded 1H");
    var spec=new NMRSpectrum(nmr.activeSpectrum());
    var originalNormalization=spec.integrals().normValue;
    var list=new Integrals();var rows=[];
    for(var i=0;i<requestedRegions.length;i++){
        var region=requestedRegions[i];
        var integral=new Integral(spec,new SpectrumRegion(region[1],region[2]),false);
        rows.push({id:region[0],low_ppm:region[1],high_ppm:region[2],
                   raw_native_integral:integral.integralValue(),method:integral.calculationParams});
        list.append(integral);
    }
    var unit=rows[1].raw_native_integral;
    list.normValue=unit;
    for(var i=0;i<list.count;i++){
        var integral=new Integral(list.at(i));
        rows[i].normalized_to_terminal_CH2_H1=integral.integralValue(unit);
    }
    spec.setIntegrals(list);
    var result={input_origin:"Word embedded 1H native object",reference_region:rows[1],
        original_normalization_factor:originalNormalization,normalization_factor:unit,
        acquisition_pulse_sequence:spec.getParam("Pulse Sequence"),relaxation_delay:spec.getParam("Relaxation Delay"),
        acquisition_time:spec.getParam("Acquisition Time"),rows:rows};
    var dest=integralRoot+"/\u6c22\u6570\u79ef\u5206\u6838\u9a8c/";
    nativeWrite(dest+"MestReNova_integrals.json",JSON.stringify(result,null,2));
    serialization.save(dest+"1H_integrated_review.mnova","mnova");
}
'''
code=code.replace('__ROOT__',json.dumps(root.as_posix(),ensure_ascii=True)).replace('__REGIONS__',json.dumps(regions))
(out/'native_integrals.qs').write_text(code,encoding='ascii')
print(out/'native_integrals.qs')

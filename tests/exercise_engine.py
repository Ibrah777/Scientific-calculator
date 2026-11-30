"""Execute deterministic sample variants for every exercise family."""
import json
import subprocess
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"docs"))
import engine

vectors=json.loads(subprocess.check_output(["node","tests/exercise.test.js","--vectors"],cwd=root,text=True))
for q in vectors:
    cmd=q["command"]
    result=json.loads(engine.calculate_json(cmd,"commande"))
    assert "error" not in result,(q,result)
    ref=engine.parse(result["text"])
    if q["kind"]=="polynome":
        answer=str(ref)
        wrong=str(ref+1)
        good=engine.corriger_exercice(cmd,answer,"1","1","polynome")
        bad=engine.corriger_exercice(cmd,wrong,"1","1","polynome")
        assert good["correct"] and not bad["correct"],q
    else:
        assert ref.is_real and ref.is_finite and not ref.free_symbols,(q,ref)
        if result.get("unit"):
            ref=engine.problem_convert(ref,result["unit"],q["unit"])
        for unit in q["units"]:
            equivalent=engine.problem_convert(ref,q["unit"],unit)
            # Round the sample answer to 12 significant digits, then use a decimal string.
            answer=str(engine.s.Rational(str(engine.s.N(equivalent,12))))
            good=engine.corriger_exercice(cmd,answer,unit,q["unit"],q["kind"])
            assert good["correct"],(q,unit,answer,good)
        wrong=str(engine.s.Rational(str(engine.s.N(ref*2+1 if ref>=0 else ref*2-1,12))))
        bad=engine.corriger_exercice(cmd,wrong,q["unit"],q["unit"],q["kind"])
        assert not bad["correct"],(q,bad)
print(f"{len(vectors)} variantes d'exercices exécutées et corrigées ; unités alternatives vérifiées.")

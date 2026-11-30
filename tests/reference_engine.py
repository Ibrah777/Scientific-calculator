"""Verify the documented reference commands against the actual Python engine."""
import json
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"docs"))
import engine

raw=(root/"docs"/"knowledge-data.js").read_text(encoding="utf-8")
data=json.loads(raw.split("const KnowledgeData=",1)[1].split(";\nif",1)[0])
commands=[]
for symbol,*_ in data["constants"]:commands.append((symbol,f'constante("{symbol}")'))
for name,*_ in data["planets"]:commands.append((name,f'planete("{name}")'))
for symbol in data["elements"]:commands.append((symbol,f'element("{symbol}")'))
for category,title,formula,note,command,source in data["formulas"]:commands.append((title,command))
for title,formula,smiles in data["molecules"]:commands.append((title,f'molecule("{smiles}")'))
failures=[]
for title,command in commands:
    try:
        out=json.loads(engine.calculate_json(command,"commande"))
        if "error" in out:raise AssertionError(out["error"])
        if not isinstance(out.get("text"),str):raise AssertionError("Résultat absent")
    except Exception as error:
        failures.append((title,command,str(error)))
for title,command,error in failures:print(f"ÉCHEC {title}: {command} — {error}")
assert not failures, f"{len(failures)} commandes du référentiel en échec"
assert set(engine.MASSES)==set(data["elementWeights"])
for symbol,value in data["elementWeights"].items():
    assert engine.s.Rational(engine.MASSES[symbol])==engine.s.Rational(value),symbol
print(f"{len(commands)} commandes du référentiel vérifiées ; {len(data['elementWeights'])} masses cohérentes.")

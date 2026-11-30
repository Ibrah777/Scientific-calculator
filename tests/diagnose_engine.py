"""Diagnostic de la suite historique : collecte les échecs sans masquer le statut CI."""
import ast
import inspect
import sys
import textwrap
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"docs"))
import engine

source=textwrap.dedent(inspect.getsource(engine.selftest))
tree=ast.parse(source)
failures=[]

def record(line,excerpt,error):
    failures.append((line,excerpt,str(error)))
    print(f"ÉCHEC ligne {line}: {excerpt} — {type(error).__name__}: {error}",flush=True)

class Collect(ast.NodeTransformer):
    def guard(self,node):
        excerpt=ast.get_source_segment(source,node) or type(node).__name__
        call=ast.Expr(value=ast.Call(func=ast.Name(id="_record",ctx=ast.Load()),args=[ast.Constant(node.lineno),ast.Constant(excerpt[:500]),ast.Name(id="_failure",ctx=ast.Load())],keywords=[]))
        return ast.copy_location(ast.Try(body=[node],handlers=[ast.ExceptHandler(type=ast.Name(id="Exception",ctx=ast.Load()),name="_failure",body=[call])],orelse=[],finalbody=[]),node)
    def visit_Assert(self,node):return self.guard(node)
    def visit_Assign(self,node):return self.guard(node)
    def visit_Expr(self,node):return self.guard(node)

tree=ast.fix_missing_locations(Collect().visit(tree))
scope=dict(vars(engine),_record=record)
exec(compile(tree,"<diagnostic selftest>","exec"),scope)
try:scope["selftest"]()
except Exception as error:record(0,"Fin de la suite",error)
print(f"{len(failures)} échec(s) diagnostiqué(s).",flush=True)
raise SystemExit(1 if failures else 0)

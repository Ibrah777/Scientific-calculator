"""Independent regression cases for the advanced exercise solver."""
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"docs"))
import engine
s=engine.s

class AdvancedTests(unittest.TestCase):
    def run_calc(self,command,mode="commande"):
        out=json.loads(engine.calculate_json(command,mode))
        self.assertNotIn("error",out,(command,out))
        return out
    def reject(self,command,mode="commande"):
        self.assertIn("error",json.loads(engine.calculate_json(command,mode)),command)
    def test_domain(self):
        self.assertEqual(self.run_calc('equation_rationnelle("(x^2-1)/(x-1)","2",x)')["text"],"EmptySet")
        self.assertEqual(self.run_calc('equation_rationnelle("(x^2-1)/(x-1)","3",x)')["text"],"{2}")
        self.assertEqual(self.run_calc('equation_rationnelle("1/(1/x)","0",x)')["text"],"EmptySet")
        self.assertEqual(self.run_calc('equation_rationnelle("x/x","1",x)')["table"]["rows"][0][1],"{0}")
        self.assertEqual(self.run_calc('inequation_rationnelle("(x-1)/(x-1)",">","0",x)')["text"],"Union(Interval.open(-oo, 1), Interval.open(1, oo))")
        self.assertEqual(self.run_calc('inequation_rationnelle("1/x",">","0",x)')["text"],"Interval.open(0, oo)")
    def test_domain_reject(self):
        for command in ['equation_rationnelle("1/0","1",x)','equation_rationnelle("sin(x)","0",x)','equation_rationnelle("x^7","0",x)','equation_rationnelle("x+y","0",x)']:
            with self.subTest(command=command):self.reject(command)
    def test_linear(self):
        self.assertEqual(self.run_calc("systeme_lineaire([x+y-3,x-y-1],[x,y])")["text"],"{(2, 1)}")
        self.assertEqual(self.run_calc("systeme_lineaire([x+y-3,2*x+2*y-6],[x,y])")["table"]["rows"][3][1],"paramétré")
        self.assertEqual(self.run_calc("systeme_lineaire([x-1,x-2],[x])")["text"],"EmptySet")
        self.assertEqual(self.run_calc("systeme_lineaire([x+y-3,x-y-1,2*x-4],[x,y])")["text"],"{(2, 1)}")
        self.reject("systeme_lineaire([x*y-1,x+y-1],[x,y])")
    def test_quadratic(self):
        self.assertEqual(self.run_calc("systeme_quadratique([x^2+y^2-5,x-y-1],[x,y])")["text"],"{(-1, -2), (2, 1)}")
        self.assertEqual(self.run_calc("systeme_quadratique([x^2+y^2+1,x-y],[x,y])")["text"],"EmptySet")
        self.reject("systeme_quadratique([x-y,2*x-2*y],[x,y])")
        self.reject("systeme_quadratique([x^3-y,x-y],[x,y])")
    def test_reaction_mass(self):
        r=self.run_calc('reaction_masses("H2+O2=H2O",[4.032,31.998,0])')
        self.assertEqual(r["text"],"1")
        self.assertEqual(r["table"]["rows"][-1][-1],"3603/100")
        self.reject('reaction_masses("H2+O2=H2O",[1,2])')
        self.reject('reaction_masses("Ag[+]+Cl[-]=AgCl",[1,2,0])')
    def test_multi(self):
        out=self.run_calc("Calcule intensité | puissance | énergie électrique ; tension = 12 V ; resistance = 6 ohm ; durée = 2 min","auto")
        self.assertEqual([r[1] for r in out["table"]["rows"]],["2","24","2880"])
    def test_dilution(self):
        self.assertEqual(self.run_calc("Calcule concentration finale ; concentration initiale = 2 mol/L ; volume initial = 10 mL ; volume final = 100 mL","auto")["text"],"1/5")
        self.reject("Calcule concentration finale ; concentration initiale = 2 mol/L ; volume initial = 100 mL ; volume final = 10 mL","auto")
    def test_physics(self):
        self.assertEqual(self.run_calc("Calcule pression ; force = 100 N ; surface = 2 m^2","auto")["text"],"50")
        self.assertEqual(self.run_calc("Calcule profondeur ; vitesse = 1500 m/s ; durée aller retour = 2 s","auto")["text"],"1500")
        self.assertEqual(self.run_calc("Calcule période en ms ; fréquence = 100 Hz","auto")["text"],"10")
        self.assertEqual(self.run_calc("Calcule énergie potentielle ; masse = 2 kg ; gravité = 10 m/s^2 ; hauteur = 3 m","auto")["text"],"60")
    def test_biology(self):
        self.assertEqual(self.run_calc("Calcule âge isotopique en an ; fraction restante = 25 % ; demi-vie = 5730 an","auto")["text"],"11460")
        self.assertEqual(self.run_calc("Calcule fréquence relative en % ; effectif observé = 20 1 ; effectif total = 80 1","auto")["text"],"25")
        self.reject("Calcule fréquence relative ; effectif observé = 90 1 ; effectif total = 80 1","auto")
    def test_grading(self):
        self.assertTrue(self.run_calc('reponse_numerique(10,1000,"cm","m")')["correct"])
        self.assertFalse(self.run_calc('reponse_numerique(10,9,"m","m")')["correct"])
        self.assertTrue(self.run_calc('corriger_exercice("newton(2,3)","6","N","N")')["correct"])
        self.assertTrue(self.run_calc('corriger_exercice("derivative(x^3,x)","3*x*x","1","1","polynome")')["correct"])
        self.assertFalse(self.run_calc('corriger_exercice("derivative(x^3,x)","2*x","1","1","polynome")')["correct"])
        self.reject('corriger_exercice("derivative(x^3,x)","3*x^3/x","1","1","polynome")')
        self.reject('corriger_exercice("newton(2,3)","6","kg","N")')
if __name__=="__main__":unittest.main(verbosity=2)

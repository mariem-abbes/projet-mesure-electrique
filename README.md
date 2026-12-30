# Chaîne de mesure monophasée et correction du facteur de puissance

Mini-projet du module Systèmes électriques, première année du cycle ingénieur en Informatique Industrielle, ENET'Com Sfax.

> **État du projet :** conception et simulation. La maquette n'a pas été réalisée ; aucune mesure expérimentale n'est fournie.

## Objectifs

- Mesurer U, I, P, |Q|, S et le facteur de puissance d'une charge RL en très basse tension.
- Concevoir la chaîne : diviseur, shunt, MCP6002, Arduino Uno.
- Dimensionner le condensateur de compensation.
- Vérifier la conception par simulation.

## Accès rapides
- **[Rapport complet (PDF)](./rapport_mesure_electrique.pdf)**
- **[Ouvrir le notebook interactif sur Google Colab](https://colab.research.google.com/drive/1lNxxuMfve9-OfwH6ki9ZQ3c40uZFizgn)**
- **[Tester le circuit en direct sur Falstad (CircuitJS)](https://www.falstad.com/circuit/circuitjs.html?ctz=DwYwlgTgBAZgvAIgIwKgFwM6IAwDpsEECsqYIiSeATAVQOx0DM2AHFQGwCcndqIARoiLZUAB0EJhqAG4QhqALaYhAUwC0SFAD4AUFCjBpUAB6IqVACxRL2a5aiaqqeMnaoA7i5Sw5kkVAUAQ2NpCnZcHlJfPAIUAHpdfWBoUwQqFhYHdlt0zPMLZxxUX3MEBL0DABsTMwy7K1zrDMKEf0qcXG8yIqgMXy7ENTxGJHZs9iIiRgsuVk4iN3KklNq8usbGIidYHv6yxIN3GrT7RybMxxaRJcPjxrP77Kv9iuAj1I2t+qhN7Zdrg5vO51M4WUYOJB-Io3IGpMHsCFUKDwrL+f4vJIgY4o0a2FE0FjPKDkVr4QgWXhQMChUmxVB9HrSAAmFFwbDoREh9CQFiInHYhJhGGx4JsyNFzR2rTE0MB70Q+NY4oRNmeMPlCBxkKgRDoCMuUoBrxWkj1iJ1ZqQeqJ-UIBAxBhNupVSud1joUOlUFthAdsNWPy+bt+arlx2DX2ymRDhr9Grd9CREc9RqS8ctZrdSE4Kbj4ctOYtLsJsfV+f1hfYpxzodexjumghSDsjAhBVjvTAFBLaBUiAACn76x92K2qJwxxzrPyiRgu8ge32EAAhIfHUdWbOcKDsGbWbC5zvd1C9xAAQTXqXY2cDdB3Ix+Tw7c+P6CXADk8x97GL8oHc2WHzrHU+KSuiMIAPZQCoAB2PQYKIiC7i0xiMDK0oHEkohQDS-gYCSNAOlhOGIGhvQkkguCLICcQQYCUGwaR9KIQgyFSqh6HaBUxG4fSFG4FQJA3DxTHkay1GvLRujAHE4AQLoQA)**
- **[Consulter la netlist SPICE (`chaine.cir`)](./chaine.cir)**

## Paramètres principaux

| Élément | Valeur |
|---|---|
| Source | 12 V efficaces, 50 Hz |
| Charge | R = 22 Ω, L = 100 mH |
| Condensateur | 47 µF, non polarisé |
| Shunt | 1 Ω |
| Diviseur | 100 kΩ / 10 kΩ |
| Amplificateur de courant | gain −3, référence 2,5 V |
| Acquisition | Te = 500 µs, délai 112 µs (à mesurer), N = 400 |

## Résultats simulés (composants idéaux)

| | U charge | I source | P charge | S | FP |
|---|---|---|---|---|---|
| Sans C | 11,82 V | 0,308 A | 2,09 W | 3,64 VA | 0,57 |
| Avec C | 11,82 V | 0,193 A | 2,09 W | 2,29 VA | 0,91 |

## Contenu
```text
projet-mesure-electrique/
├── arduino/
│   └── mesure_puissance.ino         code Arduino Uno (5 sommes glissantes)
├── chaine.cir                       netlist ngspice
├── rapport_mesure_electrique.pdf    rapport complet (LaTeX)
├── requirements.txt                 dépendance Python (matplotlib)
├── simulation.ipynb                 notebook Google Colab
├── simulation.py                    programme Python autonome
└── README.md
```

## Logiciels nécessaires

- XeLaTeX (par exemple sur Overleaf) pour le rapport.
- Python 3 pour `simulation.py`, sans bibliothèque externe.
- Matplotlib pour les courbes du notebook (déjà présent sur Colab).
- ngspice pour `chaine.cir`.

## Exécution

```bash
# depuis le dossier simulations/
python3 simulation.py
python3 simulation.py --points
ngspice -b chaine.cir

# depuis le dossier rapport/ (deux passes)
xelatex main.tex
xelatex main.tex
```

Notebook : ouvrir `simulation.ipynb` dans Google Colab, puis *Exécution → Tout exécuter*.

La netlist n'a pas encore été testée avec ngspice. Son circuit a été contrôlé par une résolution numérique séparée, ce qui ne vérifie pas la syntaxe ngspice.

## Mise en ligne et liens

1. Créer un dépôt GitHub et y déposer le contenu de ce dossier.
2. Copier l'adresse de la page de `chaine.cir`.
3. Construire le lien Colab en remplaçant les parties entre `< >` :
   `https://colab.research.google.com/github/<utilisateur>/<depot>/blob/<branche>/simulations/simulation.ipynb`
4. Coller les deux adresses dans `\urlCir` et `\urlColab`, au début de `rapport/main.tex`, puis recompiler.
5. Ouvrir les deux liens dans une fenêtre privée pour vérifier que l'enseignant y aura accès (dépôt public, ou accès partagé).

## Limites

Pas de tolérances, de bruit, d'harmoniques ni de défauts de l'amplificateur dans la simulation. La résistance de la bobine réelle doit être mesurée avant de confirmer la valeur du condensateur. Le shunt et le diviseur n'isolent pas : l'adaptateur AC/AC isolé est indispensable.

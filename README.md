# Chaîne de mesure monophasée et correction du facteur de puissance

Mini-projet du module Systèmes électriques, première année du cycle ingénieur en Informatique Industrielle, ENET'Com Sfax.

> **État du projet :** conception et simulation. La maquette n'a pas été réalisée ; aucune mesure expérimentale n'est fournie.

## Objectifs

- Mesurer U, I, P, |Q|, S et le facteur de puissance d'une charge RL en très basse tension.
- Concevoir la chaîne : diviseur, shunt, MCP6002, Arduino Uno.
- Dimensionner le condensateur de compensation.
- Vérifier la conception par simulation.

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

```
projet-mesure-electrique/
├── rapport/
│   └── main.tex           rapport LaTeX
├── simulations/
│   ├── chaine.cir         netlist ngspice
│   ├── simulation.py      programme Python autonome
│   └── simulation.ipynb   notebook Google Colab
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

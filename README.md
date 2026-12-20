# Projet-CAPI — Planning Poker

[![CI](https://github.com/YanniTANG-10/Projet-CAPI/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/YanniTANG-10/Projet-CAPI/actions/workflows/ci.yml)

Application de Planning Poker en mode local.\
Les joueurs se passent le même appareil, votent à tour de rôle et révèlent leurs cartes une fois tous les votes enregistrés.\
L’application permet de sauvegarder une partie, de la reprendre et d’exporter les estimations en JSON.

## Installation et lancement

Prérequis pour le lancement

- Python 3.12 est la version de référence, utilisée par la CI.
- L’interface utilise Tkinter. La commande `python3 -m tkinter` doit ouvrir une petite fenêtre de démonstration. Si Tkinter est absent, installez-le via votre distribution Python.

```sh
git clone https://github.com/YanniTANG-10/Projet-CAPI.git
cd Projet-CAPI
python3 src/gui.py
```

Sous Windows, utilisez `py -3 src/gui.py` pour lancer l’application et `py -3 -m tkinter` pour vérifier Tkinter si votre installation fournit la commande `py`.

## Jouer et reprendre une partie

Choisissez **Unanimité (stricte)** ou **Médiane** dans le menu **Règle de validation**. La règle stricte exige l’unanimité à chaque tour. En mode Médiane, le premier tour de chaque fonctionnalité exige l’unanimité et la médiane s’applique à partir du deuxième tour.

1. Saisissez le nombre de joueurs et un pseudo par ligne. Choisissez une règle et un fichier de backlog JSON, puis cliquez sur **Démarrer la session**.
2. Passez l’appareil au joueur indiqué. Il clique sur **Commencer mon vote** et choisit une carte. Une fois tous les votes enregistrés, cliquez sur **Révéler les votes**.
3. Si l’estimation est validée, passez à la fonctionnalité suivante. En cas de désaccord ou si un joueur choisit la carte **?**, discutez puis relancez le vote. Une carte **Café** jouée par une partie des joueurs entraîne aussi un nouveau tour.
4. Si tous les joueurs choisissent **Café**, enregistrez la partie dans un fichier JSON. Pour continuer, cliquez sur **Reprendre une partie…** dans le menu et ouvrez ce fichier.
5. Après la dernière estimation, choisissez où enregistrer le fichier de résultats.

## Fichiers JSON

Le backlog contient une liste non vide nommée `fonctionnalites`. Chaque élément contient un `id` et un `titre`. Un fichier est disponible dans [`exemples/backlog.json`](exemples/backlog.json).

```json
{
  "fonctionnalites": [
    {"id": "F1", "titre": "Rechercher un livre par titre"}
  ]
}
```

**Export final** ([exemple d’export](exemples/estimations.json)). Le fichier contient la `regle` et les `fonctionnalites` avec leur `difficulte`.

**Sauvegarde Café** ([exemple de sauvegarde](exemples/sauvegarde.json)). Les champs `joueurs`, `regle` et `fonctionnalites` décrivent la session. `estimations` contient les estimations déjà validées dans l’ordre du backlog. `index_courant` et `tour` indiquent la fonctionnalité à reprendre (index à partir de zéro) et le numéro du tour.

## Tests et documentation générée

```sh
python3 -m pip install pytest
python3 -m pytest
```

Sous Windows, vous pouvez remplacer `python3` par `py -3`.

Dans [GitHub Actions](https://github.com/YanniTANG-10/Projet-CAPI/actions/workflows/ci.yml?query=branch%3Amain), ouvrez la dernière exécution réussie sur `main`. Téléchargez `documentation` dans la section **Artifacts**, puis ouvrez `game.html`.

## Fichiers source

- `src/gui.py` contient l’interface Tkinter et permet de jouer.
- `src/game.py` contient les règles, la progression et la lecture et l’écriture des fichiers JSON.
- `src/main.py` permet de charger un backlog et d’afficher la session en ligne de commande.

## Choix et limites
L'architecture de ce projet ainsi que les décisions de conception sont consignées dans des documents ADR

### Choix de conception
**Langage et framework d'interface (ADR-01, accepté)** : nous avons abandonné ASP.NET/ WPF, que l'équipe connaissait mieux, pour choisir Python et Tkinter, afin de mettre en pratique par avance le contenu du cours de Python de ce semestre et de nous familiariser avec son écosystème.
**Règle de pause avec la carte « café » (ADR-02, accepté)** : il est stipulé que la mise en pause de la partie doit recueillir l'accord unanime de tous les joueurs, et non être décidée par un joueur isolé. Si seule une partie des joueurs joue la carte « café », un nouveau tour de vote est organisé conformément aux règles ; ce n'est que lorsque tous les joueurs jouent la carte « café » que la progression en cours est sauvegardée, afin de pouvoir reprendre plus tard à partir de ce point.
### Limites connues
**Coût d'apprentissage technique (ADR-01)** : par rapport à l'adoption directe d'une stack technique déjà maîtrisée par l'équipe, le choix de Python présente le risque de ne pas être suffisamment maîtrisé dès la phase initiale.
**Compromis lié au mécanisme de pause (ADR-02)** : exiger l'accord unanime sur la carte « café » garantit l'équité, mais lorsqu'une partie seulement des joueurs souhaite faire une pause, un tour de vote supplémentaire est nécessaire ; en outre, des pauses trop fréquentes pourraient empêcher d'achever l'estimation dans les délais.
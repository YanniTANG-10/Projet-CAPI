# Projet-CAPI — Planning Poker

Application de Planning Poker en mode local. Les joueurs se passent le même appareil, votent à tour de rôle et révèlent leurs cartes une fois tous les votes enregistrés. La règle stricte exige l’unanimité à chaque tour. La règle médiane exige l’unanimité au premier tour de chaque fonctionnalité et applique la médiane à partir du deuxième.

## Installation et lancement

L’interface utilise Python et Tkinter. La CI utilise Python 3.12. Si Tkinter est absent, installez-le via votre distribution Python avant de lancer l’application.

```sh
git clone https://github.com/YanniTANG-10/Projet-CAPI.git
cd Projet-CAPI
python3 src/gui.py
```

Sous Windows, utilisez `py -3 src/gui.py` si votre installation fournit la commande `py`.

## Jouer et reprendre une partie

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

Le fichier exporté contient la `regle` et les `fonctionnalites` avec leur `difficulte`. La sauvegarde contient les joueurs, la règle, le backlog, la liste des estimations déjà validées dans l’ordre du backlog, l’index courant (à partir de zéro) et le numéro du tour.

## Tests et documentation générée

```sh
python3 -m pip install pytest
python3 -m pytest
```

Sous Windows, vous pouvez remplacer `python3` par `py -3`. GitHub Actions exécute les tests et publie la documentation HTML du moteur dans l’artefact `documentation` du run.

## Fichiers source

- `src/gui.py` contient l’interface Tkinter et permet de jouer.
- `src/game.py` contient les règles, la progression et la lecture et l’écriture des fichiers JSON.
- `src/main.py` permet de charger un backlog et d’afficher la session en ligne de commande.

# ADR-01 : \<choix du langage et de l'organisation du code\>

- **Date** : 13/10/2026  
- **Statut** : accepté  
- **Auteurs** : binôme 1 et binôme 2  
- **Liens** : Le projet global
- Contexte

Nous allons développer une application de Planning Poker dans laquelle les membres de l'équipe votent à tour de rôle sur le même appareil.

## Options envisagées

1. asp.net ou wpf : Un membre de l’équipe a déjà travaillé avec ça et un autre vient de faire un projet avec cette technique/ Cela n’a rien à voir avec les cours de ce semestre.  
2. python Tkinter : On a le cours python ce semestre et on doit le pratiquer. 

## Décision

Étant donné que nous devrons encore apprendre Python par la suite, nous avons choisi Python et Tkinter, en espérant nous familiariser avec Python par avance grâce à ce projet. Le fichier `gui.py` gère l'interface, la réception des votes et l'affichage des résultats, tandis que `game.py` s'occupe des règles de vote, de la progression de la partie ainsi que de la lecture et de l'écriture des fichiers JSON.

## Conséquences

- Positives : Une fois l'interface et les règles séparées, la logique du jeu peut être testée de manière indépendante.  
- **Négatives** (ce que l'on accepte de perdre) : Nous risquons de ne pas parvenir à nous familiariser avec Python.
- Ce qui nous ferait revenir sur cette décision : non

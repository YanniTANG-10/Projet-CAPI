# Rétrospective

## Partie A : rétrospective de sprint (séance 3, une demi-page)

### Faits

| US prévues | US terminées | Points prévus | Points réalisés (vélocité) |
| :---- | :---- | :---- | :---- |
| us-02 us \-03 us-06 us-05 us-07 | us-02 us \-03 us-06 us-05 us-07 | 12 | 12 |

### Start / Stop / Continue

Chacun écrit **seul 1 idée par colonne**, puis mise en commun.

| Start (commencer à faire) | Stop (arrêter de faire) | Continue (continuer à faire) |
| :---- | :---- | :---- |
| Faire les PRs plus petites  | Reporter les tests ou demos  à la fin du sprint. | Garder la communication courte et régulière sur l’avancement et les blocage |

### Actions pour le sprint suivant (2 maximum)

| \# | Action concrète et vérifiable | Comment saura-t-on qu'elle a été faite ? |
| :---- | :---- | :---- |
| 1 | Limiter chaque PR à une US  | Tous les PR de s4 sont sur qu’une issue. |
| 2  | Ajouter le test unitaire avant le code | Chaque PR de s4 inclut les tests qui passent et sont écrits avant le code. |

lien de générer la documentation: https://github.com/YanniTANG-10/Projet-CAPI/actions/runs/50659254057
---

## Partie B : rétrospective de fin de projet (séance 4, 3 questions)

### 1\. Estimation et réalité (3 US)

| US | Estimation (points) | Temps réel passé | Commentaire |
| :---- | :---- | :---- | :---- |
| US-04 | 2 | 1 jour | En réalité, le contenu du développement n'est pas difficile, conformément à ce que nous imaginions ; en revanche, il implique d'écrire une structure de type « règles » ainsi que de faire des choix, et le fait de programmer nous-mêmes sans IA a également rallongé un peu le temps de travail. |
| US-05 | 3 | 10 mins | Gérer le vote à tour de rôle des joueurs, masquer les cartes lors du passage de l'appareil d'un joueur à l'autre, et révéler tous les votes d'un coup une fois que tout le monde a voté. Cette logique est très simple et, pour une IA, très rapide à traiter. |
| US-07 | 3 |  5 heures | Nous avions négligé le travail consistant à rédiger à l'avance les cas de test et le test. La tâche n'est dans l'ensemble pas très difficile, car l'écriture de la logique de décision n'est pas vraiment compliquée. |

Conclusion sur l'estimation en difficulté (2 lignes) : Lors de la prochaine estimation en points, nous prendrons également en compte le travail de vérification nécessaire pour intégrer les fonctionnalités à l'interface et pour valider le parcours complet.

### 2\. Une pratique

Parmi la programmation par paires, les tests écrits avant le code, l'intégration continue et la revue croisée : **laquelle vous a été la plus utile, laquelle vous a le plus gênés ?** Pourquoi, avec un exemple précis de votre projet (3 lignes) :  
Ce qui s'est révélé particulièrement utile, c'est l'intégration continue : après l'ajout des tests de sauvegarde et de chargement, GitHub peut exécuter l'ensemble des tests et générer la documentation dès l'ouverture d'une PR. Nous pouvons ainsi vérifier que ces deux éléments ont bien réussi avant de fusionner, ce qui fait gagner beaucoup de temps et apporte une réelle valeur.  
Lorsque nous écrivons le code nous-mêmes, il nous arrive souvent de ne pas commencer par les tests avant d'écrire le code : cette habitude doit changer.

### 3\. L'IA

- Tâches où elle a fait gagner du temps, et tâches où elle en a fait perdre (d'après AI\_LOG.md) : L'IA est très efficace lorsqu'il s'agit d'écrire le code de règles parfaitement explicites (us-05) ; en revanche, dès que les exigences sont floues, les problèmes apparaissent facilement : il faut alors revenir en arrière, reformuler la demande et reprogrammer, et ce travail de reprise finit par coûter du temps(us-10).   
- Nombre de propositions rejetées ou corrigées : 1  
- Ce que nous ferions différemment : Réduire la tâche confiée à l'IA à une seule fonctionnalité bien délimitée, vérifier immédiatement le résultat une fois la tâche terminée, et consigner dans ailog ce qui a été conservé, modifié ou rejeté, ainsi que les raisons correspondantes.

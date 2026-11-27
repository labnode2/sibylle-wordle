# Mots du Wordle de Sibylle

Les mots de 5 lettres du Wordle de Sibylle, tirés de [Lexique 3.83](http://www.lexique.org) et classés par fréquence pour pouvoir choisir un niveau de difficulté.

## Contenu

- `wordle-fr.json` : les listes de mots.
- `scripts/build.py` : reconstruit `wordle-fr.json` à partir de Lexique 3.83.

## Format de `wordle-fr.json`

- `answers` : les mots qui peuvent être le mot du jour, en tranches de fréquence, de la plus courante à la plus rare. Chaque tranche donne `min` et `max` (occurrences par million de mots, `max` exclu, `null` pour la tranche du haut), `count` et `words`.
- Chaque mot de `words` :
  - `word` : le mot tel que le joueur le tape, en minuscules, sans accents, œ écrit oe ;
  - `spelling` : l'orthographe avec ses accents, pour afficher la solution ;
  - `freq` : occurrences par million de mots ;
  - `kind` : `noun` (nom), `adjective` (adjectif), ou les deux.
- `guesses` : tous les mots acceptés comme essai, réponses comprises, dans l'ordre alphabétique.

| Tranche | Occurrences par million | Mots | Total depuis `50+` |
|---|---|---:|---:|
| `50+` | 50 et plus | 164 | 164 |
| `20-50` | de 20 à 50 | 187 | 351 |
| `10-20` | de 10 à 20 | 166 | 517 |
| `5-10` | de 5 à 10 | 211 | 728 |
| `2-5` | de 2 à 5 | 275 | 1 003 |
| `1-2` | de 1 à 2 | 266 | 1 269 |

Essais acceptés : 4 877 mots.

Un niveau de difficulté prend les tranches de `50+` jusqu'à un seuil. Par exemple :

- facile : `50+` et `20-50`, soit 351 mots, presque un an sans répétition ;
- normal : jusqu'à `5-10`, soit 728 mots, environ deux ans ;
- difficile : toutes les tranches, soit 1 269 mots, environ trois ans et demi.

## Comment les mots ont été choisis

- **Essais acceptés** : toutes les formes de 5 lettres de Lexique (noms, adjectifs, verbes conjugués, pluriels…), une fois les accents retirés.
- **Réponses** : les noms et adjectifs à leur forme de base (le lemme de Lexique) qui apparaissent au moins une fois par million de mots.
- **Fréquence** : la plus haute des deux fréquences de Lexique, celle des sous-titres de films (`freqfilms2`) et celle des livres (`freqlivres`).
- **Retraits à la main** : injures, mots vulgaires ou sexuels, mots sensibles (religion, origines), mots anglais, espagnols et italiens. La plupart sont refusés partout ; quelques-uns restent acceptés comme essai mais ne sont jamais le mot du jour. La liste de ces mots n'est pas dans ce dépôt.

Les anglicismes entrés dans le français (sport, match, steak, toast…) sont gardés.

## Reconstruire le fichier

```bash
python3 scripts/build.py --exclude /chemin/vers/exclusions.json
```

Le script n'utilise que la bibliothèque standard de Python 3.10 ou plus récent. Il télécharge `Lexique383.tsv` (25 Mo) s'il manque. `exclusions.json`, gardé hors du dépôt, associe chaque mot retiré à `"answer"` (jamais le mot du jour, mais accepté comme essai) ou à `"all"` (refusé partout). Sans ce fichier, les mots retirés à la main reviennent dans les listes.

## Pour le jeu

- Le mot d'un jour ne doit pas changer quand la liste change : enregistrer le mot de chaque jour plutôt que de le recalculer à partir de la liste.
- Tirer les réponses dans un ordre mélangé, pour qu'aucun mot ne revienne avant que tous aient servi.
- Le joueur tape sans accents. S'il pouvait taper œ, il faudrait l'écrire oe avant de chercher le mot.

## Licence

Les listes sont adaptées de **Lexique 3.83**, de Boris New, Christophe Pallier et al. (http://www.lexique.org), publié sous licence [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Elles sont partagées sous la même licence. Modifications : formes de 5 lettres seulement, accents retirés, œ et æ écrits oe et ae, réponses choisies selon leur nature et leur fréquence, mots retirés à la main.

Lexique demande à être cité :

- New, B., Pallier, C., Brysbaert, M. et Ferrand, L. (2004). Lexique 2: A New French Lexical Database. *Behavior Research Methods, Instruments, & Computers*, 36(3), 516–524.
- New, B., Pallier, C., Ferrand, L. et Matos, R. (2001). Une base de données lexicales du français contemporain sur internet : LEXIQUE. *L'Année Psychologique*, 101(3), 447–462.
- New, B., Brysbaert, M., Véronis, J. et Pallier, C. (2007). The use of film subtitles to estimate word frequencies. *Applied Psycholinguistics*, 28(4), 661–677.

# Les taux de réussite au baccalauréat reflètent-ils réellement la performance des lycées ?

Application en ligne : https://bac-valeur-ajoutee-lycees.streamlit.app

## Problématique

Un lycée affichant un taux de réussite de 95 % est-il nécessairement plus performant qu'un lycée affichant 85 % ?

## Données

Les données viennent du jeu "Indicateurs de valeur ajoutée des lycées d'enseignement général et technologique" (IVAL) du 
Ministère de l'Éducation nationale, publié sur data.gouv.fr.

- Le fichier contient environ 32 500 lignes, une par lycée et par année, de 2012 à 2025.
- Pour chaque lycée on a trois indicateurs bruts : le taux de réussite au bac, le taux de mentions et le taux d'accès de la 
seconde au bac.
- Pour chacun on a aussi la valeur ajoutée. Elle compare le taux constaté au taux attendu, calculé par le ministère selon le 
profil des élèves accueillis (âge, niveau scolaire à l'entrée au lycée, origine sociale).
- Le taux attendu n'est pas dans le fichier : je l'ai calculé avec taux attendu = taux constaté - valeur ajoutée.
- La valeur ajoutée n'est pas calculée pour les lycées de moins de 40 candidats. Ils ne sont donc pas affichés dans l'application.

## Contenu du dossier

- app.py : le code de l'application Streamlit
- requirements.txt : les bibliothèques nécessaires (streamlit, pandas, plotly)
- ival.csv : les données du ministère
- le thème de couleurs est dans le fichier .streamlit/config.toml à la racine du dépôt

## L'application

Dans la barre de gauche on choisit l'année, le département et l'indicateur (réussite, mentions ou accès de la seconde au bac). 
L'application est organisée en quatre onglets.

1. Les lycées du département : un nuage de points avec le taux brut en abscisse et la valeur ajoutée en ordonnée. Chaque point 
est un lycée. Une ligne en pointillés marque la valeur ajoutée 0, c'est-à-dire un résultat égal à ce qui était attendu.
2. Comparer des lycées : on choisit jusqu'à 5 lycées. Un graphique en barres montre leur valeur ajoutée, un tableau donne le 
taux constaté, le taux attendu et la valeur ajoutée, puis une courbe montre l'évolution de la valeur ajoutée de 2012 à 2025.
3. Comparer les départements : chaque point est la moyenne d'un département de la région, avec son taux brut et sa valeur ajoutée.
4. Limites : ce qu'il faut garder en tête pour ne pas mal interpréter les résultats.

## Analyse

Les exemples ci-dessous portent sur le taux de réussite au bac en 2025.

### Un bon taux brut ne veut pas dire un lycée plus performant

À Paris, 94 lycées ont une valeur ajoutée calculée. Leur taux de réussite moyen est de 97,7 % mais 20 % d'entre eux ont une 
valeur ajoutée négative : ils réussissent moins bien que ce qu'on pouvait attendre de leurs élèves.

L'exemple le plus parlant est la comparaison de deux lycées parisiens :
- l'École alsacienne a 99 % de réussite, mais on attendait 100 % avec ses élèves : sa valeur ajoutée est de -1 point ;
- le lycée Rabelais a 91 % de réussite, mais on attendait seulement 87 % : sa valeur ajoutée est de +4 points.

Le lycée qui a le taux le plus bas est donc celui qui fait le plus progresser ses élèves.

Sur toute la France, 1 616 lycées ont au moins 95 % de réussite en 2025 et 371 d'entre eux ont pourtant une valeur ajoutée 
négative.

### Il faut regarder plusieurs années

La courbe d'évolution montre que la valeur ajoutée varie d'une année à l'autre. Le lycée Rabelais est au-dessus de 0 sur 11
des 14 sessions, alors que l'École alsacienne reste autour de 0. Un lycée régulièrement au-dessus de 0 est plus convaincant 
qu'un lycée qui l'est une seule année.

### Public et privé

À Paris, les lycées privés ont un taux de réussite moyen de 99,4 % contre 95,9 % pour le public. Pourtant leur valeur ajoutée 
moyenne est presque la même : +0,4 point pour le privé contre -0,4 pour le public. L'écart de taux brut vient donc surtout du 
profil des élèves accueillis et pas de l'efficacité des lycées.

### Les territoires

En Île-de-France, Paris a le meilleur taux de réussite moyen (97,7 %) mais une valeur ajoutée moyenne de 0. La Seine-Saint-Denis 
a l'un des taux les plus bas (91,5 %) mais la meilleure valeur ajoutée de la région (+1,2 point). Classer les départements selon 
le taux brut ou selon la valeur ajoutée donne deux résultats presque inverses.

## Conclusion

Non, un lycée à 95 % de réussite n'est pas forcément plus performant qu'un lycée à 85 %. Le taux brut dépend beaucoup des élèves
accueillis : un lycée qui recrute de bons élèves aura un bon taux même s'il n'apporte rien de plus. La valeur ajoutée permet de 
mesurer l'action propre du lycée en comparant son résultat à ce qui était attendu. Pour juger un lycée il faut donc regarder les
deux indicateurs ensemble, et sur plusieurs années.

## Limites

- La valeur ajoutée n'est pas calculée pour les lycées de moins de 40 candidats.
- Les taux sont arrondis à l'unité : un écart de 1 ou 2 points n'est pas significatif.
- Une seule année peut varier beaucoup d'un lycée à l'autre.
- La moyenne d'un département ne tient pas compte de la taille des lycées.
- Ces indicateurs ne mesurent pas tout ce que fait un lycée (options, accompagnement, orientation).

## Règles GoldenViz appliquées

1. Ligne de référence : une ligne à 0 sur le nuage de points, les barres et les courbes montre tout de suite qui fait mieux ou 
moins bien que prévu.
2. Axe qui commence à zéro pour les barres : les barres de valeur ajoutée partent de 0, donc leur longueur est fidèle à la valeur.
3. Couleurs qui ont un sens et restent cohérentes : violet pour une valeur ajoutée positive, rose pour une valeur ajoutée
négative, violet et taupe pour public et privé et les mêmes couleurs dans toute l'application.
4. Étiquetage direct : la valeur est écrite au bout de chaque barre et le nom des départements est écrit à côté de chaque point,
sans avoir besoin de légende.
5. Tri : les barres sont classées de la plus faible à la plus forte valeur ajoutée.
6. Titres informatifs : chaque graphique a un titre qui dit ce qu'il faut en retenir, par exemple "Un bon taux brut ne veut pas 
dire une bonne valeur ajoutée".
7. Peu de graphiques mais pertinents : quatre graphiques seulement, chacun répond à une partie de la problématique.
8. Source et limites indiquées : la source est rappelée dans la barre de gauche et un onglet entier présente les limites.
9. Interactivité utile : les filtres et le survol des points permettent de vérifier chaque lycée sans surcharger les graphiques.

## Source

Ministère de l'Éducation nationale, DEPP, Indicateurs de valeur ajoutée des lycées d'enseignement général et technologique, data.gouv.fr.

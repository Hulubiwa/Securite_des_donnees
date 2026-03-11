Parfait 👍  
Je vais te faire **un guide très simple**, que tu peux **copier-coller directement et envoyer à ta collègue**.  
Le but est qu’elle comprenne **le projet en 2 minutes** et qu’elle sache **quoi dire pendant la présentation**.

---

# Guide simple – Présentation du projet (5 minutes)

## 1. Principe du projet

Le but de ce projet est de créer un **tirage de loto vérifiable**.

Dans un loto classique, on ne peut pas être sûr que les numéros gagnants n’ont pas été manipulés.

Notre idée est donc de créer un système où **tout le monde peut vérifier que le tirage est honnête**.

Pour cela, on utilise :

- un **secret aléatoire**
    
- une **donnée publique imprévisible** (dans notre cas : le prix de l’or à une date donnée)
    
- des **fonctions de hachage cryptographiques**
    

Grâce à cela, on peut prouver que les numéros gagnants **n’ont pas été choisis après coup**.

---

# 2. Étape 1 – Veille du tirage

Dans la première section de l’application, on prépare le tirage.

On entre simplement un **libellé de session**, par exemple :

```
Session février 2026
```

Quand on clique sur **Créer un engagement**, le système :

1. génère un **secret aléatoire D (256 bits)**
    
2. calcule son empreinte :
    

```
R = h(D)
```

3. publie **R**
    

Le secret **D reste caché**.

Cela signifie que l’organisateur **s’engage sur un secret**, mais sans le révéler.

Ainsi, il ne pourra plus changer ce secret plus tard.

---

# 3. Étape 2 – Jour du tirage

Le jour du tirage, on utilise une **donnée publique imprévisible**.

Dans notre version du projet, nous utilisons :

- la **date**
    
- le **prix de l’or**
    

Par exemple :

```
Date : 13 février 2026
Prix de l'or : 2874.35
```

Le système crée alors une valeur appelée **J** :

```
J = "gold_price=2874.35|date=2026-02-13"
```

Ensuite, le programme calcule les numéros gagnants.

Le calcul est :

```
X = h(D XOR h(J))
G = t(X)
```

où :

- **D** = secret généré la veille
    
- **J** = donnée publique
    
- **G** = grille gagnante
    

La fonction **t()** transforme le résultat en **6 numéros entre 1 et 49**.

---

# 4. Étape 3 – Révélation du secret

Après le tirage, le système révèle le secret **D**.

À ce moment-là, tout le monde peut recalculer le tirage.

Les utilisateurs disposent maintenant de :

- **R** (publié la veille)
    
- **D** (secret révélé)
    
- **J** (prix de l’or + date)
    
- **G** (grille gagnante)
    

---

# 5. Étape 4 – Vérification publique

Dans la dernière section, n’importe qui peut vérifier le tirage.

Le système vérifie deux choses :

### 1️⃣ Vérifier l’engagement

```
h(D) == R
```

Cela prouve que le secret révélé est bien celui utilisé au départ.

---

### 2️⃣ Vérifier la grille

Le système recalcul :

```
t(h(D XOR h(J)))
```

et compare avec **G**.

Si c’est identique, alors :

✅ le tirage est valide  
✅ aucune triche n’est possible

---

# 6. Conclusion (à dire à la fin)

Ce système permet de créer un **tirage transparent et vérifiable**.

L’organisateur ne peut pas manipuler les résultats car :

- il s’engage sur un secret **avant le tirage**
    
- le résultat dépend d’une **donnée publique imprévisible**
    
- tout le monde peut **recalculer et vérifier le tirage**
    

Cela garantit que le tirage est **honnête et vérifiable par tous**.

---

# Version ultra courte (si vous manquez de temps)

Si vous devez expliquer **très vite**, vous pouvez dire :

> Nous avons créé un système de tirage de loto vérifiable.  
> La veille, on génère un secret et on publie son empreinte.  
> Le jour du tirage, on utilise une donnée publique imprévisible, ici le prix de l’or.  
> Cette donnée combinée au secret permet de calculer la grille gagnante.  
> Ensuite on révèle le secret, et tout le monde peut vérifier que le tirage n’a pas été manipulé.

---

Si tu veux, je peux aussi te faire :

1️⃣ **une version encore plus simple (30 secondes)**  
2️⃣ **un schéma visuel super clair pour le prof**  
3️⃣ **les 3 questions pièges que le prof pourrait poser** (et les réponses).
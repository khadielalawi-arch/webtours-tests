# Guide : lancer les tests automatiques WebTours

## 1. Ce que fait le projet

Une seule commande lance tout :

1. Si WebTours ne répond pas, le script exécute `startserver.bat` et attend que le site soit prêt.
2. Il exécute les 20 tests Selenium (Chrome par défaut).
3. Il génère le rapport `reports\report.html` (avec une capture d'écran pour chaque échec).
4. Il arrête WebTours, uniquement si c'est lui qui l'a démarré.

Si WebTours tourne déjà, il est utilisé tel quel et n'est pas arrêté.

## 2. Prérequis (à faire une seule fois)

| Outil | Remarque |
|---|---|
| Java 8 | Pour WebTours |
| Strawberry Perl 5.10.1.0 | Pour WebTours |
| Python 3.10 ou plus | Cocher **Add Python to PATH** à l'installation |
| Chrome (ou Edge, Firefox) | Selenium télécharge tout seul le driver adapté |
| Dossier WebTours | `D:\Web Tours 1.0\WebTours` (contient `startserver.bat`) |

Vérification dans un terminal : `python --version`, `java -version`.

## 3. Lancement rapide

1. Dézippez le projet, par exemple dans `D:\webtours-tests`.
2. Double-cliquez sur **`run_tests.bat`**.

La première fois, le script crée l'environnement Python et installe les dépendances (1 à 2 minutes). Ensuite le rapport s'ouvre tout seul à la fin.

Si votre dossier WebTours est ailleurs, ouvrez un terminal dans le projet :

```
set WT_HOME=C:\mon\dossier\WebTours
run_tests.bat
```

## 4. Lancement à la main (terminal)

```
cd D:\webtours-tests
venv\Scripts\activate
pytest                                # tous les tests
pytest -m ft                          # fonctionnels uniquement
pytest -m "et or bt"                  # erreurs + limites
pytest tests\test_signup.py           # un seul module
pytest -k RESVOL_1301                 # un seul test
pytest --browser edge                 # Edge ou firefox
pytest --headless                     # sans fenêtre
pytest --no-autostart                 # WebTours déjà lancé par vous
pytest --wt-home "C:\...\WebTours"    # autre dossier WebTours
pytest --wt-user monuser --wt-pass monpass   # autre compte de connexion
```

Pour démarrer WebTours seul, sans tests : double-cliquez sur `start_webtours.bat`.

## 5. Compte de connexion

Les tests Login, Flights et Itinerary ont besoin d'un compte existant. Par défaut : `jojo` / `bean` (compte de démonstration de WebTours). S'il n'existe pas chez vous, créez un compte à la main sur la page d'inscription, puis lancez avec `--wt-user` et `--wt-pass`.

## 6. Premier lancement : vérifier les sélecteurs

Je n'ai pas pu exécuter les tests sur votre WebTours, donc les noms des champs sont des hypothèses basées sur la structure habituelle de l'application. Au premier lancement :

1. Lancez d'abord `pytest -k "RESVOL_1100 or RESVOL_2100"` (inscription + connexion).
2. Si le message est **`Element introuvable: <nom>`**, ce n'est pas un bug de l'application : ouvrez `wt.py`, dictionnaire `LOC`, et corrigez le sélecteur de `<nom>` (clic droit sur l'élément, **Inspecter**, copier l'attribut `name`). Une seule correction profite à tous les tests.
3. Si le sélecteur reste introuvable, lancez `python inspect_page.py` : il ouvre WebTours, relève les champs réels de l'accueil et de la page d'inscription, et écrit `reports\page_structure.txt`. Envoyez ce fichier pour corriger `LOC` sans deviner.
4. Quand ces 2 tests passent, lancez la suite complète.

## 7. Lire le résultat

| Résultat | Signification |
|---|---|
| **PASSED** | Le comportement correspond à l'attendu |
| **FAILED** avec message `BUG: ...` | Écart avec la spec : bug probable, à reproduire à la main |
| **FAILED** avec `Element introuvable` | Sélecteur à corriger, pas un bug |
| **ERROR** au démarrage | Problème de serveur ou de navigateur (voir dépannage) |

Les tests d'erreur et de limites sont écrits pour échouer si l'application accepte une saisie interdite (par exemple un username de 15 caractères alors que la limite est 14). Un échec sur ces tests est donc un bug à déclarer, pas un problème du test.

## 8. Du test échoué au bug JIRA

1. Reproduisez l'échec à la main dans le navigateur.
2. Dans JIRA, créez un ticket de type **Bug** et liez-le au test Xray (**Create Defect** dans la Test Execution).
3. Remplissez : titre précis, étapes numérotées avec les données, résultat attendu (selon l'epic), résultat obtenu, navigateur, capture du rapport.
4. Dans Xray, mettez le test en FAIL dans votre Test Execution.

## 9. Dépannage

| Message ou symptôme | Cause probable et solution |
|---|---|
| `Dossier WebTours introuvable` | Mauvais chemin : `--wt-home` ou variable `WT_HOME` |
| `WebTours ne répond pas après 90 s` | Java 8 ou Perl absents, port 1080 occupé. Lisez `reports\webtours_server.log`, ou lancez `start_webtours.bat` et ouvrez `http://127.0.0.1:1080/WebTours/index.htm` |
| `python` n'est pas reconnu | Réinstallez Python en cochant **Add to PATH** |
| Chrome ne se lance pas | Essayez `--browser edge` |
| Tous les tests échouent sur la connexion | Compte `jojo/bean` absent : voir section 5 |
| WebTours reste lancé après les tests | Fermez la fenêtre `startserver`, ou relancez avec `--no-autostart` |

## 10. Mettre le projet sur Git

```
git init
git add .
git commit -m "Tests automatiques WebTours"
git branch -M main
git remote add origin https://github.com/VOTRE_COMPTE/webtours-tests.git
git push -u origin main
```

Le fichier `.gitignore` exclut déjà `venv` et `reports`.

## 11. Lancer les tests avec Jenkins

À faire sur la machine où se trouve WebTours (Windows).

1. Installez Jenkins, puis les plugins **Git**, **Pipeline** et **JUnit**.
2. **Nouveau Item**, type **Pipeline**, nom `WebTours-Tests`.
3. Dans **Pipeline**, choisissez **Pipeline script from SCM**, **Git**, l'URL de votre dépôt, la branche `main`, et **Script Path** : `Jenkinsfile`.
4. Vérifiez que Python et Java sont accessibles au compte qui exécute Jenkins (service Windows), et que ce compte peut lire le dossier WebTours.
5. Cliquez sur **Build Now**.

Le `Jenkinsfile` fait : récupération du code, lancement de `run_tests.bat` (qui démarre WebTours, exécute les tests en mode sans fenêtre), puis publication de `results.xml` (onglet **Test Result**) et archivage du rapport HTML.

Un test en échec est un bug trouvé : le build passe en **UNSTABLE** (jaune) et non en erreur. Pour déclencher le build à chaque push, activez **Poll SCM** (`H/5 * * * *`) dans la configuration du job.

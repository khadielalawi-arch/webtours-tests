# Tests automatiques WebTours (Selenium + pytest)

20 tests par module et par type : FT (fonctionnel), ET (erreur), BT (limites), PT (permissions).
Le préfixe `RESVOL_` suit la convention du projet JIRA/Xray ; renommez les numéros si besoin.

**Lancement : double-cliquez sur `run_tests.bat`.** WebTours est démarré automatiquement
(`startserver.bat`), les tests s'exécutent, puis le rapport `reports\report.html` s'ouvre.

Tout le détail (prérequis, options, dépannage, bugs JIRA, Git, Jenkins) est dans **`GUIDE.md`**.

## Contenu

| Fichier | Rôle |
|---|---|
| `run_tests.bat` | Prépare Python, lance les tests, ouvre le rapport |
| `start_webtours.bat` | Démarre WebTours seul |
| `server.py` | Démarrage et arrêt automatiques de WebTours |
| `wt.py` | Actions WebTours et sélecteurs (dictionnaire `LOC`) |
| `conftest.py` | Options, navigateur, capture d'écran des échecs |
| `tests/` | Les tests par module |
| `Jenkinsfile` | Pipeline Jenkins |

## Tests

| Module | Tests |
|---|---|
| Signup | 1100, 1200 (FT) · 1201 à 1204 (ET) · 1300, 1301 (BT) |
| Authentification | 2100, 2200 (FT) · 2300, 2600 (ET) |
| Flights | 3100, 3200 (FT) · 3300, 3400 (ET) · 3500 (BT) |
| Itinerary | 4100, 4200 (FT) |
| Permissions | 5100 (PT) |

## À savoir avant le premier lancement

Les sélecteurs de WebTours n'ont pas pu être validés sur l'application réelle. Si un test échoue
avec `Element introuvable`, corrigez le sélecteur dans `wt.py` (voir `GUIDE.md`, section 6).
Un échec dont le message commence par `BUG:` est un écart avec la spec, à reproduire à la main.

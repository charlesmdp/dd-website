# Mettre BIG en ligne avec Cloudflare Pages et D1

Le dépôt contient le site complet et les 40 articles. Il reste à créer les ressources dans **ton compte Cloudflare**, à relier la base à Pages et à connecter ton domaine après vérification.

## Où coller les commandes ?

Les blocs qui commencent par `git`, `npm` ou `npx` se lancent dans **l’application Terminal de ton ordinateur**. Sur Mac : Cmd + Espace, écrire « Terminal », puis Entrée. Exécuter les commandes dans le dossier `dd-website`, une ligne à la fois.

L’onglet **Console** de Cloudflare D1 accepte uniquement du **SQL**. Y coller `npx wrangler login` provoque donc l’erreur `near "npx": syntax error` : cela ne veut pas dire que la base est cassée.

Si la base existe déjà, **ne pas relancer `d1 create`** : passer directement à l’étape 3 avec son Database ID. Si le projet est déjà ouvert dans Codex, son terminal peut aussi servir ; les commandes partent alors du dossier du projet.

## 1. Récupérer et tester le site

Installer Node.js 22 et Python 3.11 ou plus si nécessaire, puis :

```sh
git clone https://github.com/charlesmdp/dd-website.git
cd dd-website
npm ci
npm run dev
```

Ouvrir `http://localhost:8788`. Cette prévisualisation utilise uniquement une base locale. Arrêter avec Ctrl+C.

## 2. Créer D1 dans l’Union européenne

Dans Cloudflare, ouvrir **Storage & databases → D1 SQL Database → Create database**.

- Nom : `big-digital-downloads-content`.
- Dans **Data location**, choisir **Specify jurisdiction → European Union**.
- Copier le **Database ID** obtenu.

La juridiction se choisit à la création et ne peut pas être ajoutée ensuite à une base existante. Si la base a été créée sans juridiction UE, on peut continuer avec elle ; pour passer à une juridiction UE plus tard, il faudra créer une nouvelle base, y importer le contenu puis changer le binding Pages. Elle concerne l’exécution et le stockage de **cette base de contenu** ; elle ne garantit pas que tout le site, le CDN, les journaux ou les données de l’app Shopify restent dans l’UE. C’est pour cela que la bannière du site dit que BIG est créé dans l’UE et porte attention aux données, sans promettre un hébergement intégralement européen. [Documentation Cloudflare sur la localisation D1](https://developers.cloudflare.com/d1/configuration/data-location/).

Alternative dans le Terminal de ton ordinateur, uniquement si la base n’existe pas encore :

```sh
npx wrangler login
npx wrangler d1 create big-digital-downloads-content --jurisdiction=eu
```

## 3. Importer les 40 articles

Dans le **Terminal de ton ordinateur**, depuis le dossier du dépôt (pas dans la console D1 du navigateur) :

```sh
npx wrangler login
npm run db:configure -- REMPLACER_PAR_LE_DATABASE_ID
npm run db:remote
```

La première commande ouvre la connexion Cloudflare. La deuxième crée `wrangler.production.jsonc`, un fichier local ignoré par Git. La troisième applique les migrations manquantes : structure de la base, import initial, puis améliorations éditoriales versionnées. Relancer cette commande n’importe pas les articles une seconde fois.

**Vérifier le compte connecté.** `npx wrangler whoami` doit afficher le même compte que celui qui contient ta base dans le tableau de bord. Une connexion déjà enregistrée peut appartenir à un autre compte : dans ce cas, refaire `npx wrangler login` avec le bon compte. Une erreur « database could not be found » peut venir de cette différence de compte, même si le Database ID est correct. Il ne faut pas recréer la base pour corriger cette erreur.

**Ne pas modifier les migrations déjà appliquées.** Les mises à jour d’articles se font ensuite avec le script ci-dessous ou D1 Studio. Une évolution du schéma se fait dans une nouvelle migration numérotée. [Documentation sur les migrations](https://developers.cloudflare.com/d1/reference/migrations/).

## 4. Relier GitHub à Cloudflare Pages

Dans **Workers & Pages**, créer un projet **Pages** avec l’intégration Git, puis sélectionner `charlesmdp/dd-website`.

| Réglage | Valeur |
|---|---|
| Branche de production | `main` |
| Framework preset | `None` |
| Root directory | Racine du dépôt, laisser vide |
| Build command | `npm run build` |
| Build output directory | `dist` |
| Variable de build `NODE_VERSION` | `22.22.3` |
| Variable de build `PYTHON_VERSION` | `3.13.3` |
| Date de compatibilité des Functions | `2026-09-22` |

Le build installe sa dépendance Python dans un environnement isolé, génère le site et le Worker Pages. Cloudflare installe les dépendances npm à partir du dépôt. Aucun secret Cloudflare ne doit être placé dans les variables de build pour cette intégration Git. [Intégration GitHub](https://developers.cloudflare.com/pages/configuration/git-integration/github-integration/) · [Environnement de build](https://developers.cloudflare.com/pages/configuration/build-image/).

Dans le projet Pages : **Settings → Bindings → Add → D1 database**.

- Nom de la variable : **`DB`**, exactement en majuscules.
- Base : **`big-digital-downloads-content`**.
- Environnement : **Production**.
- Enregistrer, puis relancer le déploiement.

Un déploiement créé **avant** l’ajout du binding ne reçoit pas la connexion à D1 rétroactivement. Si `/api/health` indique encore `not_bound` alors que `DB` apparaît dans les réglages, ouvrir **Deployments**, puis relancer le déploiement de production avec **Retry deployment**. Un nouveau commit sur `main` déclenche aussi un nouveau déploiement si l’intégration GitHub est active.

Pour Preview, utiliser une seconde base de test si tu souhaites tester D1 sur les branches. Sans binding, la version statique initiale reste consultable ; `/api/health` signale alors `not_bound`. Avec un binding cassé ou une base sans tables, le journal répond en erreur temporaire 503, sans masquer le problème avec des articles périmés. [Bindings Pages](https://developers.cloudflare.com/pages/functions/bindings/).

La configuration Pages est gérée dans le tableau de bord. Ne renomme pas `wrangler.production.jsonc` en `wrangler.jsonc` : ce fichier sert aux opérations D1, pas à remplacer les réglages Pages.

## 5. Vérifier avant de connecter le domaine

Sur l’adresse `*.pages.dev` créée par Cloudflare :

1. Ouvrir `/api/health` : attendre `ok: true`, `database: ready` et `publishedArticles: 40`.
2. Ouvrir `/blog`, un article, puis son équivalent avec `.md` à la fin de l’adresse.
3. Vérifier la homepage, le menu mobile, un comparatif, la page de filigrane PDF et une adresse inexistante.
4. Ouvrir `/sitemap.xml` : les articles publiés doivent y figurer.
5. Vérifier que les nouvelles modifications D1 apparaissent sans reconstruire le site.

Les domaines de prévisualisation portent automatiquement `X-Robots-Tag: noindex, nofollow` et une balise meta robots identique. La référence canonique du site reste **`https://www.bigdigitaldownload.com`**.

Lorsque cette version est validée, ajouter **`www.bigdigitaldownload.com`** dans **Pages → Custom domains**, puis suivre les instructions DNS affichées par Cloudflare. Configurer la redirection de `bigdigitaldownload.com` vers `www.bigdigitaldownload.com` si nécessaire. Le site existant reste en place tant que tu n’as pas changé le raccordement du domaine. [Domaines personnalisés Pages](https://developers.cloudflare.com/pages/configuration/custom-domains/).

Enfin, connecter Google Search Console au domaine et envoyer `https://www.bigdigitaldownload.com/sitemap.xml`. Les URL d’articles existantes ont été conservées ; les futurs changements de slug demandent une redirection.

## Écrire ou modifier un article

D1 contient les tables `posts`, `categories`, `post_sources` et `redirects`. Les images restent dans `public/assets/` pour profiter de la distribution des fichiers statiques.

La méthode recommandée est le script d’édition : il met à jour ensemble le HTML, le Markdown, le sommaire, la durée de lecture et les sources.

1. Copier `content/article-example.json` dans un nouveau fichier JSON.
2. Remplir le titre, la description, la catégorie, le contenu `body_html` et les sources.
3. Conserver le même `slug` pour modifier un article existant.
4. Choisir `draft` ou `published`. Une image nouvelle doit être ajoutée sous `public/assets/` et livrée via GitHub avant de publier son article.

Tester dans la base locale :

```sh
npm run content:save -- content/mon-article.json
npm run preview
```

Enregistrer dans la base Cloudflare configurée :

```sh
npm run content:save -- content/mon-article.json --remote
```

Un brouillon n’apparaît ni dans le journal ni dans le sitemap ni dans les documents IA ; son adresse retourne 404. Le script accepte des paragraphes, titres, listes, liens HTTPS, tableaux et mise en forme courante. Le site n’expose aucune route d’édition publique. Les personnes autorisées à modifier D1 doivent être des membres de confiance de ton équipe.

Il est aussi possible de modifier une ligne dans **D1 Studio**. Pour une modification du contenu, il faut alors synchroniser `body_html`, `body_markdown` et `toc_json` ; le script évite cet oubli. Les changements de titre, description ou statut sont immédiats.

Pour une ancienne adresse de blog, ajouter une ligne dans `redirects`, avec `source_path`, `target_path` et `status_code: 301`. Préserver une cible interne au site et éviter les boucles.

## Sauvegarde et maintenance

Avant une modification importante :

```sh
npx wrangler d1 export DB --remote --config wrangler.production.jsonc --output content-backup.sql
```

Conserver cette sauvegarde hors du dépôt public. Les mises à jour GitHub déploient le code et les images ; elles ne remettent pas la base à zéro. Les nouvelles migrations D1 sont appliquées explicitement avec `npm run db:remote`.

Le journal utilise un rendu HTML côté serveur, avec métadonnées et données structurées. Les images utilisent le chargement différé lorsque pertinent. Les assets échappent au Worker ; les pages du journal et leur sitemap sont servis à partir de D1. Les capacités originales de la homepage et leurs animations sont conservées, ce qui garde un code plus volumineux qu’une réécriture complète.

## Ce qui reste à confirmer côté entreprise

- Le délai réel de conservation après désinstallation : les textes juridiques d’origine contiennent des délais divergents. Leur mise en page a été refaite, sans inventer de nouvel engagement.
- Search Console : les 40 articles ont été repris, mais aucune sélection par trafic réel n’a pu être faite sans cette connexion.
- Pendora : les sources publiques ne prouvent ni des limites d’upload « minuscules », ni une copie, ni un futur passage payant. Le site présente les limites non publiées, les captures authentiques et le témoignage daté relatif à Pumper avec son contexte.


## État des pages éditoriales et des outils

- 106 pages indexables, dont 40 articles aux adresses historiques, 26 outils gratuits et 9 pages commerciales par type de produit.
- La migration `0003_editorial_refresh.sql` enrichit les articles existants sans créer de doublons ni modifier leur statut de publication.
- Sommaire repliable dans le corps de l’article, illustrations WebP et dix guides approfondis.
- Note et nombre d’avis centralisés dans `content/product.json` → `reviews`. Revoir cette valeur sur la fiche Shopify avant de l’actualiser.
- Le Worker sert directement les URL sans slash. Les variantes avec slash redirigent en 301 vers la canonical, sans boucle Pages.
- Le HTML de la homepage conserve une seule arborescence responsive et un seul H1. Les styles et illustrations vectorielles d’origine sont mis en cache séparément.
- Le domaine principal reçoit `index, follow, max-image-preview:large`. Les erreurs restent en noindex. Tout autre hôte reçoit `noindex, nofollow`.

### Déploiement manuel de secours

Si la liaison GitHub est déconnectée, corriger l’intégration ou utiliser Wrangler avec les droits Pages appropriés, depuis le dossier du dépôt :

```sh
npm run build
npm run check
npx wrangler pages deploy dist --project-name dd-website --branch main
```

Vérifier le compte Cloudflare avant de publier. Importer les mises à jour D1 avec `npm run db:remote` après avoir sauvegardé la base et déployé les nouvelles images. Le projet Pages et le binding `DB` restent gérés dans le tableau de bord.

## Mise à jour de décembre 2026 : 7 nouveaux guides (migration 0004)

Les 7 guides de décembre 2026 sont dans `content/blog-v5/` et dans la migration `migrations/0004_new_guides.sql`.

- **Dès le déploiement**, ils sont en ligne : tant que la base D1 ne les contient pas, le Worker sert leur version statique, les liste dans le journal et dans le sitemap.
- **Pour pouvoir les modifier dans D1 Studio ou avec le script d’édition**, appliquer la migration depuis le dossier du dépôt, après une sauvegarde :

```sh
npx wrangler d1 export DB --remote --config wrangler.production.jsonc --output content-backup.sql
npm run db:remote
```

La migration n’insère que des articles absents (`INSERT OR IGNORE`) : elle ne modifie aucun article existant. Une fois l’article présent dans D1, c’est D1 qui décide (brouillon, publication, contenu). Pour retirer l’un de ces guides, le passer en `draft` plutôt que de supprimer sa ligne : sans ligne dans D1, la version statique réapparaît.

**Attention à la liaison GitHub.** Le tableau de bord Cloudflare indiquait que le projet `dd-website` était déconnecté de GitHub. Reconnecter le dépôt (Settings → Build → Git repository) avant de compter sur la publication automatique de `main`.

## Mise à jour de l’article sur les cours (migration 0005)

`migrations/0005_course_article_refresh.sql` met à jour l’article « Sell Course Files on Shopify Without a Full Course Platform » pour mentionner le nouvel espace élève. Elle s’applique avec la même commande que la 0004 :

```sh
npm run db:remote
```

Tant qu’elle n’est pas appliquée, l’ancienne version de cet article reste en ligne (elle existe déjà dans D1). Si tu as modifié cet article dans D1 Studio, relis la migration avant de l’appliquer : elle remplace son texte.

## Mise à jour des offres dans les articles (migration 0006)

`migrations/0006_plan_facts_refresh.sql` aligne les articles déjà présents dans D1 sur la nouvelle version de l’app : offre Free (2 Go, 500 Mo de bande passante par mois, 10 commandes par mois, 1 cours et 10 nouveaux élèves par mois, 30 actions IA), API REST et webhooks sur toutes les offres, chat en direct sur les offres payantes.

- Dans les anciens articles, elle remplace seulement les phrases exactes devenues fausses. Une phrase déjà modifiée dans D1 Studio n’est pas touchée.
- Les 7 guides de décembre 2026 (migration 0004) sont réécrits en entier avec leur version à jour. Si tu en as modifié un dans D1 Studio, relis la migration avant de l’appliquer.

## Mise à jour du 19 décembre 2026 : 11 nouveaux guides (migration 0007)

`migrations/0007_gift_and_ai_guides.sql` ajoute 11 guides : livres pour enfants personnalisés, livres personnalisés, livre sur mesure, vidéos d’anniversaire (idées et vidéo personnalisée), cadeaux personnalisés, et générateurs IA de livres, vidéos, chansons, BD et livres audio.

- Comme pour la 0004, ils sont en ligne dès le déploiement grâce à leur version statique.
- La migration n’insère que des articles absents (`INSERT OR IGNORE`).

Les migrations s’appliquent dans l’ordre, en une seule commande, après une sauvegarde :

```sh
npx wrangler d1 export DB --remote --config wrangler.production.jsonc --output content-backup.sql
npm run db:remote
```

## Réécriture d'articles du journal (migration 0008 et suivantes)

Les articles réécrits sont dans `content/blog-rewrites/<slug>.json` (même adresse, nouveau texte, FAQ et sources). Le site statique les affiche dès le déploiement. Comme ces articles existent déjà dans D1, c'est la base qui s'affiche en ligne : il faut appliquer la migration pour publier la nouvelle version.

- `migrations/0008_game_keys_guide_rewrite.sql` remplace l'article « How to Sell Game Keys and Gift Cards on Shopify » : titre, description, texte, sommaire et sources.
- Si tu as modifié cet article dans D1 Studio, relis la migration avant de l'appliquer : elle remplace son texte.
- `migrations/0009_journal_rewrites_software_templates_pdf.sql` et `migrations/0010_journal_rewrites_round_two.sql` font de même pour les 39 autres articles du journal d'origine (9 puis 30). Les 40 articles d'origine sont ainsi tous réécrits.
- Pour préparer la migration d'un autre article réécrit, après `npm run build` : `.venv/bin/python scripts/prepare_post_update.py --full 00XX_nom <slug>`.

```sh
npm run db:remote
```

## Site en plusieurs langues

Les pages principales existent en français, espagnol, allemand, portugais (Brésil), italien et japonais, sous `/fr`, `/es`, `/de`, `/pt`, `/it` et `/ja`, avec des adresses traduites (par exemple `/fr/vendre-des-ebooks-sur-shopify`). La liste des pages et leurs adresses sont dans `content/i18n/config.json`, les traductions dans `content/i18n/<langue>/*.json`.

- Une page n'est publiée dans une langue que si tout son texte est traduit : aucune page à moitié en anglais n'est mise en ligne.
- Quand tu modifies un texte anglais, sa traduction ne correspond plus et la page sort de cette langue jusqu'à ce que la nouvelle phrase soit traduite. Après `npm run build`, `.venv/bin/python scripts/build_i18n.py todo` liste les phrases à traduire dans `content/i18n/_todo/<langue>/`, et `.venv/bin/python scripts/build_i18n.py check fr` vérifie une langue.
- Chaque page porte des balises `hreflang` vers ses autres langues, et un menu de langue dans l'en-tête et le pied de page.

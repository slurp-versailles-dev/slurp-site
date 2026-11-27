/* ==========================================================================
   SLURP — La carte (d'après Menu-V2.pdf)
   Pour modifier un plat : changez simplement le texte entre guillemets.
   prix : un nombre ("14") → affiché « 14 € ». Pour les vins : "7 € / 31 €".
   tags possibles : "végétarien", "vegan", "sans gluten", "maison"
   ========================================================================== */

window.SLURP_CARTE = [
  {
    id: "brunch",
    titre: "Brunch",
    note: "De 10h à 14h, tous les jours d'ouverture.",
    groupes: [
      {
        titre: "Le coin salé",
        plats: [
          { nom: "Toast Burratissima", desc: "Pain au levain à l'ail, pesto de petits pois, burratina, oignons caramélisés, menthe, jeunes pousses de petits pois, graines de courge torréfiées, huile aux herbes, fleurs comestibles.", prix: "14", tags: ["végétarien"] },
          { nom: "Gaufre des Mer'veilles", desc: "Gaufre moelleuse, saumon fumé ou œuf au plat, cream cheese citron, aneth et concombre, caviar végétal, zeste de citron, feuille d'algue nori.", prix: "14" },
          { nom: "Pancakes Cocoricain", desc: "3 pancakes moelleux, 3 tranches de bacon marinées à la sauce barbecue maison, œuf au plat, sirop d'érable, herbes aromatiques, fleurs comestibles.", prix: "12" },
          { nom: "Dahl en velouté", desc: "Lentilles corail, lait de coco, beurre de cacahuète, tomates, carotte, épices, citron, cacahuète, persil.", prix: "10", tags: ["vegan", "sans gluten"] },
        ],
      },
      {
        titre: "Le coin sucré",
        plats: [
          { nom: "Pancakes Choco Latinho", desc: "3 pancakes moelleux, banane, sauce chocolat maison, praliné noisette maison, noisettes torréfiées.", prix: "9" },
          { nom: "Gaufre Spécu'love", desc: "Gaufre moelleuse, compotée de fruits rouges, sauce spéculoos, crumble spéculoos, chantilly, framboises.", prix: "9" },
          { nom: "Muesli comme à la maison", desc: "Yaourt grec, granola maison (flocons d'avoine sans gluten, compote de pomme, sirop d'érable, cannelle), chocolat au lait, fruits frais, sirop d'érable.", prix: "8", tags: ["sans gluten"] },
          { nom: "La Pomme perdue", desc: "Brioche perdue toastée, pommes cuites caramélisées, caramel beurre salé, chantilly, sarrasin torréfié.", prix: "12" },
          { nom: "Pudding Chia'o Bella", desc: "Graines de chia, lait de coco, sirop d'érable et vanille. Topping : compotée de fruits rouges maison, yaourt coco, framboises.", prix: "6", tags: ["vegan", "sans gluten"] },
        ],
      },
      {
        titre: "Les suppléments",
        plats: [
          { nom: "+ Œuf au plat", prix: "1,5" },
          { nom: "+ Bacon", prix: "2,5" },
          { nom: "+ Saumon fumé", prix: "3,5" },
        ],
      },
    ],
  },
  {
    id: "coffee",
    titre: "Coffee shop",
    compact: true,
    note: "Jusqu'à 17h du mardi au samedi, 15h le dimanche. Lait de vache ou d'avoine inclus, tous nos lattes existent en glacé.",
    groupes: [
      {
        titre: "Les cafés",
        plats: [
          { nom: "Espresso / allongé", prix: "2,5" },
          { nom: "Double espresso", prix: "3,5" },
          { nom: "Americano", prix: "3,5" },
          { nom: "Noisette", prix: "3" },
          { nom: "Filtre", prix: "4" },
          { nom: "Cappuccino", prix: "4" },
          { nom: "Flat white", prix: "4,5" },
          { nom: "Latte", prix: "5" },
          { nom: "Mocha", desc: "noir, lait ou blanc", prix: "5,5" },
          { nom: "V60", desc: "extraction douce", prix: "6" },
        ],
      },
      {
        titre: "Les sans café",
        plats: [
          { nom: "Thés & infusions", desc: "La Route du Thé", prix: "4,5" },
          { nom: "Chaï latte", prix: "5,5" },
          { nom: "Matcha latte", prix: "5,5" },
          { nom: "Peanut latte", prix: "5" },
          { nom: "Sesame latte", prix: "5" },
          { nom: "Chocolat chaud", desc: "noir, lait ou blanc", prix: "5" },
          { nom: "Babyccino", prix: "2" },
        ],
        note: "Extras : lait de coco, sirop (noisette, caramel, vanille) ou shot espresso 0,5 €, crème fouettée 1 €.",
      },
      {
        titre: "Frais & softs",
        plats: [
          { nom: "Citronnade maison", prix: "4" },
          { nom: "Thé glacé maison", prix: "4" },
          { nom: "Jus maison", desc: "pomme, carotte, gingembre", prix: "5" },
          { nom: "Shot de gingembre", prix: "3,5" },
          { nom: "Limonade ou cola bio", prix: "5" },
          { nom: "Ginger beer bio", prix: "5,5" },
          { nom: "Kombucha framboise bio", prix: "7" },
          { nom: "Eau plate ou pétillante 1 L", prix: "4,5" },
        ],
      },
      {
        titre: "Les douceurs sucrées",
        plats: [
          { nom: "Cookie maison", desc: "choco blanc-matcha ou double choco", prix: "3,5" },
          { nom: "Cinnamon roll", prix: "3,5" },
          { nom: "Carrot cake", prix: "4,5" },
          { nom: "Cake citron & pavot", prix: "4,5" },
          { nom: "Marbré choco vanille", prix: "5" },
          { nom: "Brownie vegan", prix: "5" },
        ],
      },
    ],
  },
  {
    id: "tapas",
    titre: "Bar & tapas",
    note: "De 18h30 à 22h, du mardi au samedi.",
    groupes: [
      {
        titre: "Tapas à partager",
        plats: [
          { nom: "Planche Slurp", desc: "Rosette, noix de jambon sec, lomo, comté fruité 9/14 mois, ossau-iraty, brie de Nangis, houmous de betterave maison, tapenade noire maison, tranches fines de pomme. Servie avec du pain.", prix: "24" },
          { nom: "Foccacina", desc: "Foccacia maison, tapenade noire, oignons caramélisés, ossau-iraty, noix de jambon sec ou œuf au plat, persil, ciboulette.", prix: "9" },
          { nom: "Brioche'n Roll", desc: "Brioche toastée au beurre, effiloché de pleurotes marinées, carottes râpées, comté et sauce barbecue maison, persil, ciboulette.", prix: "13" },
          { nom: "Camembert rôti", desc: "Camembert de Normandie 150 g, sirop d'érable, thym, romarin, tranches fines de pomme. Servi avec pain et foccacia.", prix: "8" },
          { nom: "Trio de dips", desc: "Pesto de petits pois maison, houmous de betterave maison, cream cheese citron, aneth et concombre. Servi avec pain et foccacia.", prix: "11" },
        ],
      },
      {
        titre: "La touche sucrée",
        plats: [
          { nom: "Trio de mini desserts", desc: "Mini panna cotta framboise vegan, mini cookie double chocolat, mini brownie vegan.", prix: "7" },
          { nom: "Crumble", desc: "Pommes caramélisées, crumble de spéculoos maison, chantilly maison.", prix: "6" },
          { nom: "Tiramisu", desc: "Pancakes, sirop de café, chantilly maison, cacao en poudre.", prix: "6" },
        ],
      },
      {
        titre: "Bières",
        note: "Brasserie Volcelest, Le Perray-en-Yvelines. Bio, 33 cl.",
        alerte: "Pour des raisons liées à notre licence, toute boisson alcoolisée doit être accompagnée d'un plat de notre carte brunch ou tapas.",
        plats: [
          { nom: "Cerf aux Abois", desc: "Blonde.", prix: "6" },
          { nom: "Brâme du Cerf", desc: "IPA.", prix: "7" },
          { nom: "Soif d'Évasion", desc: "Triple.", prix: "7" },
          { nom: "Soleil Noir", desc: "Stout coco.", prix: "7,5" },
        ],
      },
    ],
  },
  {
    id: "vins",
    titre: "Vins naturels",
    note: "Prix au verre / à la bouteille. La cave : demandez conseil sur plus de 50 références, uniquement disponibles en bouteille.",
    alerte: "Pour des raisons liées à notre licence, toute boisson alcoolisée doit être accompagnée d'un plat de notre carte brunch ou tapas.",
    groupes: [
      {
        titre: "Vins blancs",
        plats: [
          { nom: "Haydi 2025", desc: "Domaine Louis Speitel, Alsace. Riesling.", prix: "7 € / 31 €" },
          { nom: "Mérune 2025", desc: "Domaine Les Cortis, Savoie. Chardonnay, altesse.", prix: "8 € / 36 €" },
          { nom: "Chenin Tradition 2025", desc: "Domaine Brazilier, Vendômois (Loire). Chenin blanc.", prix: "6,5 € / 30 €" },
          { nom: "Oscar Blanc 2024", desc: "Domaine de la Dourbie, Languedoc. Terret.", prix: "5 € / 21 €" },
          { nom: "Solelh 2024", desc: "Domaine Entras, Côtes de Gascogne. Gros manseng, petit manseng.", prix: "7 € / 30 €" },
        ],
      },
      {
        titre: "Vins rouges",
        plats: [
          { nom: "Picrochole 2023", desc: "Ariane et Co / Goût à Goutte, Loire. Pineau d'Aunis.", prix: "8 € / 36 €" },
          { nom: "Les Dômes 2024", desc: "Chemin de l'Arkose, Auvergne. Gamay d'Auvergne.", prix: "7 € / 30 €" },
          { nom: "Entre Nous 2025", desc: "La Ferme des Arnaud, Côtes du Rhône Sud. Grenache, syrah.", prix: "5,5 € / 23 €" },
          { nom: "Millésime 2009", desc: "Domaine Castel Vieilh La Salle, Bordeaux. Merlot, cabernet sauvignon, cabernet franc.", prix: "8 € / 36 €" },
          { nom: "Pic-Saint-Loup Drya 2024", desc: "Domaine Inebriati, Languedoc-Roussillon. Syrah, cinsault, grenache.", prix: "8 € / 36 €" },
        ],
      },
      {
        titre: "Pétillant",
        plats: [
          { nom: "Métis 2022-2024", desc: "Domaine Cinq Peyres, Gaillac. Gamay, loin de l'œil.", prix: "7,5 € / 34 €" },
        ],
      },
      {
        titre: "Rosé",
        plats: [
          { nom: "Jajatoès Rosé 2022", desc: "Domaine du Petit Oratoire, Rhône Sud. Grenache, viognier, cinsault.", prix: "6 € / 25 €" },
        ],
      },
      {
        titre: "Macération",
        plats: [
          { nom: "La Dame Orange 2025", desc: "Domaine Brazilier, Loire. Pinot blanc.", prix: "7 € / 30 €" },
        ],
      },
    ],
  },
];

/* ==========================================================================
   SLURP — Réglages du site
   Modifiez ce fichier pour changer les horaires, les contacts ou le mode
   de réservation. Pas besoin de toucher au reste du code.
   ========================================================================== */

window.SLURP_CONFIG = {
  /* PREMIER JOUR D'OUVERTURE (AAAA-MM-JJ) : avant cette date, le site indique que
     Slurp est fermé et annonce la date et l'heure d'ouverture (prise dans les horaires
     ci-dessous). Le message disparaît tout seul ce jour-là. Mettez "" pour l'enlever. */
  premiereOuverture: "2026-12-06",

  contact: {
    adresse: "31 rue Royale",
    ville: "78000 Versailles",
    quartier: "Quartier Saint-Louis",
    telephones: ["01 80 90 28 66"],
    email: "slurp.versailles@gmail.com",
    instagram: "slurp_versailles",
    // Lien Google Maps (itinéraire) et carte intégrée
    mapsLien: "https://www.google.com/maps/search/?api=1&query=31+rue+Royale+78000+Versailles",
    mapsEmbed: "https://maps.google.com/maps?q=31%20rue%20Royale%2C%2078000%20Versailles&z=16&output=embed",
  },

  /* Horaires d'ouverture (0 = dimanche … 6 = samedi). null = fermé. */
  horaires: {
    0: { ouverture: "09:30", fermeture: "15:00" }, // dimanche
    1: null,                                         // lundi : fermé
    2: { ouverture: "08:30", fermeture: "23:00" },
    3: { ouverture: "08:30", fermeture: "23:00" },
    4: { ouverture: "08:30", fermeture: "23:00" },
    5: { ouverture: "08:30", fermeture: "23:00" },
    6: { ouverture: "09:30", fermeture: "23:00" }, // samedi
  },

  /* Jours particuliers (AAAA-MM-JJ) : remplacent les horaires habituels ce jour-là.
     Une fermeture après minuit s'écrit telle quelle ("01:00"). null = fermé.
     Annoncés dans la liste des horaires 14 jours avant, puis retirés tout seuls. */
  horairesSpeciaux: {
    "2026-12-31": { ouverture: "08:30", fermeture: "01:00" }, // Réveillon
  },

  /* Services réservables et créneaux proposés selon le jour.
     Brunch : 10h–14h tous les jours d'ouverture · Bar & tapas : 18h30–22h du mardi au samedi. */
  services: {
    brunch: {
      label: "Brunch",
      sousTitre: "Café, assiettes de saison et douceurs maison",
      creneaux: {
        0: ["10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30"],
        2: ["10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30"],
        3: ["10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30"],
        4: ["10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30"],
        5: ["10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30"],
        6: ["10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30"],
      },
    },
    soir: {
      label: "Le soir",
      sousTitre: "Vins naturels et tapas à partager",
      creneaux: {
        2: ["18:30", "19:00", "19:30", "20:00", "20:30", "21:00", "21:30"],
        3: ["18:30", "19:00", "19:30", "20:00", "20:30", "21:00", "21:30"],
        4: ["18:30", "19:00", "19:30", "20:00", "20:30", "21:00", "21:30"],
        5: ["18:30", "19:00", "19:30", "20:00", "20:30", "21:00", "21:30"],
        6: ["18:30", "19:00", "19:30", "20:00", "20:30", "21:00", "21:30"],
      },
    },
  },

  reservation: {
    /* OUVERTURE DES RÉSERVATIONS : avant cette date (AAAA-MM-JJ), le formulaire est
       remplacé par un message « Réservations bientôt ouvertes » avec le téléphone.
       Le formulaire réapparaît tout seul ce jour-là. Mettez "" pour l'afficher tout de suite. */
    ouvertureLe: "2026-12-03",

    joursOuverts: 30,        // jusqu'à combien de jours à l'avance on peut réserver
    couvertsMax: 6,          // au-delà : on invite à appeler (groupes / privatisation)
    delaiMinutes: 60,        // on ne peut pas réserver un créneau qui commence dans moins de X minutes

    /* ZENCHEF : identifiant restaurant, c'est la valeur de data-restaurant dans le
       code du widget Zenchef (rpid_…). Tant qu'il est renseigné, le bouton de
       réservation ouvre le module Zenchef avec les disponibilités en temps réel.
       Videz-le ("") pour revenir aux demandes de réservation par e-mail. */
    zenchefRid: "rpid_39W1JW80",
    zenchefCouleur: "925737",  // couleur du module Zenchef intégré (code couleur sans #)

    /* Si zenchefRid est vide, la demande est envoyée par e-mail :
       - "mailto"    : ouvre la messagerie du client avec la demande pré-remplie
       - "formspree" : envoie la demande directement par e-mail via Formspree (renseigner formspreeId) */
    modeSecours: "mailto",
    formspreeId: "",
  },
};

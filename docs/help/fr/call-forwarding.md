---
summary: Envoyez à l’assistant les appels que vous manquez, avec un code par situation, quel que soit votre opérateur mobile.
topic: channels
order: 50
keywords: renvoi d'appel, transfert d'appel, renvoi, téléphone, appels, appels manqués, occupé, sans réponse, injoignable, opérateur, orange, sfr, bouygues, free, tim, vodafone, windtre, iliad, verizon, t-mobile, at&t, états-unis, usa, code gsm, **61, **67, **62, ##002#, *71, *73, ##004#
related: channels, inbox
status: needs_review
---
# Renvoi d’appel

Votre personnel répond toujours en premier. Les appels qu’il manque, ou qui arrivent quand la ligne est occupée ou le téléphone éteint, sont transmis à l’assistant : il répond, prend les réservations et vous envoie un résumé de l’appel.

## L’activer

Il vous faut d’abord le numéro de l’assistant : connectez le canal **Téléphone** dans **Assistant → [Canaux](cabinet:assistant/channels)**. La page affiche ensuite les codes avec votre numéro déjà rempli.

Prenez le téléphone avec la carte SIM dont vos clients appellent le numéro, composez chaque code, puis appuyez sur Appeler :

| Quand | Code |
| --- | --- |
| Vous ne répondez pas | `**61*numéro#` |
| La ligne est occupée | `**67*numéro#` |
| Le téléphone est éteint ou hors réseau | `**62*numéro#` |
| Désactiver tous les renvois | `##002#` |

Après chaque code, attendez la confirmation de l’opérateur à l’écran. Vérifiez ensuite : appelez votre numéro depuis un autre téléphone et ne répondez pas ; l’assistant doit décrocher.

## Selon l’opérateur

- **TIM**, **Vodafone**, **WindTre** et **Iliad**, comme la plupart des opérateurs mobiles, acceptent ces codes GSM standard.
- Si un code ne fonctionne pas, l’opérateur active peut-être le renvoi dans son application ou via son service client.

## Aux États-Unis

Les opérateurs américains utilisent d’autres codes : pour un établissement aux États-Unis, la page présente donc d’abord **Verizon**, **T-Mobile** et **AT&T** ; ouvrez le vôtre et composez ses codes un par un. Tout autre opérateur reçoit les codes standard sous **Autres opérateurs**. Pour un numéro d’assistant +1 212-555-0123, la page affiche :

| Opérateur | Codes |
| --- | --- |
| Verizon | `*712125550123` (sans réponse ou occupé : un seul code pour les deux), `*73` (désactiver) |
| T-Mobile | `**61*12125550123#`, `**67*12125550123#`, `**62*12125550123#`, `##004#` (désactiver ; rétablit la messagerie vocale) |
| AT&T | `**61*2125550123#`, `**67*2125550123#`, `**62*2125550123#`, `##002#` |
| Autres opérateurs | `**61*12125550123#`, `**67*12125550123#`, `**62*12125550123#`, `##002#` |

- Aucun de ces codes n’est encore confirmé auprès de l’opérateur, et la page le précise : si un code ne fonctionne pas, renseignez-vous auprès de votre opérateur.
- Verizon renvoie l’appel une fois que votre téléphone a sonné 3 à 6 fois, et n’a pas de code pour un téléphone éteint ou hors réseau : ces appels arrivent toujours sur la messagerie vocale.
- Chez T-Mobile, votre messagerie vocale est elle-même le renvoi en cas de non-réponse : le code « sans réponse » la remplace donc. Pour que le téléphone sonne plus longtemps d’abord, ajoutez `**25` ou `**30` (secondes) avant le dernier `#` du code « sans réponse ».
- Sur iPhone, si les appels sans réponse arrivent encore sur la messagerie, désactivez la Messagerie vocale en direct (Live Voicemail) dans les réglages de Téléphone.
- La page n’affiche jamais de code qui renvoie tous les appels (le `*72` de Verizon, les codes `*21*`) : votre personnel continue de répondre en premier.

## Bon à savoir

- Les lignes fixes et les standards téléphoniques (PBX) règlent le renvoi dans leurs propres paramètres ; renseignez-vous auprès de la personne qui les gère.
- Si vous déconnectez le canal Téléphone, composez aussi `##002#` (chez Verizon `*73`, chez T-Mobile `##004#`), sinon les appelants entendront que le numéro n’est pas disponible.
- **Paramètres → [Appels](cabinet:settings/calls)** permet d’écrire aux appelants qui n’ont pas pu vous joindre : sur WhatsApp, et par SMS là où il peut être envoyé (la page indique quand ce n’est pas possible).

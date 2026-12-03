---
summary: Connecter le numéro de votre établissement via la plateforme WhatsApp Business, et ce que signifie la règle des 24 heures.
topic: channels
order: 20
keywords: whatsapp, meta, business platform, plateforme whatsapp business, cloud api, phone number id, identifiant du numéro, business account, compte whatsapp business, modèle, template, 24 heures, waba
related: channels, instagram-messenger, inbox
status: needs_review
---
# WhatsApp

WhatsApp fonctionne via la plateforme WhatsApp Business de Meta. Le numéro que vous connectez est utilisé par l’assistant ; il ne peut pas rester en même temps dans l’application WhatsApp habituelle sur un téléphone.

## Connecter

1. Dans **WhatsApp Manager**, enregistrez le numéro de votre établissement sur la plateforme WhatsApp Business (Cloud API). Meta vérifie l’entreprise, ce qui peut prendre quelques jours.
2. Ajoutez notre portefeuille d’entreprise comme partenaire de votre compte WhatsApp Business (**Paramètres de l’entreprise → Comptes WhatsApp → Partenaires**). Demandez-nous l’identifiant du portefeuille dans **Aide et support**.
3. Dans WhatsApp Manager, ouvrez **Configuration de l’API** et copiez l’**identifiant du numéro de téléphone** et l’**identifiant du compte WhatsApp Business**.
4. Dans votre espace, ouvrez **Assistant → [Canaux](cabinet:assistant/channels)**, appuyez sur **Connecter** sur la carte WhatsApp et collez les deux.

Nous le faisons volontiers avec vous lors d’un appel : écrivez-nous dans **Aide et support**.

## La règle des 24 heures

WhatsApp ne permet à une entreprise d’écrire librement que dans les 24 heures qui suivent le dernier message du client. Au-delà, seuls des modèles approuvés par Meta peuvent être envoyés. Pour que les réponses du personnel fonctionnent après 24 heures :

1. Créez dans WhatsApp Manager un modèle avec une variable `{{1}}` (par exemple « Réponse de notre équipe : {{1}} ») et attendez son approbation.
2. Sur la carte WhatsApp, indiquez son nom et sa langue sous **Réponses après 24 heures**.

L’assistant lui-même répond toujours dans les 24 heures, puisqu’il répond immédiatement.

## Garder WhatsApp connecté

Lorsque vous connectez votre numéro avec **Continuer avec Facebook**, Meta donne à l’assistant un accès à ce numéro pendant 60 jours. Nous renouvelons cet accès pour vous environ deux semaines avant son expiration : en général, vous n’avez rien à faire.

Si Meta ne le renouvelle pas, nous vous indiquons la date de fin : sur vos appareils où les notifications sont activées, à l’adresse e-mail avec laquelle vous vous connectez et via les contacts de notification de votre équipe. Reconnectez le numéro avant cette date dans **Assistant → [Canaux](cabinet:assistant/channels) → WhatsApp → Mettre à jour → Continuer avec Facebook**. Si l’accès a déjà pris fin, la carte WhatsApp l’indique et propose **Reconnecter** : tant que vous ne l’avez pas fait, les clients qui écrivent sur WhatsApp ne reçoivent pas de réponse.

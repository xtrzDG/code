---
summary: Connectez votre propre bot Telegram en deux minutes avec un jeton de @BotFather.
topic: channels
order: 10
keywords: telegram, bot, botfather, jeton, token, clé, newbot, nom d'utilisateur, username, connecter telegram
related: channels, inbox
status: needs_review
---
# Telegram

Vos clients écrivent à votre propre bot Telegram, avec le nom et la photo de votre établissement, et l’assistant y répond.

## Connecter

1. Ouvrez **@BotFather** dans Telegram et envoyez `/newbot`.
2. Choisissez un nom (celui de votre établissement) et un nom d’utilisateur qui se termine par `bot`, par exemple `trattoria_marco_bot`.
3. BotFather envoie une clé (jeton) qui ressemble à `123456789:AAH…`. Copiez-la.
4. Dans votre espace, ouvrez **Assistant → [Canaux](cabinet:assistant/channels)**, cliquez sur **Connecter** sur la carte Telegram et collez la clé.

C’est tout : écrivez à votre bot depuis votre propre téléphone, et l’assistant vous répond.

## Bon à savoir

- Gardez la clé secrète : quiconque la possède contrôle le bot. Votre espace la conserve chiffrée et ne l’affiche plus jamais.
- Pour changer la photo ou la description du bot, utilisez `/setuserpic` et `/setdescription` dans @BotFather.
- Si vous envoyez `/revoke` à @BotFather, l’ancienne clé cesse de fonctionner : saisissez la nouvelle avec **Mettre à jour les informations**.
- Les réponses du personnel depuis la [boîte de réception](inbox) parviennent au client dans le même chat Telegram.

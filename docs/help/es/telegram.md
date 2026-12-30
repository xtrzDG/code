---
summary: Conecta tu propio bot de Telegram en dos minutos con una clave (token) de @BotFather.
topic: channels
order: 10
keywords: telegram, bot, botfather, token, clave, newbot, nombre de usuario, username, conectar telegram
related: channels, inbox
status: needs_review
---
# Telegram

Tus clientes le escriben a tu propio bot de Telegram, con el nombre y la foto de tu negocio, y ahí les responde el asistente.

## Conectar

1. Abre **@BotFather** en Telegram y envía `/newbot`.
2. Elige un nombre (el de tu negocio) y un nombre de usuario que termine en `bot`, por ejemplo `trattoria_marco_bot`.
3. BotFather te envía una clave (token) parecida a `123456789:AAH…`. Cópiala.
4. En el panel abre **Asistente → [Canales](cabinet:assistant/channels)**, selecciona **Conectar** en la tarjeta de Telegram y pega la clave.

Listo: escríbele a tu bot desde tu propio teléfono y el asistente te responde.

## Bueno saberlo

- Mantén la clave en secreto: quien la tenga controla el bot. El panel la guarda cifrada y no vuelve a mostrarla.
- Para cambiar la foto o la descripción del bot, usa `/setuserpic` y `/setdescription` en @BotFather.
- Si envías `/revoke` a @BotFather, la clave anterior deja de funcionar: ingresa la nueva con **Actualizar datos**.
- Las respuestas del personal desde la [Bandeja de entrada](inbox) le llegan al cliente en el mismo chat de Telegram.

---
summary: Envía al asistente las llamadas que no contestas, con un código para cada caso, con cualquier operador de celular.
topic: channels
order: 50
keywords: desvío de llamadas, desvío, reenvío de llamadas, desviar llamadas, teléfono, llamadas, llamadas perdidas, ocupado, sin respuesta, no disponible, operador, compañía telefónica, tim, vodafone, windtre, iliad, verizon, t-mobile, at&t, estados unidos, eeuu, usa, código gsm, **61, **67, **62, ##002#, *71, *73, ##004#
related: channels, inbox
status: needs_review
---
# Desvío de llamadas

Tu personal sigue contestando primero. Las llamadas que no contesta, o que llegan mientras la línea está ocupada o el teléfono está apagado, pasan al asistente: contesta, toma reservas y te envía un resumen de la llamada.

## Activarlo

Primero necesitas el número del asistente: conecta el canal **Teléfono** en **Asistente → [Canales](cabinet:assistant/channels)**. Después, la página muestra los códigos con tu número ya incluido.

Toma el teléfono con la SIM del número al que llaman tus clientes, marca cada código y presiona la tecla de llamar:

| Cuándo | Código |
| --- | --- |
| No contestas | `**61*number#` |
| La línea está ocupada | `**67*number#` |
| El teléfono está apagado o sin cobertura | `**62*number#` |
| Desactivar todos los desvíos | `##002#` |

Después de cada código, espera la confirmación del operador en la pantalla. Luego haz una prueba: llama a tu número desde otro teléfono y no contestes; debe contestar el asistente.

## Por operador

- **TIM**, **Vodafone**, **WindTre** e **Iliad**, como la mayoría de los operadores de celular, aceptan estos códigos GSM estándar.
- Si un código no funciona, el operador puede activar el desvío desde su app o a través de su atención al cliente.

## En Estados Unidos

Los operadores de Estados Unidos usan códigos distintos, así que para un negocio en Estados Unidos la página muestra primero **Verizon**, **T-Mobile** y **AT&T**: abre el tuyo y marca sus códigos uno por uno. Para cualquier otro operador están los códigos estándar en **Otros operadores**. Para el número del asistente +1 212-555-0123, la página muestra:

| Operador | Códigos |
| --- | --- |
| Verizon | `*712125550123` (sin respuesta u ocupado: un solo código para ambos), `*73` (desactivar) |
| T-Mobile | `**61*12125550123#`, `**67*12125550123#`, `**62*12125550123#`, `##004#` (desactivar; vuelve a activar el buzón de voz) |
| AT&T | `**61*2125550123#`, `**67*2125550123#`, `**62*2125550123#`, `##002#` |
| Otros operadores | `**61*12125550123#`, `**67*12125550123#`, `**62*12125550123#`, `##002#` |

- Ninguno de estos códigos está confirmado todavía con el operador, y la página lo indica: si un código falla, pregunta a tu operador.
- Verizon desvía después de que tu teléfono suena de 3 a 6 veces, y no tiene código para un teléfono apagado o sin cobertura: esas llamadas siguen yendo al buzón de voz.
- En T-Mobile, tu buzón de voz ya es el desvío por falta de respuesta, así que el código de sin respuesta lo reemplaza. Para que el teléfono suene más tiempo antes, pon `**25` o `**30` (segundos) antes del último `#` del código de sin respuesta.
- En un iPhone, si las llamadas sin contestar siguen yendo al buzón de voz, desactiva el Buzón de voz en vivo (Live Voicemail) en la configuración de Teléfono.
- La página nunca muestra un código que desvíe todas las llamadas (el `*72` de Verizon, los códigos `*21*`): tu personal sigue contestando primero.

## Bueno saberlo

- Las líneas fijas y las centralitas (PBX) configuran el desvío en sus propios ajustes; pregunta a quien se encarga de ellas.
- Si desconectas el canal Teléfono, marca también `##002#` (en Verizon `*73`, en T-Mobile `##004#`); de lo contrario, quien llame escuchará que el número no está disponible.
- En **Configuración → [Llamadas](cabinet:settings/calls)** puedes escribir a quienes llamaron y no lograron hablar con nadie: por WhatsApp y, donde se pueda enviar, por SMS (la página indica cuándo no se puede).

import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")
OWNER_CHAT_ID = int(os.getenv("OWNER_CHAT_ID"))

CABANAS = {
    "paseo": {
        "nombre": "Cabaña Paseo de la Luna",
        "precio": "$2,001.90 MXN por noche",
        "capacidad": "Hasta 6 personas",
        "detalle": (
            "Dos habitaciones: una con dos camas matrimoniales "
            "y otra con cama Queen Size.\n"
            "Smart TV, cocina pequeña equipada, vista al bosque, "
            "asador exterior y chimenea.\n"
            "Un baño con agua caliente.\n"
            "No incluye toallas."
        )
    },
    "gabriel": {
        "nombre": "Cabaña San Gabriel",
        "precio": "$3,914.00 MXN por noche",
        "capacidad": "Hasta 4 personas",
        "detalle": (
            "Cama Queen Size y sofá cama para dos personas.\n"
            "Jacuzzi con agua caliente e hidromasaje, Smart TV "
            "de 55 pulgadas, cocina equipada, terraza con asador, "
            "dos toallas, comedor en terraza y Wi-Fi Starlink."
        )
    },
    "reno": {
        "nombre": "Cabaña El Reno",
        "precio": "$1,873.00 MXN por noche",
        "capacidad": "Hasta 2 personas",
        "detalle": (
            "Cama King Size, Smart TV, cocina pequeña equipada, "
            "vista al bosque, asador exterior, chimenea, "
            "una carga de leña y jacuzzi con agua caliente.\n"
            "Incluye dos toallas y Wi-Fi."
        )
    },
    "giuseppe": {
        "nombre": "Cabaña San Giuseppe",
        "precio": "$1,873.00 MXN por noche",
        "capacidad": "Hasta 2 personas",
        "detalle": (
            "Cama Queen Size, televisión de 55 pulgadas con "
            "Netflix, Amazon Prime y Disney Plus.\n"
            "Cocina equipada, jacuzzi privado, chimenea interior, "
            "asador exterior y vista al bosque.\n"
            "Incluye dos toallas de cuerpo y una de manos."
        )
    },
    "ambar": {
        "nombre": "Cabaña Ámbar",
        "precio": "$4,296.00 MXN por noche",
        "capacidad": "Hasta 12 personas",
        "detalle": (
            "Tres habitaciones con diferentes configuraciones "
            "de camas matrimoniales, literas, cama Queen Size "
            "y sofá cama.\n"
            "Televisión con SKY, cocina equipada, vista al bosque, "
            "terraza, asador, chimenea y dos baños con agua caliente.\n"
            "No incluye toallas."
        )
    }
}


def menu_principal():
    botones = [
        [InlineKeyboardButton("🏡 Conocer las cabañas", callback_data="cabanas")],
        [InlineKeyboardButton("💰 Consultar precios", callback_data="precios")],
        [InlineKeyboardButton("📅 Solicitar reservación", callback_data="reservar")],
        [InlineKeyboardButton("📍 Ubicación y contacto", callback_data="contacto")]
    ]
    return InlineKeyboardMarkup(botones)


async def inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌲 ¡Bienvenido a Cabañas Mazamitla!\n\n"
        "Disfruta de una estancia rodeada de naturaleza "
        "en el Bosque La Llorona.\n\n"
        "¿Qué te gustaría consultar?",
        reply_markup=menu_principal()
    )


async def mostrar_cabanas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    botones = [
        [InlineKeyboardButton(c["nombre"], callback_data=clave)]
        for clave, c in CABANAS.items()
    ]
    await update.message.reply_text(
        "Selecciona la cabaña que deseas conocer:",
        reply_markup=InlineKeyboardMarkup(botones)
    )

async def mostrar_cabanas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    botones = [
        [InlineKeyboardButton(c["nombre"], callback_data=clave)]
        for clave, c in CABANAS.items()
    ]
    await update.message.reply_text(
        "Selecciona la cabaña que deseas conocer:",
        reply_markup=InlineKeyboardMarkup(botones)
    )

async def manejar_botones(update: Update, context: ContextTypes.DEFAULT_TYPE):
    consulta = update.callback_query
    await consulta.answer()
    clave = consulta.data

    if clave == "cabanas":
        botones = [
            [InlineKeyboardButton(c["nombre"], callback_data=k)]
            for k, c in CABANAS.items()
        ]
        await consulta.message.reply_text(
            "Selecciona una cabaña:",
            reply_markup=InlineKeyboardMarkup(botones)
        )
        return

    if clave == "precios":
        texto = "TARIFAS BASE POR NOCHE\n\n"
        for c in CABANAS.values():
            texto += f'{c["nombre"]}: ${c["precio"]} MXN\n'
        texto += "\nLas tarifas pueden variar según las fechas y la temporada."
        await consulta.message.reply_text(texto)
        return

    if clave == "reservar":
        botones = [
            [InlineKeyboardButton(c["nombre"], callback_data=f"reserva_{k}")]
            for k, c in CABANAS.items()
        ]
        await consulta.message.reply_text(
            "¿Qué cabaña deseas reservar?",
            reply_markup=InlineKeyboardMarkup(botones)
        )
        return

    if clave.startswith("reserva_"):
        nombre = clave.replace("reserva_", "", 1)
        if nombre in CABANAS:
            context.user_data["reserva"] = {
                "cabana": CABANAS[nombre]["nombre"],
                "paso": "entrada"
            }
            await consulta.message.reply_text(
                f"Has seleccionado {CABANAS[nombre]['nombre']}.\n\n"
                "¿Qué fecha deseas para tu llegada?"
            )
        return

    
    if clave.startswith("aceptar_reserva_") or clave.startswith("rechazar_reserva_"):
        print("ENTRO AL BLOQUE DE NOTIFICACION AL CLIENTE")

        accion, chat_cliente = clave.rsplit("_", 1)

        try:
            if accion == "aceptar_reserva":
                mensaje_cliente = (
                    "¡Buenas noticias! Tu solicitud de reservación ha sido aceptada. "
                    "¡Gracias por elegir Cabañas Mazamitla!"
                )
                estado = "\n\n✅ RESERVACIÓN ACEPTADA"
                teclado = None
            else:
                mensaje_cliente = (
                    "Lo sentimos, esas fechas no están libres.\n\n"
                    "Puedes iniciar una nueva solicitud con otras fechas."
                )
                estado = "\n\n❌ RESERVACIÓN RECHAZADA"

                teclado = InlineKeyboardMarkup([
                    [InlineKeyboardButton(
                        "Iniciar una nueva solicitud",
                        callback_data="reservar"
                    )]
                ])

            await context.bot.send_message(
                chat_id=int(chat_cliente),
                text=mensaje_cliente,
                reply_markup=teclado
            )

            await consulta.edit_message_text(
                consulta.message.text + estado
            )

            print(f"Mensaje enviado al cliente: {chat_cliente}")

        except Exception as error:
            print(f"ERROR AL NOTIFICAR AL CLIENTE: {error}")
            await consulta.message.reply_text(
                "No se pudo enviar el mensaje al cliente. Revisa el error en CMD."
            )

        return

    if clave == "contacto":
        await consulta.message.reply_text(
            "📍 UBICACIÓN Y CONTACTO\n\n"
            "Nuestras cabañas se encuentran en el Bosque La Llorona, "
            "dentro del fraccionamiento privado Paso del Ciervo.\n\n"
            "Aproximadamente a 13 minutos del centro de Mazamitla.\n\n"
            "📲 WhatsApp para informes y reservaciones:\n"
            "https://wa.me/523331732237"
        )
        return

    if clave in CABANAS:
        c = CABANAS[clave]
        texto = (
            f"🏡 {c['nombre']}\n\n"
            f"👥 Capacidad: {c['capacidad']}\n\n"
            f"🛏️ Características y servicios:\n{c['detalle']}\n\n"
            f"💰 Precio: {c['precio']}\n\n"
            "📅 Check-in: 2:00 p. m.\n"
            "📅 Check-out: 12:00 p. m.\n\n"
            "Consulta disponibilidad y cotiza tu estancia."
        )

        carpeta_fotos = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            clave
        )

        if os.path.isdir(carpeta_fotos):
            archivos_fotos = sorted([
                nombre for nombre in os.listdir(carpeta_fotos)
                if nombre.lower().endswith((".jpg", ".jpeg"))
            ])

            for nombre in archivos_fotos:
                ruta_foto = os.path.join(carpeta_fotos, nombre)
                with open(ruta_foto, "rb") as foto:
                    await context.bot.send_photo(
                        chat_id=consulta.message.chat_id,
                        photo=foto
                    )

        await consulta.message.reply_text(texto)
        return

async def precios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = "TARIFAS BASE POR NOCHE\n\n"
    for c in CABANAS.values():
        texto += f"{c['nombre']}: {c['precio']}\n"
    texto += "\nSolicita una cotización personalizada."
    await update.message.reply_text(texto)


async def ayuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Utiliza /inicio para abrir el menú principal.\n"
        "Utiliza /cabanas para conocer nuestros alojamientos.\n"
        "Utiliza /precios para consultar las tarifas base."
    )


def main():
    if not TOKEN:
        raise RuntimeError(
            "No se encontró BOT_TOKEN. Configura el token antes de iniciar."
        )

    aplicacion = Application.builder().token(TOKEN).build()

    aplicacion.add_handler(CommandHandler("start", inicio))
    aplicacion.add_handler(CommandHandler("inicio", inicio))
    aplicacion.add_handler(CommandHandler("cabanas", mostrar_cabanas))
    aplicacion.add_handler(CommandHandler("precios", precios))
    aplicacion.add_handler(CommandHandler("ayuda", ayuda))
    aplicacion.add_handler(CommandHandler("test", probar_notificacion))
    aplicacion.add_handler(CallbackQueryHandler(manejar_botones))
    aplicacion.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, capturar_reserva))

    print("Bot de Cabañas Mazamitla iniciado correctamente.")

    aplicacion.run_webhook(
        listen="0.0.0.0",
        port=int(os.environ.get("PORT", "10000")),
        url_path=TOKEN,
        webhook_url=f"https://{os.environ['RENDER_EXTERNAL_HOSTNAME']}/{TOKEN}"
    )

async def probar_notificacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=OWNER_CHAT_ID,
        text="PRUEBA: Las notificaciones de Cabañas Mazamitla están funcionando."
    )

async def capturar_reserva(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reserva = context.user_data.get("reserva")

    reserva["chat_cliente"] = update.effective_chat.id

    if not reserva:
        return

    reserva["chat_cliente"] = update.effective_chat.id

    respuesta = update.message.text.strip()
    paso = reserva["paso"]

    if paso == "entrada":
        reserva["entrada"] = respuesta
        reserva["paso"] = "salida"
        pregunta = "¿Cuál es la fecha de salida? (DD/MM/AAAA)"

    elif paso == "salida":
        reserva["salida"] = respuesta
        reserva["paso"] = "huespedes"
        pregunta = "¿Cuántas personas se hospedarán?"

    elif paso == "huespedes":
        if not respuesta.isdigit() or int(respuesta) < 1:
            await update.message.reply_text("Escribe un número válido de huéspedes.")
            return
        reserva["huespedes"] = respuesta
        reserva["paso"] = "nombre"
        pregunta = "¿Cuál es tu nombre completo?"

    elif paso == "nombre":
        reserva["nombre"] = respuesta
        reserva["paso"] = "telefono"
        pregunta = "¿Cuál es tu número de WhatsApp?"

    elif paso == "telefono":
        reserva["telefono"] = respuesta

        mensaje = (
            "NUEVA SOLICITUD DE RESERVACIÓN\n\n"
            f"Cabaña: {reserva['cabana']}\n"
            f"Entrada: {reserva['entrada']}\n"
            f"Salida: {reserva['salida']}\n"
            f"Huéspedes: {reserva['huespedes']}\n"
            f"Nombre: {reserva['nombre']}\n"
            f"WhatsApp: {reserva['telefono']}\n\n"
            "Pendiente de revisión y confirmación."
        )

        botones_admin = [
                [
                    InlineKeyboardButton("ACEPTAR", callback_data=f"aceptar_reserva_{update.effective_chat.id}"),
                    InlineKeyboardButton("RECHAZAR", callback_data=f"rechazar_reserva_{update.effective_chat.id}")                
                   ]
            ]

        await context.bot.send_message(
                chat_id=OWNER_CHAT_ID,
                text=mensaje,
                reply_markup=InlineKeyboardMarkup(botones_admin)
            )

        print("NOTIFICACION ENVIADA AL ADMINISTRADOR")

        context.user_data.pop("reserva", None)
        await update.message.reply_text(
            "¡Gracias! Tu solicitud fue enviada. "
            "El anfitrión revisará la disponibilidad y te contactará."
        )
        return

    await update.message.reply_text(pregunta)

if __name__ == "__main__":
    main()

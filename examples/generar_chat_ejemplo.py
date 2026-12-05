#!/usr/bin/env python3
"""Genera examples/chat-ejemplo.txt: un chat INVENTADO para la demo y los tests.

Todas las personas, nombres y situaciones son ficticias. El formato imita una
exportación de Android en español («d/m/aa, h:mm - Autor: texto»).

Uso: python3 examples/generar_chat_ejemplo.py > examples/chat-ejemplo.txt
"""
import random
from datetime import datetime, timedelta

R = random.Random(2026)
N = {"ne": "Nerea", "ik": "Iker", "ma": "Maite", "tx": "Txema", "lu": "Lucía", "da": "Dani", "oi": "Oihane"}
AUDIO, FOTO, STICKER = "<Multimedia omitido>", "<Multimedia omitido>", "<Multimedia omitido>"

lines = []


def emit(dt, who, text):
    lines.append(f"{dt.day}/{dt.month}/{dt.year % 100:02d}, {dt.hour}:{dt.minute:02d} - {N[who]}: {text}")


def system(dt, text):
    lines.append(f"{dt.day}/{dt.month}/{dt.year % 100:02d}, {dt.hour}:{dt.minute:02d} - {text}")


def scene(start, msgs, gap=(0, 3)):
    """msgs: lista de (quién, texto). Avanza el reloj unos minutos entre mensajes."""
    dt = datetime.strptime(start, "%Y-%m-%d %H:%M")
    for who, text in msgs:
        emit(dt, who, text)
        dt += timedelta(minutes=R.randint(*gap), seconds=0)
    return dt


# ------------------------------------------------------------------ prehistoria (2025, fuera del año)
system(datetime(2025, 11, 2, 18, 0), "Los mensajes y las llamadas están cifrados de extremo a extremo. Nadie fuera de este chat, ni siquiera WhatsApp, puede leerlos ni escucharlos.")
system(datetime(2025, 11, 2, 18, 0), 'Nerea creó el grupo "Los del Trastero"')
system(datetime(2025, 11, 2, 18, 1), "Nerea añadió a Iker, Maite, Txema, Lucía, Dani y Oihane")
scene("2025-11-02 18:02", [
    ("ne", "Grupo nuevo porque el otro ya era imposible de encontrar entre tanto meme"),
    ("tx", "Bienvenidos al Trastero. Aquí no se guarda nada… salvo rencor"),
    ("oi", "JAJAJAJA"),
    ("ik", "Estoy saliendo"),
    ("ma", "Iker es un grupo de WhatsApp, no tienes que venir a ningún sitio"),
])
scene("2025-12-31 23:58", [
    ("lu", "Último mensaje del año: mañana a las 7 salgo a correr, quien quiera que venga"),
    ("da", "Nadie quiere"),
])

# ------------------------------------------------------------------ escenas del año
scene("2026-01-01 00:00", [
    ("tx", "FELIZ AÑO TRASTEROS 🎉🎉🎉"),
    ("ne", "Feliz año!!! 🥂"),
    ("ma", "Zorionak eta urte berri on 🎉"),
    ("oi", "🎉🎉🎉🎉"),
    ("lu", "Feliz año! Mañana 7:00 en el puente, recordad"),
    ("da", "Lucía son las 00:01, déjanos vivir"),
    ("ik", "Feliz año!! Estoy saliendo para la plaza"),
    ("ne", "Iker estamos todos en la plaza desde las 23:30"),
    ("ik", "Pues eso, que estoy saliendo"),
    ("oi", "JAJAJAJAJA"),
    ("tx", "¿Sabéis por qué el año nuevo es tan positivo? Porque deja atrás todo lo negativo"),
    ("da", "Txema son las 00:04 y ya has usado tu chiste de enero"),
    ("tx", "Tengo uno para cada mes. Es un calendario de adviento pero de chistes"),
    ("ma", "Que alguien le quite el móvil"),
    ("ne", "Propósitos del año: 1) hacer la barbacoa que llevamos 3 años diciendo 2) ir a una casa rural 3) que Iker llegue puntual una vez"),
    ("ik", "El 3 me parece un ataque personal"),
    ("lu", "Apuntadme a la 3 como imposible"),
    ("da", "La barbacoa es un mito. Como el Ratoncito Pérez o el aparcamiento en el centro"),
    ("ne", "Este año va en serio. Voy a hacer un Excel"),
    ("oi", "noooo el excel no"),
    ("ma", "Ya empezamos 😂"),
    ("ik", "Ya he llegado a la plaza!"),
    ("ne", "Nos hemos ido al bar hace 10 min"),
    ("ik", "Estoy saliendo para el bar"),
    ("oi", "JAJAJAJAJAJAJA"),
    ("da", "Esto es lo mejor que va a pasar en todo el año y es el minuto 20"),
    ("tx", FOTO),
    ("ma", "Esa foto no sale de aquí"),
], gap=(0, 2))

scene("2026-01-17 20:15", [
    ("ne", "Barbacoa: os paso el Excel. Pestaña 1 fechas, pestaña 2 comida, pestaña 3 quién trae qué"),
    ("ne", "La pestaña 4 es «Excusas de Iker», ya la he rellenado yo"),
    ("ik", "Me parece muy poco profesional"),
    ("da", "El Excel tiene más pestañas que mi navegador"),
    ("ma", "Yo llevo pan de Gertrudis"),
    ("lu", "¿Quién es Gertrudis?"),
    ("ma", "Mi masa madre. Ya tiene dos semanas, está preciosa"),
    ("ma", FOTO),
    ("oi", "le has puesto nombre a un bote de harina 😂"),
    ("ma", "No es un bote de harina, es un ser vivo y tiene más carácter que vosotros"),
    ("tx", "Gertrudis está en la edad del pan"),
    ("da", "Txema por favor"),
])

scene("2026-02-08 13:40", [
    ("ne", "ENCUESTA:\n¿Barbacoa en marzo?\nOPCIÓN: Sí (2 votos)\nOPCIÓN: No, hace frío (4 votos)\nOPCIÓN: Lo que diga el Excel (1 voto)"),
    ("ne", "Vale, aplazamos a abril. Lo apunto en el Excel"),
    ("da", "Segundo aplazamiento oficial de la barbacoa. Lo dije en enero"),
    ("tx", "La barbacoa es como mi pelo: se va aplazando hasta que desaparece"),
    ("oi", "JAJAJAJA te has superado"),
])

scene("2026-02-21 03:12", [
    ("da", "Teoría: la barbacoa no se hace porque el Excel de Nerea tiene conciencia propia y no quiere que se haga"),
    ("da", "Si se hace, el Excel deja de tener sentido. Es instinto de supervivencia"),
    ("da", "Pensadlo"),
], gap=(1, 4))
scene("2026-02-21 09:30", [
    ("ne", "Dani a las 3 de la mañana es otra persona"),
    ("lu", "Yo lo he leído a las 6 antes de correr y me he quedado pensando 10 km"),
    ("ma", "Dani duerme algún día?"),
    ("da", "Dormir es para gente sin teorías"),
])

scene("2026-03-14 19:05", [
    ("ik", "Cena hoy a las 21:30 no? Estoy saliendo"),
    ("ne", "Son las 19:05 Iker"),
    ("ik", "Ya, por eso. Por una vez quiero llegar pronto"),
    ("oi", "😱"),
    ("ma", "Que alguien llame a un médico"),
])
scene("2026-03-14 21:58", [
    ("ik", "Estoy aparcando"),
    ("tx", "Iker ha tardado 2 horas y 53 minutos en llegar desde que salió. Nuevo récord mundial"),
    ("ik", "Había mucho tráfico"),
    ("da", "Vives a 400 metros"),
    ("ik", "Tráfico mental"),
    ("oi", "JAJAJAJAJAJAJA"),
])

scene("2026-04-11 21:00", [
    ("lu", "Mañana media maratón!! Nerviosa no, lo siguiente"),
    ("ne", "Vas a ir genial!! Te he hecho un Excel con los tiempos de paso"),
    ("lu", "Nerea te quiero pero no voy a mirar un Excel corriendo"),
    ("tx", "Corre como si Iker dijera que está saliendo: sin prisa"),
    ("ma", "Gertrudis te desea suerte 🍞"),
    ("da", "Estaré despierto igualmente, te sigo en directo"),
])
scene("2026-04-12 08:55", [
    ("lu", "Salgo ya!!! 🏃‍♀️"),
    ("ne", "VAMOS LUCÍAAAAA"),
    ("oi", "💪💪💪💪"),
    ("da", "Km 5 en 26 minutos según la app"),
    ("ma", "Dani estás despierto o no te has acostado?"),
    ("da", "Sí"),
    ("tx", "Km 10!! Va como un tiro"),
    ("ik", "Estoy saliendo para la meta"),
    ("ne", "Iker son 21 km, te da tiempo"),
    ("ik", "Ya veremos"),
    ("da", "Km 15. Ritmo constante. Esta mujer es una máquina"),
    ("ma", "Estamos en la curva del puente con una pancarta"),
    ("ma", FOTO),
    ("oi", "JAJAJAJA la pancarta"),
    ("tx", "«Corre que viene el Excel». Obra de arte"),
    ("da", "KM 20!!!!"),
    ("ne", "Está entrando!!!"),
    ("lu", "1:52:40!!!! Mejor marca!!! 😭😭"),
    ("ne", "ENHORABUENAAAA 🎉🎉🎉"),
    ("ma", "Qué orgullo!!!!"),
    ("tx", "Medalla de oro en la categoría Trastero"),
    ("oi", "🥇🥇🥇🥇🥇"),
    ("ik", "He llegado a la meta"),
    ("lu", "Iker estoy en casa duchada"),
    ("ik", "Pues enhorabuena desde la meta"),
    ("da", "Me voy a dormir. Ha sido un honor"),
    ("lu", "Gracias a todos de verdad, la pancarta me ha dado la vida"),
    ("tx", "Te mando un audio contándote lo que he sentido"),
    ("tx", AUDIO),
    ("ne", "Txema el audio dura 4 minutos y 12 segundos"),
    ("tx", "Es que he sentido mucho"),
    ("oi", "JAJAJAJAJAJAJAJA"),
], gap=(1, 9))

scene("2026-05-09 12:20", [
    ("ne", "Barbacoa: tercer intento. 30 de mayo. Ya está en el Excel en verde"),
    ("da", "Verde significa que no se va a hacer"),
    ("ne", "Verde significa CONFIRMADO"),
    ("ma", "Yo llevo el pan de Gertrudis"),
    ("tx", "Yo llevo los chistes"),
    ("oi", "yo llevo a alguien que traiga hielo"),
    ("ik", "Yo llevo… el retraso"),
    ("lu", "Por lo menos es sincero"),
])
scene("2026-05-29 18:00", [
    ("ne", "Mañana 80% de lluvia. Aplazamos 😭"),
    ("da", "El Excel ha hablado"),
    ("tx", "Es la barbacoa de Schrödinger: existe y no existe a la vez"),
    ("ma", "Gertrudis está muy decepcionada"),
])

scene("2026-06-23 22:30", [
    ("oi", STICKER),
    ("oi", "san juan!!! quién viene a la hoguera"),
    ("lu", "Yo un rato"),
    ("ik", "Voy, estoy saliendo"),
    ("ne", "La hoguera dura 3 horas, igual te da"),
    ("tx", "Salto la hoguera y pido un deseo: que se haga la barbacoa"),
    ("da", "Pide algo realista, como la paz mundial"),
])

scene("2026-07-12 15:10", [
    ("ma", "Gertrudis no está bien. Con este calor huele raro"),
    ("ne", "Ay no"),
    ("tx", "Gertrudis tiene fiebre del sábado noche"),
    ("ma", "No es momento Txema"),
    ("oi", "😢"),
])
scene("2026-08-03 11:00", [
    ("ma", "Gertrudis nos ha dejado. Ola de calor. Descanse en pan"),
    ("tx", "Descanse en pan 😭 me lo has robado"),
    ("ne", "Lo siento mucho Maite 🍞🕯️"),
    ("da", "Teoría: Gertrudis no ha muerto, se ha ido a una panadería mejor"),
    ("lu", "Un minuto de silencio por Gertrudis"),
    ("oi", "🍞🕯️🍞🕯️"),
    ("ik", "No me había enterado de que Gertrudis era una masa madre, pensaba que era tu tía"),
    ("ma", "IKER LLEVAMOS 7 MESES HABLANDO DE ELLA"),
    ("oi", "JAJAJAJAJAJAJA"),
])

scene("2026-09-02 10:00", [
    ("ma", "Noticia: Gertrudis ha resucitado. Tenía un poco guardado en la nevera"),
    ("ne", "MILAGRO"),
    ("tx", "Gertrudis 2: la venganza de la levadura"),
    ("da", "Os lo dije. Se había ido a una panadería mejor y ha vuelto"),
])

scene("2026-09-19 12:00", [
    ("ne", "HOY ES EL DÍA. BARBACOA. NO HAY MARCHA ATRÁS"),
    ("lu", "No me lo creo hasta que lo vea"),
    ("ma", "Gertrudis II ha hecho dos hogazas"),
    ("ma", FOTO),
    ("tx", "Traigo carbón, chorizos y un chiste nuevo"),
    ("da", "He mirado el tiempo. Sol. Sospechoso"),
    ("ik", "Estoy saliendo"),
    ("ne", "IKER SON LAS 12, ES A LAS 14"),
    ("ik", "Por eso. Este año llego"),
    ("oi", "😱😱"),
])
scene("2026-09-19 14:05", [
    ("ik", "He llegado. Soy el primero??"),
    ("ne", "Hemos llegado todos hace 5 minutos. Pero llegas en hora!!!"),
    ("tx", "Esto es histórico. Lo apunto en el Excel"),
    ("da", "Cuidado, cuando pasan cosas imposibles es que algo malo va a ocurrir"),
    ("lu", "No gafes"),
])
scene("2026-09-19 15:20", [
    ("da", "Está lloviendo"),
    ("ne", "NO"),
    ("ma", "Está diluviando literal"),
    ("ma", FOTO),
    ("tx", "La barbacoa se ha convertido en cocido"),
    ("oi", "JAJAJAJAJAJAJAJA no puedo"),
    ("lu", "El tiempo decía sol!!"),
    ("da", "Os lo dije. El Excel no quería"),
    ("ma", "Vamos todos a mi garaje"),
    ("ne", "Plan B: barbacoa de garaje. Lo apunto"),
    ("tx", "Vamos a llamarla garajecoa"),
    ("ik", "Yo me quedo aquí que llevo paraguas"),
    ("lu", "Iker vente"),
    ("ik", "Estoy saliendo"),
    ("oi", "JAJAJAJAJAJAJAJAJA"),
    ("ne", "Pues ha sido la mejor barbacoa de la historia. Aunque haya sido en un garaje"),
    ("ma", "El pan de Gertrudis II triunfó"),
    ("tx", "Y el chorizo a la plancha de la Thermomix de Maite"),
    ("da", "Por lo menos ya podemos decir que se ha hecho"),
    ("ne", "Tachado del Excel ✅"),
    ("lu", "Lo mejor: Iker llegando puntual"),
    ("ik", "Soy un hombre nuevo"),
    ("da", "Los milagros existen, pero llueve"),
], gap=(2, 9))

scene("2026-10-01 20:00", [
    ("ne", "Casa rural 16-18 de octubre. Excel compartido: habitaciones, compra, coches y turnos de cocina"),
    ("ne", "Hay código de colores. Rojo = obligatorio"),
    ("da", "Hay una pestaña que se llama «Plan si llueve (otra vez)»"),
    ("tx", "Esta mujer debería dirigir un país"),
    ("lu", "O una carrera popular"),
    ("ik", "A qué hora salimos?"),
    ("ne", "A las 17:00. Para ti pone 15:00"),
    ("ik", "Me parece justo"),
])
scene("2026-10-16 15:00", [
    ("ik", "Estoy saliendo"),
    ("ne", "Ahora sí que es verdad, son las 15"),
    ("ik", "Ya, por eso lo digo"),
    ("ma", "Llevo a Gertrudis II en un táper con su mantita"),
    ("oi", "😂😂😂"),
], gap=(1, 5))
scene("2026-10-16 18:40", [
    ("lu", "Hemos llegado!! La casa es preciosa"),
    ("lu", FOTO),
    ("tx", "Esto tiene chimenea, piscina y wifi. El trastero de los sueños"),
    ("da", "He encontrado un juego de mesa de 1987, esta noche se juega"),
    ("ne", "Según el Excel, esta noche cena Txema"),
    ("tx", "Esta noche: espaguetis con chistes"),
    ("ma", "Vigilad que no queme nada"),
    ("ik", "Llegamos en 10 min!!"),
    ("ne", "Iker venías en nuestro coche"),
    ("ik", "Ah es verdad, estoy aquí"),
    ("oi", "JAJAJAJAJAJAJA"),
], gap=(2, 8))
scene("2026-10-17 02:15", [
    ("da", "Teoría: la casa rural tiene fantasmas y son de 1987, como el juego"),
    ("da", "He oído pasos en el desván"),
    ("lu", "Dani soy yo yendo al baño. Duerme"),
    ("da", "Eso diría un fantasma"),
])
scene("2026-10-17 11:20", [
    ("ne", "Ranking del juego de anoche: 1 Oihane, 2 Maite, 3 Txema, último Dani (por acusar a todos de fantasmas)"),
    ("oi", "invicta 😎"),
    ("tx", "Oihane habla poco pero gana mucho"),
    ("ma", "Ruta a las 12 que pone el Excel"),
    ("lu", "Yo voy corriendo y os espero arriba"),
    ("da", "Yo os espero abajo"),
    ("ma", FOTO),
    ("ma", FOTO),
    ("tx", "Foto de grupo con Gertrudis II, que también ha subido"),
], gap=(1, 6))

scene("2026-11-14 20:00", [
    ("ne", "Karaoke hoy 22:00. Iker te he dicho 20:00"),
    ("ik", "Lo sé, por eso estoy saliendo ya"),
    ("tx", "Esta noche canto «Mi gran noche»"),
    ("lu", "Yo «Corre», obviamente"),
    ("ma", "Yo no canto, yo grabo"),
    ("oi", "yo canto todo lo que sea de los 2000"),
])
scene("2026-11-14 22:00", [
    ("ik", "Estoy dentro. Mesa al fondo. Soy el primero"),
    ("ne", "?????"),
    ("ma", "No puede ser"),
    ("da", "Esto es una simulación"),
    ("tx", "Iker primero en llegar. Apuntad la fecha: 14 de noviembre"),
    ("ik", "Os dije que era un hombre nuevo"),
    ("lu", "Lo de la barbacoa no fue casualidad entonces"),
], gap=(1, 4))
scene("2026-11-14 23:40", [
    ("ma", AUDIO),
    ("ma", "Iker cantando «Bailando». Patrimonio de la humanidad"),
    ("oi", "JAJAJAJAJAJAJAJAJAJA"),
    ("tx", "El karaoke ha pedido que le devolvamos el micro"),
    ("ne", "Lucía y Oihane cantando a dúo «Torre de Babel». Me muero"),
    ("da", "Momentazo del año, no hay discusión"),
    ("lu", "Me duele la garganta más que en el km 20"),
    ("ik", "Mañana repito"),
    ("ma", "Mañana no hay karaoke Iker"),
    ("ik", "Estoy saliendo igualmente"),
    ("oi", "JAJAJAJAJAJAJAJA"),
], gap=(2, 7))

scene("2026-12-01 19:30", [
    ("ne", "Propuesta: cena de Navidad el 20. Ya está en el Excel"),
    ("da", "¿Con barbacoa?"),
    ("ne", "No me hables de barbacoas"),
    ("tx", "Yo llevo turrón y un chiste de Navidad"),
    ("ma", "Gertrudis II hará roscón"),
    ("lu", "Ese día corro la San Silvestre de prueba, llego a la cena"),
    ("ik", "Ya estoy saliendo"),
    ("oi", "faltan 19 días iker"),
    ("ik", "Prefiero ir con tiempo"),
])

# ------------------------------------------------------------------ cumpleaños
birthdays = {"ne": "2026-03-03", "ik": "2026-05-21", "ma": "2026-06-10", "tx": "2026-07-28",
             "lu": "2026-02-17", "da": "2026-10-26", "oi": "2026-08-30"}
felicitaciones = ["Zorionak {n}!! 🎉", "Feliz cumple {n}!!! 🎂", "Felicidades {n}!! que lo pases genial 🥳",
                  "Zorionak!! 🎈🎈", "Muchas felicidades {n}!!", "Felicidadesss 🎉🎉🎉"]
for who, day in birthdays.items():
    others = [k for k in N if k != who]
    R.shuffle(others)
    msgs = [(o, R.choice(felicitaciones).format(n=N[who])) for o in others[:5]]
    if "tx" in others[:5]:
        msgs.append(("tx", "Un año más, un chiste menos. Felicidades!"))
    msgs.append((who, "Gracias a todos!! ❤️"))
    if who == "ik":
        msgs.insert(0, ("ik", "Hoy es mi cumple, por si alguien quiere felicitarme antes de que salga"))
    scene(f"{day} {R.randint(8, 10)}:{R.randint(0, 59):02d}", msgs, gap=(3, 40))

# ------------------------------------------------------------------ relleno a lo largo del año
pool = {
    "ne": ["Recordatorio: actualizad el Excel", "Alguien ha visto mi paraguas? Creo que me lo dejé en el bar",
           "Esta semana imposible, tengo mil cosas", "He hecho una lista de pelis pendientes. En Excel, claro",
           "Os paso la foto del otro día", "¿Café el jueves?", "Me apunto!", "Qué día más largo madre mía",
           "He cambiado el color de la pestaña de Iker a rojo"],
    "ik": ["Estoy saliendo", "Llego en 5", "Estoy saliendo, de verdad esta vez", "Me he dormido 😅",
           "Alguien sabe a qué hora era?", "Voy!", "Perdonad, había tráfico", "Estoy aparcando",
           "Ya casi estoy", "Salgo ya ya"],
    "ma": ["Gertrudis ha subido el doble hoy 🍞", "Mirad qué pan", "He trasplantado el potus, está feliz",
           "Alguien quiere esquejes?", "Hoy toca hogaza", "Qué bonito el día que hace", "Gertrudis manda saludos",
           "Os guardo pan para el finde"],
    "tx": ["¿Qué le dice un jardinero a otro? Disfrutemos mientras podamos", "¿Cómo se despiden los químicos? Ácido un placer",
           "Tengo uno buenísimo pero mejor en persona", "Os mando un audio que se explica mejor",
           "¿Qué hace una abeja en el gimnasio? Zum-ba", "Me he reído yo solo, eso cuenta",
           "¿Por qué el libro de mates está triste? Porque tiene muchos problemas", "Hoy no tengo chiste. Mentira, sí tengo"],
    "lu": ["Hoy 12 km antes del trabajo 🏃‍♀️", "Buenos días! Ya he corrido", "Alguien se anima a correr el domingo?",
           "Las agujetas de hoy son de otro nivel", "Cambio las zapatillas, 800 km ya", "Amanecer precioso desde el puente",
           "Hoy descanso. Bueno, 5 km suaves"],
    "da": ["Teoría: las palomas de la plaza nos vigilan", "No puedo dormir. Alguien despierto?",
           "He visto un documental de 3 horas sobre tostadoras", "Las 4 de la mañana es la hora más honesta del día",
           "Teoría: los calcetines desaparecen porque se van a vivir a otro sitio", "Pensamiento de madrugada: el trastero era más grande antes",
           "Teoría: el Excel de Nerea controla mi calendario"],
    "oi": ["JAJAJAJA", "jajajaja", "😂😂😂", "JAJAJAJAJAJA", "nooo", "💀", "yo voy", "<Multimedia omitido>", "<Multimedia omitido>"],
}
hours = {"ne": (9, 22), "ik": (10, 23), "ma": (8, 21), "tx": (12, 23), "lu": (6, 9), "da": (0, 4), "oi": (13, 23)}
weights = {"ne": 30, "ik": 26, "ma": 22, "tx": 24, "lu": 18, "da": 18, "oi": 34}
day = datetime(2026, 1, 3)
while day < datetime(2026, 12, 5):
    if R.random() < 0.45:
        who = R.choices(list(weights), weights=list(weights.values()))[0]
        h0, h1 = hours[who]
        dt = day.replace(hour=R.randint(h0, h1), minute=R.randint(0, 59))
        emit(dt, who, R.choice(pool[who]))
        if R.random() < 0.5:
            other = R.choice([k for k in N if k != who])
            emit(dt + timedelta(minutes=R.randint(1, 30)), other, R.choice(pool[other]))
    day += timedelta(days=1)

# Un par de detalles de formato: mensaje borrado, editado y multilínea.
scene("2026-06-05 21:10", [
    ("da", "Se eliminó este mensaje"),
    ("da", "Mejor no. Era una teoría demasiado buena"),
    ("ne", "Lista para la compra del finde:\n- carbón\n- pan (Maite)\n- hielo (alguien que no sea Iker)"),
    ("ik", "Puedo llevar hielo <Se editó este mensaje.>"),
])


def key(line):
    d, rest = line.split(", ", 1)
    dd, mm, yy = d.split("/")
    hm = rest.split(" - ", 1)[0]
    h, mi = hm.split(":")
    return (int(yy), int(mm), int(dd), int(h), int(mi))


# Orden estable por fecha (las escenas ya vienen ordenadas por dentro).
first, rest = lines[:3], sorted(lines[3:], key=key)
print("\n".join(first + rest))

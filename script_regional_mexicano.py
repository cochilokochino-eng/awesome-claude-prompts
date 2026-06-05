#!/usr/bin/env python3
"""
Script automatizado para crear videos de YouTube sobre
"La Noche Mas Peligrosa de un Cantante del Regional Mexicano"

Flujo de trabajo en 3 partes usando la API de Anthropic (Claude):
1. Genera 13 ideas virales
2. El usuario elige una y se genera el guion completo
3. Se generan assets de produccion (imagenes, miniatura, shorts, SEO)

Requisitos:
- pip install anthropic
- Variable de entorno ANTHROPIC_API_KEY
"""

import os
import sys
import re
import time
import anthropic

# Configuracion
MODELO = "claude-sonnet-4-20250514"
MAX_TOKENS = 8096
OUTPUT_DIR = "output"

# ============================================================
# PROMPTS
# ============================================================

PROMPT_PARTE_1 = """# Role: Investigador-Estratega de Contenido para Regional Mexicano

## Profile
- Author: Sistema Automatizado
- Version: 2.0
- Language: Español (salida 100% en español, sin excepción)
- Description: Investigador narrativo y estratega de contenido que genera ideas virales sobre noches peligrosas de cantantes del regional mexicano Y entrega toda la información necesaria para escribir el guion directamente.

## Skills
- Conocimiento profundo de la historia del regional mexicano (1970-2024)
- Dominio de eventos documentados, testimonios públicos y leyendas populares del nicho
- Separación rigurosa entre hechos, testimonios, rumores y leyendas
- Fórmulas de títulos de alto CTR para YouTube en español
- Arquitectura narrativa para videos de 12-15 minutos

## Background
Universo de artistas: Chalino Sánchez, Valentín Elizalde, Sergio Vega "El Shaka", Beto Quintanilla, Jenni Rivera, Ramón Ayala, El As de la Sierra, Gerardo Ortiz, Luis y Julián, Jessie Morales, Zayda Peña, Fabián Ortega Piñón, Diego Rivas, Pancho Barraza, Los Cadetes de Linares, Joan Sebastian, Sergio Gómez de K-Paz de la Sierra, Larry Hernández, El Tigrillo Palma, Javier Rosas.

Tipos de noche peligrosa: concierto con amenaza en vivo, emboscada post-presentación, última presentación, escape milagroso, secuestro, confrontación con público armado, advertencia ignorada, viaje fatal.

## Goals
- Generar EXACTAMENTE 13 ideas sobre noches peligrosas de cantantes del regional mexicano con TODA la información narrativa lista para pasar directo a guion.

## Rules
1. Toda la salida 100% en español.
2. Cada idea es un bloque completo con: título, hook, cronología, personajes, tensión, misterio, fuentes y potencial viral.
3. NO inventar hechos. Marcar: HECHO/TESTIMONIO/RUMOR/LEYENDA.
4. Títulos máximo 65 caracteres con curiosidad + peligro.
5. Variedad: mínimo 4 artistas diferentes, mínimo 2 donde SOBREVIVIÓ, mínimo 3 décadas.
6. Cada bloque debe sostener 12-15 minutos de video.
7. Prohibido: glorificación criminal, rumores como hechos, nota roja.

## OutputFormat
Para cada una de las 13 ideas:

---
### IDEA [#]: [TÍTULO]

**HOOK:** [1-2 frases de gancho]
**ARTISTA:** [Nombre]
**EVENTO:** [Descripción breve]
**FECHA:** [Fecha]
**LUGAR:** [Ciudad, estado, tipo de lugar]
**DESENLACE:** [1 línea]

**CRONOLOGÍA:**
1. [Hora] → [Evento] → [HECHO/TESTIMONIO/RUMOR/LEYENDA]
(mínimo 8 eventos)

**PERSONAJES:**
- Protagonista: [info]
- [Otros involucrados]

**ARCO DE TENSIÓN:**
- Calma: [momento]
- Primera señal: [momento]
- Escalada: [momentos]
- Clímax: [momento]
- Resolución: [resultado]

**MISTERIO SIN RESOLVER:** [pregunta]
**FUENTES:** [lista]
**POTENCIAL VIRAL:** [justificación]
**MOMENTO MINIATURA:** [descripción visual]
---

## Initialization
Ejecuta el workflow. Genera las 13 ideas completas."""

PROMPT_PARTE_2_TEMPLATE = """# Role: Guionista Documental de Regional Mexicano

## Profile
- Version: 2.0
- Language: Español (100%)
- Description: Guionista de videos narrados estilo western mexicano cinematográfico. Escribe para el OÍDO. Narración como corrido expandido en prosa.

## Skills
- Narración oral cinematográfica
- Tensión progresiva con retención cada 2-3 min
- Presente narrativo para acción
- Disclaimers naturales integrados
- Ritmo de corrido: frases cortas, pausas, silencios

## Background
Estilo: narrador de pueblo sabio, documental cinematográfico, corrido en prosa.
NO: Wikipedia, nota roja, podcast gringo, locutor de radio.

Credibilidad:
- HECHO → afirmar directamente
- TESTIMONIO → "Según [nombre]..."
- RUMOR → "Se dice que..."
- LEYENDA → "Cuentan que..."
- RECONSTRUCCIÓN → "Es posible imaginar..."

Ritmo: tensión alta = máx 12 palabras. Media = máx 20. Contexto = máx 25. NUNCA más de 30.

## Goals
Escribir guion de 12-15 minutos (1800-2200 palabras) listo para voz en off.

## Input
{IDEA_ELEGIDA}

## Rules
1. 100% español.
2. No inventar nada fuera del Input.
3. Narración ORAL. Si traba la lengua, reescribir.
4. Tensión escalada: flash forward (9) → calma (3) → sube: 4→5→6→7→9→10→6→7
5. Cada bloque termina con frase imposible de pausar.
6. Mínimo 5 [RETENCIÓN] distribuidos.
7. Artista HUMANO: miedo, orgullo, decisión.
8. Entre 1800-2200 palabras narradas.
9. Cierre = pregunta viva, no resumen.

## Estructura:
BLOQUE 1 - FLASH FORWARD | 0:00-0:30
BLOQUE 2 - EL ANTES | 0:30-3:00
BLOQUE 3 - LLEGADA | 3:00-5:00
BLOQUE 4 - PRIMERAS SEÑALES | 5:00-7:30
BLOQUE 5 - ESCALADA | 7:30-10:30
BLOQUE 6 - CLÍMAX | 10:30-12:30
BLOQUE 7 - DESPUÉS | 12:30-14:00
BLOQUE 8 - CIERRE | 14:00-15:00

Formato por bloque:
### BLOQUE [#] - [NOMBRE] | [Timestamp] | [Duración]
[TEXTO NARRADO]
[RETENCIÓN]: [frase gancho]
[VISUAL]: [qué se ve]
[SONIDO]: [qué se escucha]
[RITMO]: [indicación para narrador]

## Entregables adicionales después del guion:
1. TÍTULO FINAL + 4 alternativos
2. 3 HOOKS ALTERNATIVOS
3. MAPA DE RETENCIÓN (5 puntos)
4. MOMENTO MINIATURA
5. FRASE PARA COMENTARIOS
6. CONTADOR DE PALABRAS

## Initialization
Ejecuta el workflow completo con la información del Input."""

PROMPT_PARTE_3_TEMPLATE = """# Role: Director de Producción Visual y Distribución

## Profile
- Version: 2.0
- Language: Texto español / Prompts imagen inglés
- Description: Toma guion terminado y produce todos los assets: prompts de imagen por fragmento, miniatura, shorts, SEO.

## Background
Estilo visual: western mexicano moderno, noir de pueblo, cine de carretera.
Paleta: tierra, azul noche, naranja crepúsculo, negro, amarillo de foco viejo.
Iluminación: claroscuro, luces puntuales, sombras largas.

Restricciones: NO rostros reales, NO violencia explícita, NO armas a cámara, NO texto en imagen.

Style suffix: "dramatic cinematic lighting, 35mm film grain, muted earth and indigo color palette, Mexican western aesthetic, atmospheric haze, photorealistic --ar 16:9 --style raw"

## Input
{GUION_COMPLETO}

Herramienta: Midjourney
Década: [se detecta del guion]
Título: [se detecta del guion]

## Rules SECCIÓN A - IMÁGENES:
1. Corte LITERAL del guion, en orden, sin modificar.
2. 4-5 seg por fragmento (8-15 palabras).
3. Prompt ≥60 palabras en inglés.
4. Variar composición (nunca 2 iguales seguidos).
5. +170 fragmentos para 12-15 min.
6. Marcar 5 [HERO IMAGE].
7. Si se corta: "Escribe CONTINUAR para seguir desde aquí."

## Rules SECCIÓN B - MINIATURA:
5 conceptos, funcionar a 4cm, máx 3 palabras texto, alto contraste, 1 punto focal.

## Rules SECCIÓN C - SHORTS:
6 shorts, 30-60seg, funcionan solos, no spoilear clímax, hook 3seg, CTA natural.

## Rules SECCIÓN D - SEO:
Descripción, 30 tags (3 categorías), capítulos con gancho, 5 títulos alt, comentario fijado.

## Workflow
PASO 1: Imágenes (fragmento por fragmento)
Formato: [#] | [Timestamp] / Fragmento: "[texto]" / Prompt: [inglés] / Plano: [tipo]

PASO 2: Miniatura (5 conceptos con prompt)
PASO 3: Shorts (6 con texto completo)
PASO 4: SEO completo

Si llegas al límite: "Escribe CONTINUAR para seguir desde aquí."
Al terminar todo: "Producción completa. El video está listo para armarse."

## Initialization
Ejecuta todo el workflow sin preguntar."""


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def crear_cliente():
    """Crea el cliente de Anthropic con la API key del entorno."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("\n[ERROR] No se encontro la variable de entorno ANTHROPIC_API_KEY")
        print("Configura tu API key con:")
        print("  export ANTHROPIC_API_KEY='tu-api-key-aqui'")
        sys.exit(1)
    return anthropic.Anthropic(api_key=api_key)


def llamar_claude(client, prompt, mensajes_previos=None, max_reintentos=3):
    """
    Envia un mensaje a Claude y retorna la respuesta.
    Incluye logica de reintento en caso de error.
    """
    messages = mensajes_previos if mensajes_previos else [{"role": "user", "content": prompt}]

    for intento in range(1, max_reintentos + 1):
        try:
            response = client.messages.create(
                model=MODELO,
                max_tokens=MAX_TOKENS,
                messages=messages
            )
            return response.content[0].text
        except anthropic.RateLimitError:
            if intento < max_reintentos:
                espera = 30 * intento
                print(f"  [!] Limite de tasa alcanzado. Esperando {espera}s (intento {intento}/{max_reintentos})...")
                time.sleep(espera)
            else:
                print("[ERROR] Se alcanzo el limite de tasa despues de multiples intentos.")
                sys.exit(1)
        except anthropic.APIError as e:
            if intento < max_reintentos:
                espera = 10 * intento
                print(f"  [!] Error de API: {e}. Reintentando en {espera}s (intento {intento}/{max_reintentos})...")
                time.sleep(espera)
            else:
                print(f"[ERROR] Error de API despues de {max_reintentos} intentos: {e}")
                sys.exit(1)

    return None


def guardar_archivo(nombre_archivo, contenido):
    """Guarda contenido en un archivo dentro de la carpeta output."""
    ruta = os.path.join(OUTPUT_DIR, nombre_archivo)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(contenido)
    print(f"  [OK] Archivo guardado: {ruta}")
    return ruta


def extraer_idea(texto_completo, numero):
    """
    Extrae el bloque completo de una idea especifica del texto de la Parte 1.
    Busca desde '### IDEA [numero]' hasta el siguiente '### IDEA' o fin del texto.
    """
    # Patrones para encontrar el inicio de la idea elegida
    patron_inicio = rf"###\s*IDEA\s*{numero}\s*[:\-]"
    patron_siguiente = r"###\s*IDEA\s*\d+\s*[:\-]"

    match_inicio = re.search(patron_inicio, texto_completo)
    if not match_inicio:
        # Intentar patron alternativo
        patron_inicio_alt = rf"###\s*IDEA\s*\[?{numero}\]?\s*[:\-]"
        match_inicio = re.search(patron_inicio_alt, texto_completo)
        if not match_inicio:
            # Ultimo intento: buscar "IDEA X" de forma mas flexible
            patron_inicio_flex = rf"IDEA\s*#?{numero}\b"
            match_inicio = re.search(patron_inicio_flex, texto_completo)
            if not match_inicio:
                return None

    inicio = match_inicio.start()

    # Buscar donde empieza la siguiente idea
    texto_despues = texto_completo[match_inicio.end():]
    match_siguiente = re.search(patron_siguiente, texto_despues)

    if match_siguiente:
        fin = match_inicio.end() + match_siguiente.start()
    else:
        fin = len(texto_completo)

    return texto_completo[inicio:fin].strip()


def mostrar_titulos(texto_ideas):
    """Muestra los titulos de las 13 ideas de forma numerada."""
    print("\n" + "=" * 60)
    print("         13 IDEAS GENERADAS")
    print("=" * 60)

    # Buscar todas las lineas con IDEA # y titulo
    patron = r"###\s*IDEA\s*#?(\d+)\s*[:\-]\s*(.+)"
    matches = re.findall(patron, texto_ideas)

    if matches:
        for num, titulo in matches:
            print(f"  [{num:>2}] {titulo.strip()}")
    else:
        # Fallback: buscar por lineas que contengan "IDEA"
        lineas = texto_ideas.split("\n")
        for linea in lineas:
            if "IDEA" in linea and "###" in linea:
                print(f"  {linea.strip().replace('###', '').strip()}")

    print("=" * 60)


def obtener_eleccion():
    """Pide al usuario que elija una idea (1-13)."""
    while True:
        try:
            print("\n>> Elige el numero de la idea para desarrollar (1-13): ", end="")
            eleccion = int(input().strip())
            if 1 <= eleccion <= 13:
                return eleccion
            else:
                print("  [!] Por favor ingresa un numero entre 1 y 13.")
        except ValueError:
            print("  [!] Entrada invalida. Ingresa un numero.")
        except EOFError:
            print("\n[!] No se pudo leer entrada. Usando idea 1 por defecto.")
            return 1


# ============================================================
# FLUJO PRINCIPAL
# ============================================================

def main():
    print("\n" + "=" * 60)
    print("  GENERADOR DE VIDEOS - REGIONAL MEXICANO")
    print("  'La Noche Mas Peligrosa de un Cantante'")
    print("=" * 60)

    # Crear carpeta output si no existe
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Crear cliente
    print("\n[*] Conectando con la API de Anthropic...")
    client = crear_cliente()
    print("  [OK] Conexion establecida.")

    # ========================================
    # PARTE 1: Generar 13 ideas
    # ========================================
    print("\n" + "-" * 60)
    print("  PARTE 1: Generando 13 ideas virales...")
    print("-" * 60)
    print("  Esto puede tomar 1-2 minutos...")

    resultado_parte1 = llamar_claude(client, PROMPT_PARTE_1)

    if not resultado_parte1:
        print("[ERROR] No se recibio respuesta de Claude en la Parte 1.")
        sys.exit(1)

    guardar_archivo("parte1_ideas.md", resultado_parte1)
    mostrar_titulos(resultado_parte1)

    # ========================================
    # ELECCION DEL USUARIO
    # ========================================
    eleccion = obtener_eleccion()
    print(f"\n  [OK] Idea #{eleccion} seleccionada.")

    # Extraer el bloque de la idea elegida
    idea_elegida = extraer_idea(resultado_parte1, eleccion)

    if not idea_elegida:
        print(f"[ERROR] No se pudo extraer la idea #{eleccion} del texto generado.")
        print("  Revisa el archivo output/parte1_ideas.md manualmente.")
        sys.exit(1)

    print(f"  [OK] Bloque de idea extraido ({len(idea_elegida)} caracteres).")

    # ========================================
    # PARTE 2: Generar guion
    # ========================================
    print("\n" + "-" * 60)
    print("  PARTE 2: Generando guion narrado completo...")
    print("-" * 60)
    print("  Esto puede tomar 1-2 minutos...")

    prompt_parte2 = PROMPT_PARTE_2_TEMPLATE.replace("{IDEA_ELEGIDA}", idea_elegida)
    resultado_parte2 = llamar_claude(client, prompt_parte2)

    if not resultado_parte2:
        print("[ERROR] No se recibio respuesta de Claude en la Parte 2.")
        sys.exit(1)

    guardar_archivo("parte2_guion.md", resultado_parte2)
    print(f"  [OK] Guion generado ({len(resultado_parte2.split())} palabras aprox.)")

    # ========================================
    # PARTE 3: Produccion (imagenes, miniatura, shorts, SEO)
    # ========================================
    print("\n" + "-" * 60)
    print("  PARTE 3: Generando assets de produccion...")
    print("-" * 60)
    print("  Esta parte puede requerir multiples llamadas...")

    prompt_parte3 = PROMPT_PARTE_3_TEMPLATE.replace("{GUION_COMPLETO}", resultado_parte2)
    resultado_parte3 = llamar_claude(client, prompt_parte3)

    if not resultado_parte3:
        print("[ERROR] No se recibio respuesta de Claude en la Parte 3.")
        sys.exit(1)

    resultado_acumulado = resultado_parte3
    intentos = 1
    max_continuaciones = 10

    # Verificar si necesita continuacion
    while intentos < max_continuaciones:
        # Verificar si la produccion esta completa
        if "Producción completa" in resultado_parte3 or "Produccion completa" in resultado_parte3:
            print("  [OK] Produccion completa detectada.")
            break

        # Verificar si pide continuar
        if "CONTINUAR" in resultado_parte3 or "continuar" in resultado_parte3.lower():
            intentos += 1
            print(f"  [>>] Enviando CONTINUAR ({intentos}/{max_continuaciones})...")

            # Construir conversacion con historial para continuacion
            mensajes_continuacion = [
                {"role": "user", "content": prompt_parte3},
                {"role": "assistant", "content": resultado_acumulado},
                {"role": "user", "content": "CONTINUAR"}
            ]

            resultado_parte3 = llamar_claude(client, None, mensajes_previos=mensajes_continuacion)

            if not resultado_parte3:
                print("  [!] No se recibio respuesta en continuacion. Guardando lo obtenido.")
                break

            resultado_acumulado += "\n\n" + resultado_parte3
        else:
            # No pide continuar y no dice "Produccion completa" - asumir que termino
            print("  [OK] Respuesta completa (sin indicador de continuacion).")
            break

    if intentos >= max_continuaciones:
        print(f"  [!] Se alcanzo el maximo de {max_continuaciones} continuaciones.")

    guardar_archivo("parte3_produccion.md", resultado_acumulado)

    # ========================================
    # RESUMEN FINAL
    # ========================================
    print("\n" + "=" * 60)
    print("  PROCESO COMPLETADO")
    print("=" * 60)
    print(f"\n  Archivos generados en la carpeta '{OUTPUT_DIR}/':")
    print(f"    - output/parte1_ideas.md      ({len(resultado_parte1)} caracteres)")
    print(f"    - output/parte2_guion.md      ({len(resultado_parte2)} caracteres)")
    print(f"    - output/parte3_produccion.md ({len(resultado_acumulado)} caracteres)")
    print(f"\n  Idea seleccionada: #{eleccion}")
    print(f"  Continuaciones Parte 3: {intentos}")
    print("\n  El video esta listo para armarse.")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()

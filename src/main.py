#!/usr/bin/env python3
"""
ALERTA AEROPUERTO VENEZUELA - VERSIÓN INTERACTIVA
Simulador de Control Fronterizo - Teoría de Grafos
¡AHORA TÚ TOMAS LAS DECISIONES!
"""

import sys
import os
import time
import random

# ============================================================================
# CONFIGURACIÓN DE IMPORTS
# ============================================================================

# Configurar path para imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# Intentar importar Rich para interfaz bonita
try:
    from rich.console import Console
    from rich.panel import Panel
    import pyfiglet
    RICH_DISPONIBLE = True
except ImportError:
    RICH_DISPONIBLE = False
    print("[AVISO] Rich no está instalado. Instala con: pip install rich pyfiglet")

# Intentar importar nuestro sistema de grafos
try:
    from src.core.graph_system import (
        GrafoVuelo, 
        GeneradorVuelosRapido,
        TipoPatron
    )
    from src.core.passenger import GeneradorPasajerosVenezolanos, TipoPasajero
    GRAFOS_DISPONIBLE = True
except ImportError as e:
    GRAFOS_DISPONIBLE = False
    print(f"[AVISO] Sistema de grafos no disponible: {e}")

# Crear consola
console = Console() if RICH_DISPONIBLE else None

# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================

def limpiar_pantalla():
    """Limpia la pantalla de la terminal"""
    os.system('cls' if os.name == 'nt' else 'clear')

def mostrar_progreso(paso, total, mensaje):
    """Muestra una barra de progreso"""
    porcentaje = (paso / total) * 100
    barra = "█" * int(porcentaje / 5) + "░" * (20 - int(porcentaje / 5))
    print(f"  [{barra}] {porcentaje:.0f}% - {mensaje}")

def pausa(mensaje="Presione Enter para continuar..."):
    """Pausa la ejecución"""
    input(f"\n👉 {mensaje}")

def pedir_decision():
    """Pide al jugador que tome una decisión"""
    print(f"\n\033[93m🤔 ¿QUÉ DECIDES?\033[0m")
    print("  \033[92m[1] ✅ APROBAR\033[0m - Pasar al siguiente")
    print("  \033[93m[2] 🔍 INVESTIGAR MÁS\033[0m - Ver información adicional")
    print("  \033[91m[3] 🚨 DETENER\033[0m - Revisión especial")
    print("  \033[94m[4] 📊 VER ANÁLISIS DEL GRAFO\033[0m - Información técnica")
    
    while True:
        try:
            opcion = input("\n\033[95m👉 Tu decisión (1-4): \033[0m")
            opcion = int(opcion)
            
            if 1 <= opcion <= 4:
                return opcion
            else:
                print("\033[91m❌ Opción inválida. Debe ser entre 1 y 4.\033[0m")
        except ValueError:
            print("\033[91m❌ Ingrese un número válido.\033[0m")

def mostrar_herramientas_investigacion(pasajero, vuelo):
    """Muestra herramientas de investigación adicional"""
    print(f"\n\033[96m🔍 HERRAMIENTAS DE INVESTIGACIÓN DISPONIBLES:\033[0m")
    print("\033[90m" + "-"*50 + "\033[0m")
    
    herramientas = [
        ("1", "📄 Ver historial completo de viajes"),
        ("2", "💰 Análisis financiero detallado (CONAPRE)"),
        ("3", "🔗 Mapa completo de conexiones"),
        ("4", "⚠️  Consultar listas de vigilancia"),
        ("5", "📋 Volver al resumen principal")
    ]
    
    for num, desc in herramientas:
        print(f"  {num}. {desc}")
    
    while True:
        try:
            opcion = input("\n\033[95m👉 Seleccione herramienta (1-5): \033[0m")
            opcion = int(opcion)
            
            if opcion == 1:
                print(f"\n\033[93m📅 HISTORIAL DE VIAJES:\033[0m")
                if pasajero.historial_viajes:
                    for viaje in pasajero.historial_viajes[:5]:  # Mostrar últimos 5
                        print(f"  • {viaje.get('fecha', 'N/A')}: {viaje.get('destino', 'N/A')} "
                              f"({viaje.get('motivo', 'N/A')})")
                else:
                    print("  • Sin historial de viajes registrado")
                input("\n\033[90mPresione Enter para continuar...\033[0m")
                
            elif opcion == 2:
                print(f"\n\033[93m💰 ANÁLISIS FINANCIERO DETALLADO:\033[0m")
                dec = pasajero.declaracion_conapre
                print(f"  • Efectivo USD: ${dec.efectivo_usd:,.2f}")
                print(f"  • Efectivo EUR: €{dec.efectivo_eur:,.2f}")
                print(f"  • Cheques de viajero: ${dec.cheques_viajero:,.2f}")
                print(f"  • Oro: {dec.oro_gramos}g")
                print(f"  • Diamantes: {dec.diamantes_quilates}q")
                print(f"  • Total equivalente USD: ${dec.total_divisas():,.2f}")
                
                requiere = dec.requiere_declaracion()
                print(f"  • Requiere declaración CONAPRE: {'✅ SÍ' if requiere else '❌ NO'}")
                print(f"  • Declaración presentada: {'✅ SÍ' if dec.declarado else '❌ NO'}")
                
                if dec.declarado and dec.numero_declaracion:
                    print(f"  • N° Declaración: {dec.numero_declaracion}")
                
                tiene_exceso, detalles = dec.tiene_exceso()
                if tiene_exceso:
                    print(f"  • \033[91mEXCESOS DETECTADOS:\033[0m")
                    for detalle in detalles:
                        print(f"     • {detalle}")
                
                input("\n\033[90mPresione Enter para continuar...\033[0m")
                
            elif opcion == 3:
                print(f"\n\033[93m🔗 MAPA DE CONEXIONES:\033[0m")
                grado = vuelo.grafo.degree(pasajero.id)
                vecinos = list(vuelo.grafo.neighbors(pasajero.id))
                
                print(f"  • Grado del vértice: {grado} conexiones")
                print(f"  • Pasajeros conectados: {len(vecinos)}")
                
                if vecinos:
                    print(f"  • Primeros 3 contactos:")
                    for i, vecino_id in enumerate(vecinos[:3]):
                        vecino = vuelo.pasajeros.get(vecino_id)
                        if vecino:
                            datos = vuelo.grafo.get_edge_data(pasajero.id, vecino_id)
                            tipo = datos.get('tipo', 'Desconocido') if datos else 'Desconocido'
                            print(f"     {i+1}. {vecino.nombre_completo} ({tipo})")
                
                # Información de patrones
                print(f"\n\033[93m📊 ANÁLISIS DE PATRONES:\033[0m")
                if grado == 0:
                    print("  • \033[33mVÉRTICE AISLADO: Sin conexiones detectadas\033[0m")
                elif grado > 8:
                    print("  • \033[33mALTO GRADO: Muchas conexiones (posible coordinador)\033[0m")
                
                input("\n\033[90mPresione Enter para continuar...\033[0m")
                
            elif opcion == 4:
                print(f"\n\033[93m⚠️  CONSULTA DE LISTAS DE VIGILANCIA:\033[0m")
                
                # Simular consulta a bases de datos
                print("  🔍 Consultando SUNACRIP...")
                time.sleep(0.5)
                if pasajero.tiene_criptomonedas:
                    print("  • \033[33mALERTA: Transacciones en criptomonedas detectadas\033[0m")
                else:
                    print("  • ✅ Sin alertas en SUNACRIP")
                
                print("  🔍 Consultando OFAC...")
                time.sleep(0.5)
                if pasajero.es_sospechoso and random.random() < 0.3:
                    print("  • \033[91mALERTA: Coincidencia en listas internacionales\033[0m")
                else:
                    print("  • ✅ Sin coincidencias en OFAC")
                
                print("  🔍 Consultando SEBIN...")
                time.sleep(0.5)
                if pasajero.es_sospechoso:
                    print(f"  • \033[91mALERTA: {pasajero.explicacion_sospecha}\033[0m")
                else:
                    print("  • ✅ Sin observaciones en SEBIN")
                
                input("\n\033[90mPresione Enter para continuar...\033[0m")
                
            elif opcion == 5:
                return  # Volver al menú principal
            else:
                print("\033[91m❌ Opción inválida\033[0m")
                
        except ValueError:
            print("\033[91m❌ Ingrese un número válido\033[0m")

# ============================================================================
# FUNCIONES DE INTERFAZ
# ============================================================================

def mostrar_banner():
    """Muestra el banner inicial del juego"""
    limpiar_pantalla()
    
    if RICH_DISPONIBLE:
        try:
            banner = pyfiglet.figlet_format("ALERTA", font="slant")
            print(f"\033[93m{banner}\033[0m")  # Amarillo
            print("\033[96m" + "="*60 + "\033[0m")  # Cian
            print("\033[96m          AEROPUERTO INTERNACIONAL SIMÓN BOLÍVAR\033[0m")
            print("\033[96m                 MAIQUETÍA - VENEZUELA\033[0m")
            print("\033[96m" + "="*60 + "\033[0m")
        except:
            print("\n" + "="*60)
            print("       ALERTA AEROPUERTO VENEZUELA")
            print("       MAIQUETÍA - SIMULADOR DE CONTROL")
            print("="*60)
    else:
        print("\n" + "="*60)
        print("       ALERTA AEROPUERTO VENEZUELA")
        print("       MAIQUETÍA - SIMULADOR DE CONTROL")
        print("="*60)
    
    print("\n\033[92m🇻🇪 MODO: OFICIAL SAIME - CONTROL MIGRATORIO\033[0m")
    print("\nEres un oficial del Servicio Administrativo de")
    print("Identificación, Migración y Extranjería (SAIME).")
    print("\n\033[93mTU MISIÓN:\033[0m")
    print("1. Controlar el flujo migratorio en Maiquetía")
    print("2. Detectar redes ilícitas usando Teoría de Grafos")
    print("3. Tomar decisiones bajo presión")
    
    print("\n\033[93mCONCEPTOS CLAVE:\033[0m")
    print("• \033[33mVértices:\033[0m Pasajeros")
    print("• \033[33mAristas:\033[0m Conexiones entre pasajeros")
    print("• \033[33mGrafos:\033[0m Redes completas")
    
    print("\n" + "="*60)

def mostrar_menu():
    """Muestra el menú principal"""
    print("\n\033[96mMENÚ PRINCIPAL\033[0m")
    print("\033[90m" + "-"*40 + "\033[0m")
    
    opciones = [
        "\033[93m1.\033[0m NUEVO JUEGO",
        "\033[93m2.\033[0m TUTORIAL",
        "\033[93m3.\033[0m VERIFICAR INSTALACIÓN",
        "\033[93m4.\033[0m SALIR"
    ]
    
    for opcion in opciones:
        print(f"  {opcion}")
    
    print("\033[90m" + "-"*40 + "\033[0m")
    
    while True:
        try:
            seleccion = input("\n\033[95m👉 Seleccione una opción (1-4): \033[0m")
            opcion = int(seleccion)
            
            if 1 <= opcion <= 4:
                return opcion
            else:
                print("\033[91m❌ Opción inválida. Debe ser entre 1 y 4.\033[0m")
        except ValueError:
            print("\033[91m❌ Ingrese un número válido.\033[0m")

def tutorial():
    """Muestra el tutorial del juego"""
    limpiar_pantalla()
    print("\n" + "="*60)
    print("\033[96m🎓 TUTORIAL - TEORÍA DE GRAFOS APLICADA\033[0m")
    print("="*60)
    
    lecciones = [
        ("\033[93m📊 ¿QUÉ ES UN GRAFO?\033[0m", 
         "Un grafo es una red de puntos (vértices) conectados\n"
         "por líneas (aristas).\n"
         "\n\033[90mEn nuestro caso:\033[0m\n"
         "• Vértices = Pasajeros\n"
         "• Aristas = Conexiones entre ellos"),
        
        ("\033[93m🔗 TIPOS DE CONEXIONES\033[0m",
         "• \033[33mMismo vuelo:\033[0m Viajan juntos\n"
         "• \033[33mMismo hotel:\033[0m Se hospedan juntos\n"
         "• \033[33mContactos de emergencia:\033[0m Se conocen\n"
         "• \033[33mTransacciones bancarias:\033[0m Relación financiera"),
        
        ("\033[93m🎯 PATRONES A DETECTAR\033[0m",
         "• \033[32m[FAMILIAS]:\033[0m Todos conectados entre sí (CLIQUE)\n"
         "• \033[31m[REDES SOSPECHOSAS]:\033[0m Un líder con muchos seguidores\n"
         "• \033[33m[AISLADOS]:\033[0m Pasajeros sin conexiones"),
        
        ("\033[93m⚖️ TUS DECISIONES\033[0m",
         "• \033[32m✅ APROBAR:\033[0m Pasajero legítimo\n"
         "• \033[34m🔍 INVESTIGAR:\033[0m Pedir más información\n"
         "• \033[31m🚨 DETENER:\033[0m Pasajero sospechoso"),
        
        ("\033[93m📈 SISTEMA DE PUNTUACIÓN\033[0m",
         "• ✅ Aprobar legítimo: +10 puntos\n"
         "• 🚨 Detener sospechoso: +100 puntos\n"
         "• ❌ Error (falso positivo/negativo): -50 puntos\n"
         "• ⏱️  Eficiencia: Bonus por rapidez\n"
         "• 🧠 Bonus teoría de grafos: Hasta +50 puntos")
    ]
    
    for i, (titulo, contenido) in enumerate(lecciones, 1):
        print(f"\n{titulo}")
        print("\033[90m" + "─"*40 + "\033[0m")
        print(contenido)
        
        if i < len(lecciones):
            pausa(f"Continuar ({i}/{len(lecciones)})...")
            limpiar_pantalla()
            print(f"\n\033[96m🎓 TUTORIAL - Continuación...\033[0m")
            print("\033[90m" + "="*60 + "\033[0m")
    
    pausa("Volver al menú...")

def verificar_instalacion():
    """Verifica las instalaciones necesarias"""
    limpiar_pantalla()
    print("\n" + "="*60)
    print("\033[96m🔧 VERIFICACIÓN DE INSTALACIÓN\033[0m")
    print("="*60)
    
    bibliotecas = [
        ("networkx", "Para teoría de grafos"),
        ("rich", "Para interfaz bonita"),
        ("pyfiglet", "Para banners ASCII"),
        ("matplotlib", "Para gráficos (opcional)"),
        ("numpy", "Para cálculos (opcional)")
    ]
    
    print("\n\033[93m📦 BIBLIOTECAS REQUERIDAS:\033[0m")
    
    for lib, desc in bibliotecas:
        try:
            __import__(lib)
            print(f"  ✅ {lib:15} - {desc}")
        except ImportError:
            print(f"  ❌ {lib:15} - {desc} \033[91m(FALTANTE)\033[0m")
    
    print("\n\033[93m🐍 INFORMACIÓN DEL SISTEMA:\033[0m")
    print(f"  • Python: {sys.version.split()[0]}")
    print(f"  • Sistema: {os.name}")
    
    print("\n\033[93m🔄 COMANDOS DE INSTALACIÓN:\033[0m")
    print("  Si falta alguna biblioteca, ejecuta:")
    print("  \033[90mpip install networkx rich pyfiglet\033[0m")
    
    pausa()

# ============================================================================
# JUEGO PRINCIPAL - VERSIÓN INTERACTIVA
# ============================================================================

def juego_interactivo():
    """Juego interactivo donde el jugador toma decisiones"""
    limpiar_pantalla()
    
    if not GRAFOS_DISPONIBLE:
        print("\n\033[91m❌ Sistema de grafos no disponible\033[0m")
        print("Ejecuta primero: python src\\core\\graph_system.py")
        pausa()
        return
    
    print("\n" + "="*70)
    print("\033[96m🎮 SIMULADOR INTERACTIVO - TÚ DECIDES\033[0m")
    print("="*70)
    
    # Configuración del juego
    print("\n\033[93m⚙️  CONFIGURACIÓN DEL JUEGO:\033[0m")
    print("\033[90m" + "-"*50 + "\033[0m")
    
    print("Seleccione nivel de dificultad:")
    print("  1. 🟢 FÁCIL (15 pasajeros, pocos sospechosos)")
    print("  2. 🟡 MEDIO (25 pasajeros, algunos sospechosos)")
    print("  3. 🔴 DIFÍCIL (35 pasajeros, redes complejas)")
    
    while True:
        try:
            nivel = input("\n\033[95m👉 Nivel (1-3): \033[0m")
            nivel = int(nivel)
            
            if nivel == 1:
                config = {"n_pasajeros": 15, "prob_conexion": 0.1, "nombre": "FÁCIL"}
                break
            elif nivel == 2:
                config = {"n_pasajeros": 25, "prob_conexion": 0.15, "nombre": "MEDIO"}
                break
            elif nivel == 3:
                config = {"n_pasajeros": 35, "prob_conexion": 0.2, "nombre": "DIFÍCIL"}
                break
            else:
                print("\033[91m❌ Nivel inválido\033[0m")
        except ValueError:
            print("\033[91m❌ Ingrese un número válido\033[0m")
    
    print(f"\n\033[92m✅ CONFIGURADO: Nivel {config['nombre']} ({config['n_pasajeros']} pasajeros)\033[0m")
    
    pausa("Comenzar el juego...")
    
    # ========================================================================
    # FASE 1: GENERACIÓN DEL VUELO
    # ========================================================================
    limpiar_pantalla()
    print("\n" + "="*70)
    print("\033[96m🛫 FASE 1: PREPARANDO EL VUELO\033[0m")
    print("="*70)
    
    print("\n\033[93m🚀 INICIALIZANDO SISTEMAS DE CONTROL...\033[0m")
    
    # Simular carga
    for i in range(1, 6):
        mostrar_progreso(i, 5, f"Cargando sistema {i}/5...")
        time.sleep(0.2)
    
    print("\n\033[92m✅ SISTEMAS LISTOS\033[0m")
    
    # Generar el vuelo
    print("\n\033[93m✈️  GENERANDO VUELO AV083 (MAD→CCS)...\033[0m")
    
    try:
        generador_vuelos = GeneradorVuelosRapido()
        vuelo = generador_vuelos.generar_vuelo_rapido(
            codigo_vuelo="AV083",
            origen="MAD",
            n_pasajeros=config["n_pasajeros"],
            probabilidad_conexion=config["prob_conexion"]
        )
        
        print(f"\n\033[92m✅ VUELO LISTO PARA CONTROL\033[0m")
        print(f"  • Pasajeros a bordo: {vuelo.grafo.number_of_nodes()}")
        print(f"  • Conexiones detectadas: {vuelo.grafo.number_of_edges()}")
        
    except Exception as e:
        print(f"\n\033[91m❌ ERROR: {e}\033[0m")
        pausa()
        return
    
    pausa("Iniciar control de pasajeros...")
    
    # ========================================================================
    # FASE 2: CONTROL INTERACTIVO DE PASAJEROS
    # ========================================================================
    limpiar_pantalla()
    print("\n" + "="*70)
    print("\033[96m🛂 FASE 2: CONTROL DE PASAJEROS - TÚ DECIDES\033[0m")
    print("="*70)
    
    print(f"\n\033[93m📍 Terminal Internacional - Maiquetía, Caracas\033[0m")
    print(f"\033[93m⏰ Hora: 22:45 | Vuelo: AV083 | Pasajeros: {vuelo.grafo.number_of_nodes()}\033[0m")
    print(f"\033[93m🎯 Objetivo: Controlar a todos los pasajeros correctamente\033[0m")
    
    # Variables del juego
    total_pasajeros = vuelo.grafo.number_of_nodes()
    pasajeros_procesados = 0
    puntos = 0
    decisiones_correctas = 0
    decisiones_totales = 0
    tiempo_inicio = time.time()
    
    # Lista de pasajeros aleatorizada
    ids_pasajeros = list(vuelo.pasajeros.keys())
    random.shuffle(ids_pasajeros)  # Mezclar para que sea impredecible
    
    # Bucle principal del juego
    for i, id_pasajero in enumerate(ids_pasajeros):
        pasajero = vuelo.pasajeros[id_pasajero]
        
        # Actualizar contadores
        pasajeros_procesados += 1
        decisiones_totales += 1
        
        # Mostrar cabecera
        limpiar_pantalla()
        print("\n" + "="*70)
        print(f"\033[96m🛂 CONTROL DE PASAJEROS - {pasajeros_procesados}/{total_pasajeros}\033[0m")
        print("="*70)
        
        print(f"\n📊 PUNTOS: {puntos} | ✅ CORRECTAS: {decisiones_correctas}/{decisiones_totales-1}")
        
        # Línea separadora
        print("\n\033[90m" + "─"*70 + "\033[0m")
        
        # Mostrar información del pasajero
        print(f"\n\033[93m👤 PASAJERO #{pasajeros_procesados}: {pasajero.nombre_completo}\033[0m")
        print("\033[90m" + "─"*70 + "\033[0m")
        
        # Información básica
        print(f"\n\033[94m📄 DOCUMENTACIÓN BÁSICA:\033[0m")
        print(f"  • Nacionalidad: {pasajero.nacionalidad}")
        print(f"  • Tipo: {pasajero.tipo.value}")
        print(f"  • Pasaporte: {pasajero.pasaporte.numero} ({pasajero.pasaporte.estado.value})")
        
        # Mostrar visa si existe
        if pasajero.visa:
            valida = "✅ VÁLIDA" if pasajero.visa.es_valida() else "❌ VENCIDA"
            print(f"  • Visa: {pasajero.visa.tipo.value} ({valida})")
        
        # Información financiera
        print(f"\n\033[94m💰 INFORMACIÓN FINANCIERA:\033[0m")
        print(f"  • Efectivo declarado: ${pasajero.declaracion_conapre.efectivo_usd:,.2f} USD")
        
        if pasajero.declaracion_conapre.requiere_declaracion():
            estado = "✅ PRESENTADA" if pasajero.declaracion_conapre.declarado else "❌ FALTANTE"
            print(f"  • Declaración CONAPRE: {estado}")
        
        # Análisis de grafos (información clave)
        print(f"\n\033[94m🔗 ANÁLISIS DE CONEXIONES (TEORÍA DE GRAFOS):\033[0m")
        
        grado = vuelo.grafo.degree(pasajero.id)
        print(f"  • Conexiones detectadas: {grado}")
        
        if grado == 0:
            print("  • \033[33m⚠️  VÉRTICE AISLADO: Sin conexiones con otros pasajeros\033[0m")
        elif grado > 8:
            print("  • \033[33m⚠️  ALTO GRADO: Muchas conexiones (analizar cuidadosamente)\033[0m")
        elif grado >= 3:
            # Verificar si son conexiones familiares
            vecinos = list(vuelo.grafo.neighbors(pasajero.id))
            familiares = 0
            for vecino_id in vecinos:
                vecino = vuelo.pasajeros.get(vecino_id)
                if vecino and vecino.apellido.split()[0] == pasajero.apellido.split()[0]:
                    familiares += 1
            
            if familiares >= 2:
                print("  • \033[32m✅ PATRÓN FAMILIAR: Múltiples conexiones con mismo apellido\033[0m")
        
        # Recomendación del sistema (pero oculta al principio)
        if decisiones_totales <= 3:  # Mostrar ayuda en primeros 3 pasajeros
            try:
                analisis = vuelo.analizar_pasajero_rapido(id_pasajero)
                if "recomendacion" in analisis["analisis_grafo"]:
                    rec = analisis["analisis_grafo"]["recomendacion"]
                    print(f"\n\033[94m💡 AYUDA (solo primeros 3 pasajeros):\033[0m")
                    print(f"  Sistema recomienda: {rec['decision']} ({rec['confianza']}% confianza)")
            except:
                pass
        
        # Pedir decisión al jugador
        decision_opcion = pedir_decision()
        
        # Procesar decisión
        if decision_opcion == 1:  # APROBAR
            decision = "APROBAR"
            print(f"\n\033[92m✅ DECIDES: APROBAR\033[0m")
            
            # Verificar si es correcto
            if not pasajero.es_sospechoso and pasajero.tiene_documentos_validos:
                puntos += 10
                decisiones_correctas += 1
                print(f"\033[92m✅ CORRECTO: +10 puntos (pasajero legítimo)\033[0m")
            else:
                puntos -= 50
                print(f"\033[91m❌ ERROR: -50 puntos")
                if pasajero.es_sospechoso:
                    print(f"   Razón: Pasajero era sospechoso - {pasajero.explicacion_sospecha}\033[0m")
                else:
                    print(f"   Razón: Documentación inválida\033[0m")
        
        elif decision_opcion == 2:  # INVESTIGAR
            print(f"\n\033[93m🔍 DECIDES: INVESTIGAR MÁS\033[0m")
            
            # Mostrar herramientas de investigación
            tiempo_extra = mostrar_herramientas_investigacion(pasajero, vuelo)
            
            # Después de investigar, pedir decisión final
            print(f"\n\033[93m🔍 INVESTIGACIÓN COMPLETADA. ¿DECISIÓN FINAL?\033[0m")
            decision_opcion = pedir_decision()
            
            # Reprocesar con posible penalización por tiempo
            puntos -= 5  # Penalización por tiempo extra
            
            if decision_opcion == 1:  # APROBAR después de investigar
                decision = "APROBAR"
                print(f"\n\033[92m✅ DECIDES: APROBAR (después de investigación)\033[0m")
                
                if not pasajero.es_sospechoso and pasajero.tiene_documentos_validos:
                    puntos += 8  # Menos puntos por tiempo extra
                    decisiones_correctas += 1
                    print(f"\033[92m✅ CORRECTO: +8 puntos\033[0m")
                else:
                    puntos -= 45  # Menos penalización porque investigó
                    print(f"\033[91m❌ ERROR: -45 puntos")
                    if pasajero.es_sospechoso:
                        print(f"   Razón: Pasajero era sospechoso\033[0m")
                    else:
                        print(f"   Razón: Documentación inválida\033[0m")
                        
            elif decision_opcion == 3:  # DETENER después de investigar
                decision = "DETENER"
                print(f"\n\033[91m🚨 DECIDES: DETENER (después de investigación)\033[0m")
                
                if pasajero.es_sospechoso or not pasajero.tiene_documentos_validos:
                    puntos += 95  # Más puntos por investigación previa
                    decisiones_correctas += 1
                    print(f"\033[92m✅ CORRECTO: +95 puntos")
                    if pasajero.es_sospechoso:
                        print(f"   Razón: {pasajero.explicacion_sospecha}\033[0m")
                    else:
                        print(f"   Razón: Documentación inválida\033[0m")
                else:
                    puntos -= 45  # Menos penalización porque investigó
                    print(f"\033[91m❌ ERROR: -45 puntos (pasajero legítimo)\033[0m")
            
            else:  # Volvió a investigar o ver análisis
                print(f"\n\033[93m↩️  Continuando análisis...\033[0m")
                # Restar un intento ya que no tomó decisión
                decisiones_totales -= 1
                continue
        
        elif decision_opcion == 3:  # DETENER
            decision = "DETENER"
            print(f"\n\033[91m🚨 DECIDES: DETENER\033[0m")
            
            # Verificar si es correcto
            if pasajero.es_sospechoso or not pasajero.tiene_documentos_validos:
                puntos += 100
                decisiones_correctas += 1
                print(f"\033[92m✅ CORRECTO: +100 puntos")
                if pasajero.es_sospechoso:
                    print(f"   Razón: {pasajero.explicacion_sospecha}\033[0m")
                else:
                    print(f"   Razón: Documentación inválida\033[0m")
            else:
                puntos -= 50
                print(f"\033[91m❌ ERROR: -50 puntos (pasajero era legítimo)\033[0m")
        
        elif decision_opcion == 4:  # VER ANÁLISIS DEL GRAFO
            print(f"\n\033[94m📊 ANÁLISIS TÉCNICO DEL GRAFO:\033[0m")
            print("\033[90m" + "-"*50 + "\033[0m")
            
            # Mostrar información técnica
            print(f"  • ID del vértice: {pasajero.id}")
            print(f"  • Grado: {grado}")
            
            vecinos = list(vuelo.grafo.neighbors(pasajero.id))
            if vecinos:
                print(f"  • Vecinos directos: {len(vecinos)}")
                print(f"  • Primeros vecinos:")
                for j, vecino_id in enumerate(vecinos[:3]):
                    vecino = vuelo.pasajeros.get(vecino_id)
                    if vecino:
                        datos = vuelo.grafo.get_edge_data(pasajero.id, vecino_id)
                        tipo = datos.get('tipo', 'Desconocido') if datos else 'Desconocido'
                        print(f"     {j+1}. {vecino.nombre_completo} - {tipo}")
            
            # Información de componentes conexas
            for componente in nx.connected_components(vuelo.grafo):
                if pasajero.id in componente:
                    print(f"  • Componente conexa: {len(componente)} personas")
                    break
            
            pausa("Continuar...")
            
            # Restar un intento ya que no tomó decisión
            decisiones_totales -= 1
            continue
        
        # Pausa antes de siguiente pasajero
        if i < len(ids_pasajeros) - 1:
            pausa(f"Pasajero {pasajeros_procesados+1}/{total_pasajeros}...")
    
    # ========================================================================
    # FASE 3: RESULTADOS FINALES
    # ========================================================================
    limpiar_pantalla()
    print("\n" + "="*70)
    print("\033[96m🏁 FASE 3: RESULTADOS FINALES\033[0m")
    print("="*70)
    
    # Calcular tiempo
    tiempo_total = time.time() - tiempo_inicio
    minutos = int(tiempo_total // 60)
    segundos = int(tiempo_total % 60)
    
    # Calcular eficiencia
    eficiencia = (decisiones_correctas / max(1, decisiones_totales)) * 100
    
    print(f"\n\033[93m⏱️  TIEMPO TOTAL: {minutos}:{segundos:02d} minutos\033[0m")
    print(f"\n📊 ESTADÍSTICAS FINALES:")
    print(f"  • Pasajeros procesados: {pasajeros_procesados}")
    print(f"  • Decisiones tomadas: {decisiones_totales}")
    print(f"  • Decisiones correctas: {decisiones_correctas}")
    print(f"  • Eficiencia: {eficiencia:.1f}%")
    print(f"  • Puntos base: {puntos}")
    
    # Bonus por teoría de grafos
    bonus_grafos = 0
    
    # Bonus por detectar vértices aislados sospechosos
    aislados_sospechosos = 0
    for p in vuelo.pasajeros.values():
        if vuelo.grafo.degree(p.id) == 0 and p.es_sospechoso:
            aislados_sospechosos += 1
    
    if aislados_sospechosos > 0:
        bonus = aislados_sospechosos * 15
        bonus_grafos += bonus
        print(f"  • \033[92m✨ BONUS Vértices aislados: +{bonus} puntos\033[0m")
    
    # Bonus por detectar redes (cliques de sospechosos)
    cliques_sospechosos = 0
    try:
        for patron in vuelo.patrones_detectados.get(TipoPatron.CLIQUE_FAMILIAR, []):
            if any(p in vuelo.pasajeros and vuelo.pasajeros[p].es_sospechoso for p in patron.get("nodos", [])):
                cliques_sospechosos += 1
    except:
        pass
    
    if cliques_sospechosos > 0:
        bonus = cliques_sospechosos * 25
        bonus_grafos += bonus
        print(f"  • \033[92m✨ BONUS Redes detectadas: +{bonus} puntos\033[0m")
    
    # Bonus por eficiencia
    if eficiencia > 90:
        bonus_eficiencia = 50
    elif eficiencia > 80:
        bonus_eficiencia = 30
    elif eficiencia > 70:
        bonus_eficiencia = 15
    else:
        bonus_eficiencia = 0
    
    if bonus_eficiencia > 0:
        bonus_grafos += bonus_eficiencia
        print(f"  • \033[92m✨ BONUS Eficiencia: +{bonus_eficiencia} puntos\033[0m")
    
    # Puntos totales
    puntos_totales = puntos + bonus_grafos
    
    print(f"\n\033[93m💰 PUNTUACIÓN FINAL:\033[0m")
    print(f"  • Puntos juego: {puntos}")
    print(f"  • Bonus teoría de grafos: +{bonus_grafos}")
    print(f"  • \033[92mTOTAL: {puntos_totales} puntos\033[0m")
    
    # Rango final
    print(f"\n\033[93m🏆 RANGO FINAL:\033[0m")
    
    if puntos_totales >= 300:
        print(f"  • \033[95m💎 MAESTRO DE GRAFOS\033[0m - Dominio total de teoría de grafos")
        print(f"  • Habilidad: Puede detectar patrones complejos intuitivamente")
    elif puntos_totales >= 200:
        print(f"  • \033[94m🔍 DETECTIVE EXPERTO\033[0m - Excelente análisis de conexiones")
        print(f"  • Habilidad: Identifica redes criminales con precisión")
    elif puntos_totales >= 100:
        print(f"  • \033[92m🛡️  OFICIAL COMPETENTE\033[0m - Buen manejo de controles")
        print(f"  • Habilidad: Balancea eficiencia y seguridad adecuadamente")
    elif puntos_totales >= 0:
        print(f"  • \033[93m👮 AGENTE NOVATO\033[0m - En proceso de aprendizaje")
        print(f"  • Habilidad: Requiere más práctica con análisis de grafos")
    else:
        print(f"  • \033[91m⚠️  EN ENTRENAMIENTO\033[0m - Necesita reforzar conceptos")
        print(f"  • Habilidad: Debe estudiar más teoría de grafos")
    
    # Mostrar lo que se detectó realmente
    print(f"\n\033[93m🔍 REALIDAD DEL VUELO:\033[0m")
    print("\033[90m" + "-"*50 + "\033[0m")
    
    sospechosos_reales = [p for p in vuelo.pasajeros.values() if p.es_sospechoso]
    print(f"  • Pasajeros sospechosos reales: {len(sospechosos_reales)}")
    
    if sospechosos_reales:
        print(f"  • Redes criminales en el vuelo:")
        redes = {}
        for p in sospechosos_reales:
            if p.red_criminal:
                redes[p.red_criminal] = redes.get(p.red_criminal, 0) + 1
        
        for red, cantidad in redes.items():
            print(f"     • {red}: {cantidad} miembros")
    
    # Lección final de teoría de grafos
    print(f"\n\033[93m🎓 LO QUE APRENDISTE (TEORÍA DE GRAFOS):\033[0m")
    
    lecciones = [
        "• \033[94mVértices aislados\033[0m pueden indicar 'mulas' independientes",
        "• \033[94mAlto grado\033[0m puede señalar coordinadores de red",
        "• \033[94mCliques\033[0m suelen ser familias o grupos muy unidos",
        "• \033[94mPatrones de estrella\033[0m sugieren jerarquías sospechosas",
        "• \033[94mAnálisis de conexiones\033[0m revela estructuras ocultas"
    ]
    
    for leccion in lecciones:
        print(f"  {leccion}")
    
    print(f"\n\033[96m" + "="*70 + "\033[0m")
    print(f"\033[96m✅ JUEGO COMPLETADO - ¡BUEN TRABAJO!\033[0m")
    print(f"\033[96m" + "="*70 + "\033[0m")
    
    pausa("Volver al menú principal...")

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """Función principal del programa"""
    
    # Verificar Python 3
    if sys.version_info < (3, 6):
        print("\033[91m❌ Se requiere Python 3.6 o superior\033[0m")
        sys.exit(1)
    
    # Importar networkx aquí para evitar error en menú
    try:
        import networkx as nx
    except ImportError:
        print("\n\033[91m❌ NetworkX no está instalado. Ejecuta: pip install networkx\033[0m")
        pausa()
        return
    
    while True:
        try:
            mostrar_banner()
            opcion = mostrar_menu()
            
            if opcion == 1:
                juego_interactivo()
            elif opcion == 2:
                tutorial()
            elif opcion == 3:
                verificar_instalacion()
            elif opcion == 4:
                limpiar_pantalla()
                print("\n" + "="*60)
                print("\033[96m👋 ¡GRACIAS POR JUGAR!\033[0m")
                print("="*60)
                print("\n\033[93mProyecto: Alerta Aeropuerto Venezuela\033[0m")
                print("Materia: Teoría de Grafos")
                print("Características:")
                print("  • Sistema de pasajeros venezolanos realistas")
                print("  • Teoría de grafos aplicada a control fronterizo")
                print("  • Detección de patrones (cliques, estrellas, etc.)")
                print("  • Toma de decisiones interactiva")
                print("\n\033[90mDesarrollado con Python y NetworkX\033[0m")
                print("="*60 + "\n")
                break
                
        except KeyboardInterrupt:
            print("\n\n\033[93m⚠️  Juego interrumpido por el usuario.\033[0m")
            break
        except Exception as e:
            print(f"\n\033[91m❌ Error inesperado: {e}\033[0m")
            import traceback
            traceback.print_exc()
            pausa()

if __name__ == "__main__":
    main()
"""
Sistema de grafos para el simulador de control fronterizo
Implementa teoría de grafos para detectar patrones sospechosos
VERSIÓN OPTIMIZADA - Más rápida
"""

import networkx as nx
import matplotlib.pyplot as plt
from typing import Dict, List, Set, Tuple, Optional, Any
import random
from enum import Enum
from dataclasses import dataclass, field
import json
import datetime
import itertools  # ✅ Añadido para combinaciones más eficientes

# Importar nuestro sistema de pasajeros
try:
    from .passenger import Pasajero, TipoConexion, GeneradorPasajerosVenezolanos
except ImportError:
    # Para pruebas independientes
    from passenger import Pasajero, TipoConexion, GeneradorPasajerosVenezolanos

# ============================================================================
# TIPOS DE PATRONES QUE PODEMOS DETECTAR
# ============================================================================

class TipoPatron(Enum):
    """Patrones de grafos que podemos detectar"""
    CLIQUE_FAMILIAR = "Clique Familiar"  # Familia completa
    ESTRELLA_SOSPECHOSA = "Estrella Sospechosa"  # Un coordinador con muchas conexiones
    CICLO_CERRADO = "Ciclo Cerrado"  # Red cerrada (posible tráfico)
    BIPARTITO_SOSPECHOSO = "Bipartito Sospechoso"  # Compartición recursos
    VERTICE_AISLADO = "Vértice Aislado"  # Pasajero sin conexiones
    PUENTE_CRITICO = "Puente Crítico"  # Conexión importante
    COMPONENTE_DESCONECTADO = "Componente Desconectado"  # Grupo aislado

# ============================================================================
# CLASE PRINCIPAL: GRAFO DE VUELO - VERSIÓN OPTIMIZADA
# ============================================================================

@dataclass
class GrafoVuelo:
    """
    Representa un vuelo completo como un grafo
    Vértices: Pasajeros
    Aristas: Conexiones entre pasajeros
    VERSIÓN OPTIMIZADA para mayor velocidad
    """
    
    # Identificación
    codigo_vuelo: str
    origen: str
    destino: str = "CCS"  # Maiquetía por defecto
    fecha: str = ""
    
    # Estructura del grafo
    grafo: nx.Graph = field(default_factory=nx.Graph)
    pasajeros: Dict[str, Pasajero] = field(default_factory=dict)
    
    # Métricas del grafo
    metricas: Dict[str, Any] = field(default_factory=dict)
    patrones_detectados: Dict[TipoPatron, List] = field(default_factory=dict)
    
    # ========================================================================
    # MÉTODOS BÁSICOS
    # ========================================================================
    
    def agregar_pasajero(self, pasajero: Pasajero):
        """Agrega un pasajero al grafo"""
        self.pasajeros[pasajero.id] = pasajero
        self.grafo.add_node(
            pasajero.id,
            nombre=pasajero.nombre_completo,
            nacionalidad=pasajero.nacionalidad,
            tipo=pasajero.tipo.value,
            riesgo=pasajero.riesgo_nivel,
            sospechoso=pasajero.es_sospechoso,
            red_criminal=pasajero.red_criminal
        )
    
    def conectar_pasajeros(self, id1: str, id2: str, tipo: TipoConexion, peso: int = 1, detalle: str = ""):
        """Crea una conexión entre dos pasajeros"""
        if id1 in self.pasajeros and id2 in self.pasajeros:
            # Agregar al grafo de NetworkX
            self.grafo.add_edge(
                id1, id2,
                tipo=tipo.value,
                peso=peso,
                detalle=detalle
            )
            
            # Actualizar conexiones en los objetos Pasajero
            self.pasajeros[id1].agregar_conexion(id2, tipo, peso, detalle)
            self.pasajeros[id2].agregar_conexion(id1, tipo, peso, detalle)
    
    def eliminar_conexion(self, id1: str, id2: str):
        """Elimina una conexión entre pasajeros"""
        if self.grafo.has_edge(id1, id2):
            self.grafo.remove_edge(id1, id2)
            
            if id1 in self.pasajeros:
                self.pasajeros[id1].eliminar_conexion(id2)
            if id2 in self.pasajeros:
                self.pasajeros[id2].eliminar_conexion(id1)
    
    def obtener_pasajero(self, id_pasajero: str) -> Optional[Pasajero]:
        """Obtiene un pasajero por su ID"""
        return self.pasajeros.get(id_pasajero)
    
    def obtener_vecinos(self, id_pasajero: str) -> List[str]:
        """Obtiene los vecinos (conexiones) de un pasajero"""
        if id_pasajero in self.grafo:
            return list(self.grafo.neighbors(id_pasajero))
        return []
    
    # ========================================================================
    # ANÁLISIS DE GRAFOS - MÉTRICAS BÁSICAS (OPTIMIZADAS)
    # ========================================================================
    
    def calcular_metricas(self):
        """Calcula métricas del grafo de forma eficiente"""
        
        n_nodos = self.grafo.number_of_nodes()
        n_aristas = self.grafo.number_of_edges()
        
        # Métricas básicas optimizadas
        self.metricas = {
            "n_nodos": n_nodos,
            "n_aristas": n_aristas,
            "densidad": (2 * n_aristas) / (n_nodos * (n_nodos - 1)) if n_nodos > 1 else 0,
            "es_conexo": nx.is_connected(self.grafo) if n_nodos > 0 else True,
        }
        
        # Solo calcular métricas complejas si es necesario
        if n_nodos <= 50:  # Para grafos pequeños
            if self.metricas["es_conexo"]:
                try:
                    self.metricas["diametro"] = nx.diameter(self.grafo)
                    self.metricas["radio"] = nx.radius(self.grafo)
                except:
                    self.metricas["diametro"] = 0
                    self.metricas["radio"] = 0
            else:
                self.metricas["diametro"] = float('inf')
                self.metricas["radio"] = float('inf')
        
        # Componentes conexas (siempre necesario)
        self.metricas["n_componentes"] = nx.number_connected_components(self.grafo)
        
        # Distribución de grados optimizada
        grados = dict(self.grafo.degree())
        if grados:
            self.metricas["grado_promedio"] = sum(grados.values()) / len(grados)
            self.metricas["grado_maximo"] = max(grados.values())
            self.metricas["grado_minimo"] = min(grados.values())
        else:
            self.metricas["grado_promedio"] = 0
            self.metricas["grado_maximo"] = 0
            self.metricas["grado_minimo"] = 0
        
        return self.metricas
    
    # ========================================================================
    # DETECCIÓN DE PATRONES - ALGORITMOS OPTIMIZADOS
    # ========================================================================
    
    def detectar_patrones(self, modo_rapido: bool = True):
        """Ejecuta algoritmos de detección de patrones (modo rápido por defecto)"""
        self.patrones_detectados = {}
        
        # 1. Detectar vértices aislados (muy rápido)
        self._detectar_vertices_aislados()
        
        # 2. Detectar componentes sospechosas
        self._detectar_componentes_sospechosas()
        
        # 3. Detectar patrones de estrella
        self._detectar_estrellas()
        
        if not modo_rapido and self.grafo.number_of_nodes() <= 30:
            # Solo ejecutar algoritmos pesados para grafos pequeños
            # 4. Detectar cliques (familias)
            self._detectar_cliques_optimizado()
            
            # 5. Detectar puentes críticos
            self._detectar_puentes()
            
            # 6. Detectar ciclos pequeños
            self._detectar_ciclos_pequenos()
        else:
            # Modo rápido: solo patrones esenciales
            self.patrones_detectados[TipoPatron.CLIQUE_FAMILIAR] = []
            self.patrones_detectados[TipoPatron.PUENTE_CRITICO] = []
            self.patrones_detectados[TipoPatron.CICLO_CERRADO] = []
        
        return self.patrones_detectados
    
    def _detectar_cliques_optimizado(self):
        """Detecta cliques de forma optimizada (solo tamaños 3-4)"""
        cliques = []
        nodos = list(self.grafo.nodes())
        n_nodos = len(nodos)
        
        # Solo buscar cliques de tamaño 3 y 4 (lo más común)
        for tamano in [3, 4]:
            if n_nodos < tamano:
                continue
                
            # Combinaciones de nodos de tamaño 'tamano'
            for combo in itertools.combinations(nodos, tamano):
                # Verificar rápidamente si es clique
                es_clique = True
                for i in range(tamano):
                    for j in range(i + 1, tamano):
                        if not self.grafo.has_edge(combo[i], combo[j]):
                            es_clique = False
                            break
                    if not es_clique:
                        break
                
                if es_clique:
                    # Verificar si es familia
                    es_familia = self._es_posible_familia(list(combo))
                    
                    cliques.append({
                        "nodos": list(combo),
                        "tamano": tamano,
                        "es_familia": es_familia,
                        "tipo": "CLIQUE_FAMILIAR" if es_familia else "CLIQUE_GENERAL",
                        "explicacion": f"Grupo completamente conectado de {tamano} personas"
                    })
        
        # Limitar a máximo 5 cliques
        cliques = cliques[:5]
        self.patrones_detectados[TipoPatron.CLIQUE_FAMILIAR] = cliques
        return cliques
    
    def _es_posible_familia(self, ids_pasajeros: List[str]) -> bool:
        """Determina si un grupo de pasajeros podría ser una familia"""
        if len(ids_pasajeros) < 2:
            return False
        
        # Verificar apellidos comunes (solo primer apellido)
        primer_apellido = None
        for pid in ids_pasajeros[:2]:  # Solo verificar primeros 2
            if pid in self.pasajeros:
                apellido = self.pasajeros[pid].apellido.split()[0]
                if primer_apellido is None:
                    primer_apellido = apellido
                elif apellido != primer_apellido:
                    return False
        
        return True
    
    def _detectar_estrellas(self, umbral_grado: int = 6):  # Reducido para mayor sensibilidad
        """Detecta patrones de estrella de forma optimizada"""
        estrellas = []
        
        for nodo in self.grafo.nodes():
            grado = self.grafo.degree(nodo)
            
            if grado >= umbral_grado:
                vecinos = list(self.grafo.neighbors(nodo))
                
                # Contar conexiones entre vecinos de forma eficiente
                conexiones_entre_vecinos = 0
                # Solo muestrear algunas combinaciones para ahorrar tiempo
                max_comparaciones = min(20, len(vecinos) * 3)
                
                for _ in range(max_comparaciones):
                    if len(vecinos) >= 2:
                        v1, v2 = random.sample(vecinos, 2)
                        if self.grafo.has_edge(v1, v2):
                            conexiones_entre_vecinos += 1
                
                # Si hay pocas conexiones entre vecinos, es una estrella
                proporcion_conexiones = conexiones_entre_vecinos / max_comparaciones if max_comparaciones > 0 else 0
                
                if proporcion_conexiones < 0.3:  # Menos del 30% de conexiones
                    es_sospechoso = self.pasajeros.get(nodo, Pasajero).es_sospechoso
                    
                    estrellas.append({
                        "centro": nodo,
                        "grado": grado,
                        "vecinos": vecinos[:5],  # Solo primeros 5
                        "proporcion_conexiones": proporcion_conexiones,
                        "sospechoso": es_sospechoso,
                        "explicacion": f"Vértice con {grado} conexiones y vecinos poco conectados entre sí"
                    })
        
        # Limitar a máximo 3 estrellas
        estrellas = estrellas[:3]
        self.patrones_detectados[TipoPatron.ESTRELLA_SOSPECHOSA] = estrellas
        return estrellas
    
    def _detectar_vertices_aislados(self):
        """Detecta vértices sin conexiones"""
        aislados = []
        
        for nodo in self.grafo.nodes():
            if self.grafo.degree(nodo) == 0:
                pasajero = self.pasajeros.get(nodo)
                if pasajero:
                    aislados.append({
                        "nodo": nodo,
                        "nombre": pasajero.nombre_completo,
                        "nacionalidad": pasajero.nacionalidad,
                        "sospechoso": pasajero.es_sospechoso,
                        "riesgo": pasajero.riesgo_nivel,
                        "explicacion": "Pasajero sin conexiones detectadas"
                    })
        
        self.patrones_detectados[TipoPatron.VERTICE_AISLADO] = aislados
        return aislados
    
    def _detectar_puentes(self):
        """Detecta puentes (optimizado para grafos no muy grandes)"""
        try:
            if self.grafo.number_of_nodes() > 100:
                # Para grafos grandes, saltar detección de puentes
                self.patrones_detectados[TipoPatron.PUENTE_CRITICO] = []
                return []
            
            puentes = list(nx.bridges(self.grafo))
            
            puentes_detallados = []
            for u, v in puentes[:10]:  # Limitar a 10 puentes
                datos = self.grafo.get_edge_data(u, v)
                tipo = datos.get('tipo', 'Desconocido') if datos else 'Desconocido'
                
                puentes_detallados.append({
                    "u": u,
                    "v": v,
                    "tipo": tipo,
                    "nombre_u": self.pasajeros.get(u, Pasajero).nombre_completo if u in self.pasajeros else u,
                    "nombre_v": self.pasajeros.get(v, Pasajero).nombre_completo if v in self.pasajeros else v,
                    "explicacion": "Conexión crítica del grafo"
                })
            
            self.patrones_detectados[TipoPatron.PUENTE_CRITICO] = puentes_detallados
            return puentes_detallados
            
        except Exception:
            self.patrones_detectados[TipoPatron.PUENTE_CRITICO] = []
            return []
    
    def _detectar_ciclos_pequenos(self, longitud_maxima: int = 4):
        """Detecta ciclos pequeños de forma optimizada"""
        ciclos = []
        
        # Solo para grafos pequeños
        if self.grafo.number_of_nodes() > 30:
            self.patrones_detectados[TipoPatron.CICLO_CERRADO] = []
            return ciclos
        
        try:
            # Método simplificado: buscar caminos que regresen al inicio
            for nodo in list(self.grafo.nodes())[:10]:  # Solo primeros 10 nodos
                vecinos = list(self.grafo.neighbors(nodo))
                
                # Buscar ciclos de longitud 3
                for v1 in vecinos:
                    for v2 in self.grafo.neighbors(v1):
                        if v2 != nodo and self.grafo.has_edge(v2, nodo):
                            ciclo = [nodo, v1, v2]
                            ciclos.append({
                                "ciclo": ciclo,
                                "longitud": 3,
                                "nombres": [self.pasajeros.get(p, Pasajero).nombre_completo for p in ciclo],
                                "explicacion": "Ciclo triangular (red cerrada)"
                            })
                            break
                
                # Limitar resultados
                if len(ciclos) >= 3:
                    break
        except:
            pass
        
        ciclos = ciclos[:3]  # Limitar a 3 ciclos
        self.patrones_detectados[TipoPatron.CICLO_CERRADO] = ciclos
        return ciclos
    
    def _detectar_componentes_sospechosas(self, tamano_minimo: int = 2):
        """Detecta componentes conexas sospechosas de forma eficiente"""
        componentes_sospechosas = []
        
        for componente in nx.connected_components(self.grafo):
            tamano = len(componente)
            
            if tamano >= tamano_minimo:
                # Contar sospechosos en la componente
                n_sospechosos = 0
                sospechosos_ids = []
                
                for pid in list(componente)[:10]:  # Solo verificar primeros 10
                    if pid in self.pasajeros and self.pasajeros[pid].es_sospechoso:
                        n_sospechosos += 1
                        sospechosos_ids.append(pid)
                
                # Si hay sospechosos, marcar como sospechosa
                if n_sospechosos > 0:
                    componentes_sospechosas.append({
                        "componente": list(componente)[:5],  # Solo primeros 5
                        "tamano": tamano,
                        "n_sospechosos": n_sospechosos,
                        "sospechosos": sospechosos_ids[:3],  # Solo primeros 3
                        "explicacion": f"Componente con {n_sospechosos} pasajero(s) sospechoso(s)"
                    })
        
        self.patrones_detectados[TipoPatron.COMPONENTE_DESCONECTADO] = componentes_sospechosas
        return componentes_sospechosas
    
    # ========================================================================
    # ANÁLISIS DE CENTRALIDAD (OPTIMIZADO)
    # ========================================================================
    
    def calcular_centralidad_rapida(self) -> Dict[str, List]:
        """Calcula centralidad de forma rápida y simple"""
        
        centralidad = {"grado": []}
        
        # Solo calcular por grado (más rápido)
        grados = dict(self.grafo.degree())
        
        # Ordenar y tomar top 5
        top_grados = sorted(grados.items(), key=lambda x: x[1], reverse=True)[:5]
        
        for nodo_id, grado in top_grados:
            pasajero = self.pasajeros.get(nodo_id)
            if pasajero:
                centralidad["grado"].append({
                    "id": nodo_id,
                    "nombre": pasajero.nombre_completo,
                    "grado": grado,
                    "tipo": pasajero.tipo.value,
                    "sospechoso": pasajero.es_sospechoso
                })
        
        return centralidad
    
    # ========================================================================
    # ANÁLISIS DE PASAJERO (OPTIMIZADO)
    # ========================================================================
    
    def analizar_pasajero_rapido(self, id_pasajero: str) -> Dict[str, Any]:
        """Análisis rápido de un pasajero"""
        
        if id_pasajero not in self.pasajeros:
            return {"error": "Pasajero no encontrado"}
        
        pasajero = self.pasajeros[id_pasajero]
        
        analisis = {
            "id": id_pasajero,
            "nombre": pasajero.nombre_completo,
            "analisis_grafo": {
                "grado": self.grafo.degree(id_pasajero),
                "vecinos": list(self.grafo.neighbors(id_pasajero))[:5]  # Solo 5 vecinos
            }
        }
        
        # Recomendación simple
        grado = analisis["analisis_grafo"]["grado"]
        
        if grado == 0 and pasajero.declaracion_conapre.efectivo_usd > 10000:
            recomendacion = "DETENER"
            confianza = 70
            razon = "Pasajero aislado con grandes cantidades de efectivo"
        elif pasajero.es_sospechoso:
            recomendacion = "DETENER"
            confianza = 80
            razon = pasajero.explicacion_sospecha
        elif grado >= 3 and pasajero.tiene_documentos_validos:
            recomendacion = "APROBAR"
            confianza = 75
            razon = "Conexiones familiares y documentación válida"
        else:
            recomendacion = "INVESTIGAR"
            confianza = 50
            razon = "Requiere análisis adicional"
        
        analisis["analisis_grafo"]["recomendacion"] = {
            "decision": recomendacion,
            "confianza": confianza,
            "razones": [razon]
        }
        
        return analisis
    
    # ========================================================================
    # VISUALIZACIÓN (OPCIONAL)
    # ========================================================================
    
    def visualizar_grafo_rapido(self, guardar: str = None):
        """Visualización rápida del grafo"""
        try:
            # Crear figura pequeña
            plt.figure(figsize=(8, 6))
            
            # Diseño simple
            pos = nx.spring_layout(self.grafo, seed=42, k=0.5)  # k más pequeño para más rápido
            
            # Colores básicos
            colores = ['red' if self.pasajeros.get(n, Pasajero).es_sospechoso 
                      else 'lightblue' for n in self.grafo.nodes()]
            
            # Dibujar
            nx.draw(self.grafo, pos, 
                   node_color=colores,
                   node_size=100,
                   with_labels=False,
                   alpha=0.7)
            
            plt.title(f"Vuelo {self.codigo_vuelo} - {self.grafo.number_of_nodes()} pasajeros")
            
            if guardar:
                plt.savefig(guardar, dpi=150, bbox_inches='tight')
            
            plt.close()
            
        except Exception as e:
            print(f"⚠️  Visualización rápida no disponible: {e}")
    
    def __str__(self) -> str:
        return (f"GrafoVuelo({self.codigo_vuelo}): "
                f"{self.grafo.number_of_nodes()} pasajeros, "
                f"{self.grafo.number_of_edges()} conexiones")

# ============================================================================
# GENERADOR DE VUELOS - VERSIÓN RÁPIDA
# ============================================================================

class GeneradorVuelosRapido:
    """
    Genera vuelos completos de forma rápida
    """
    
    @staticmethod
    def generar_vuelo_rapido(
        codigo_vuelo: str = "AV083",
        origen: str = "MAD",
        n_pasajeros: int = 30,  # Reducido por defecto
        probabilidad_conexion: float = 0.15  # Reducida para menos conexiones
    ) -> GrafoVuelo:
        """
        Genera un vuelo completo de forma rápida
        """
        
        print(f"✈️  Generando vuelo {codigo_vuelo} (modo rápido)...")
        
        # Crear grafo vacío
        grafo_vuelo = GrafoVuelo(
            codigo_vuelo=codigo_vuelo,
            origen=origen,
            fecha=datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        )
        
        # Crear generador de pasajeros
        generador_pasajeros = GeneradorPasajerosVenezolanos()
        
        # 1. GENERAR PASAJEROS
        print(f"  👥 Generando {n_pasajeros} pasajeros...")
        for i in range(n_pasajeros):
            pasajero = generador_pasajeros.generar_pasajero()
            grafo_vuelo.agregar_pasajero(pasajero)
        
        # 2. CONEXIONES BÁSICAS (solo algunas)
        print("  🔗 Creando conexiones básicas...")
        ids_pasajeros = list(grafo_vuelo.pasajeros.keys())
        
        # Conectar solo algunos pares aleatorios
        n_conexiones_deseadas = int(len(ids_pasajeros) * 0.5)  # Menos conexiones
        conexiones_creadas = 0
        
        while conexiones_creadas < n_conexiones_deseadas and len(ids_pasajeros) >= 2:
            id1, id2 = random.sample(ids_pasajeros, 2)
            
            if not grafo_vuelo.grafo.has_edge(id1, id2):
                # Tipo de conexión simple
                tipo = random.choice([TipoConexion.MISMO_VUELO, TipoConexion.FAMILIA_DIRECTA])
                
                grafo_vuelo.conectar_pasajeros(
                    id1, id2,
                    tipo,
                    peso=random.randint(1, 2),
                    detalle=f"{tipo.value}"
                )
                conexiones_creadas += 1
        
        # 3. MARCAR ALGUNOS SOSPECHOSOS (más simple)
        print("  🕵️‍♂️ Marcando pasajeros sospechosos...")
        n_sospechosos = max(1, int(n_pasajeros * 0.1))  # 10% sospechosos
        
        for _ in range(n_sospechosos):
            if ids_pasajeros:
                id_sospechoso = random.choice(ids_pasajeros)
                pasajero = grafo_vuelo.pasajeros[id_sospechoso]
                pasajero.es_sospechoso = True
                pasajero.explicacion_sospecha = "Perfil sospechoso detectado"
        
        # 4. CÁLCULOS RÁPIDOS
        print("  📊 Calculando métricas rápidas...")
        grafo_vuelo.calcular_metricas()
        
        # 5. DETECCIÓN RÁPIDA DE PATRONES
        print("  🔍 Buscando patrones principales...")
        grafo_vuelo.detectar_patrones(modo_rapido=True)
        
        print(f"  ✅ Vuelo generado: {grafo_vuelo.grafo.number_of_nodes()}P / "
              f"{grafo_vuelo.grafo.number_of_edges()}C")
        
        return grafo_vuelo

# ============================================================================
# FUNCIÓN DE PRUEBA RÁPIDA
# ============================================================================

def probar_sistema_grafos_rapido():
    """Prueba rápida del sistema de grafos"""
    
    print("=" * 60)
    print("🧪 PRUEBA RÁPIDA DEL SISTEMA DE GRAFOS")
    print("=" * 60)
    
    # 1. Generar un vuelo de prueba RÁPIDO
    print("\n1. 🛫 Generando vuelo rápido...")
    generador = GeneradorVuelosRapido()
    vuelo = generador.generar_vuelo_rapido(
        codigo_vuelo="TEST001",
        origen="MAD",
        n_pasajeros=20,  # PEQUEÑO para prueba
        probabilidad_conexion=0.1  # MUY BAJA
    )
    
    # 2. Mostrar métricas básicas
    print("\n2. 📊 Métricas básicas:")
    metricas = vuelo.metricas
    print(f"   • Pasajeros: {metricas['n_nodos']}")
    print(f"   • Conexiones: {metricas['n_aristas']}")
    print(f"   • Densidad: {metricas['densidad']:.3f}")
    print(f"   • Grado promedio: {metricas['grado_promedio']:.1f}")
    
    # 3. Mostrar patrones detectados
    print("\n3. 🔍 Patrones detectados:")
    for tipo_patron, patrones in vuelo.patrones_detectados.items():
        if patrones:
            print(f"   • {tipo_patron.value}: {len(patrones)}")
    
    # 4. Analizar un pasajero
    print("\n4. 👤 Ejemplo de análisis de pasajero:")
    ids = list(vuelo.pasajeros.keys())
    if ids:
        id_ejemplo = random.choice(ids)
        analisis = vuelo.analizar_pasajero_rapido(id_ejemplo)
        
        if "error" not in analisis:
            pasajero = vuelo.pasajeros[id_ejemplo]
            print(f"   • Nombre: {pasajero.nombre_completo}")
            print(f"   • Grado: {analisis['analisis_grafo']['grado']} conexiones")
            
            if "recomendacion" in analisis["analisis_grafo"]:
                rec = analisis["analisis_grafo"]["recomendacion"]
                print(f"   • Recomendación: {rec['decision']} ({rec['confianza']}%)")
                print(f"   • Razón: {rec['razones'][0]}")
    
    # 5. Mostrar pasajeros sospechosos
    print("\n5. 🚨 Pasajeros sospechosos:")
    sospechosos = [p for p in vuelo.pasajeros.values() if p.es_sospechoso]
    for i, p in enumerate(sospechosos[:3]):  # Máximo 3
        print(f"   {i+1}. {p.nombre_completo}: {p.explicacion_sospecha}")
    
    print("\n" + "=" * 60)
    print("✅ Prueba rápida completada")
    print("=" * 60)
    
    return vuelo

# ============================================================================
# FUNCIÓN PRINCIPAL CON OPCIONES
# ============================================================================

if __name__ == "__main__":
    print("SISTEMA DE GRAFOS - ALERTA AEROPUERTO VENEZUELA")
    print("=" * 60)
    
    print("\nOpciones de prueba:")
    print("1. Prueba RÁPIDA (recomendada)")
    print("2. Prueba COMPLETA (puede ser lenta)")
    print("3. Solo verificar instalación")
    
    try:
        opcion = input("\nSeleccione opción (1-3): ")
        
        if opcion == "1":
            # Prueba rápida
            vuelo = probar_sistema_grafos_rapido()
            
            # Preguntar si quiere exportar
            exp = input("\n¿Exportar a JSON? (s/n): ")
            if exp.lower() == 's':
                try:
                    vuelo.exportar_json("vuelo_rapido.json")
                except:
                    print("⚠️  Error al exportar, continuando...")
        
        elif opcion == "2":
            # Prueba completa (usando clase original pero con parámetros pequeños)
            print("\n⚠️  ADVERTENCIA: Prueba completa puede ser lenta")
            print("Usando parámetros reducidos para velocidad...")
            
            # Instalar networkx si no está
            try:
                import networkx as nx
            except ImportError:
                print("Instalando networkx...")
                import subprocess
                subprocess.check_call(["pip", "install", "networkx"])
                import networkx as nx
            
            # Usar el generador rápido pero con detección completa
            generador = GeneradorVuelosRapido()
            vuelo = generador.generar_vuelo_rapido(
                codigo_vuelo="TEST-FULL",
                n_pasajeros=15,  # MUY pequeño
                probabilidad_conexion=0.1
            )
            
            # Detección completa
            print("\n🔍 Ejecutando detección completa de patrones...")
            patrones = vuelo.detectar_patrones(modo_rapido=False)
            
            print(f"\n✅ Patrones encontrados: {sum(len(p) for p in patrones.values())}")
            
        elif opcion == "3":
            # Solo verificar instalación
            print("\n🔧 Verificando instalación...")
            
            try:
                import networkx as nx
                print("✅ NetworkX instalado")
            except ImportError:
                print("❌ NetworkX NO instalado. Ejecuta: pip install networkx")
            
            try:
                import matplotlib
                print("✅ Matplotlib instalado")
            except ImportError:
                print("⚠️  Matplotlib NO instalado (opcional para gráficos)")
            
            print("\n✅ Sistema listo para usar")
        
        else:
            print("❌ Opción no válida")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Prueba interrumpida por el usuario")
    except Exception as e:
        print(f"\n❌ Error durante la prueba: {e}")
        print("\n💡 SUGERENCIA: Prueba con la opción 1 (RÁPIDA)")
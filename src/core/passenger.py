"""
Sistema de pasajeros venezolanos para el simulador
Basado en documentación real de SAIME, CONAPRE, SUNACRIP
"""

import random
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple
import datetime

# ============================================================================
# ENUMERACIONES Y CONSTANTES VENEZOLANAS
# ============================================================================

class TipoPasajero(Enum):
    """Tipos de pasajeros según clasificación SAIME"""
    VENEZOLANO_RETORNADO = "Venezolano Retornado"
    VENEZOLANO_RESIDENTE = "Venezolano Residente Exterior"
    VENEZOLANO_TURISTA = "Venezolano en Turismo Interno"
    EXTRANJERO_TURISTA = "Extranjero Turista"
    EXTRANJERO_NEGOCIOS = "Extranjero Negocios"
    FUNCIONARIO_PUBLICO = "Funcionario Público"
    DIPLOMATICO = "Diplomático"
    AYUDA_HUMANITARIA = "Personal Ayuda Humanitaria"
    ESTUDIANTE = "Estudiante Internacional"
    TRABAJADOR = "Trabajador Temporal"

class EstadoDocumento(Enum):
    """Estados de documentos venezolanos"""
    VIGENTE = "Vigente"
    VENCIDO = "Vencido"
    PRORROGA = "Con Prórroga"
    CONSULAR = "Expedido en Consulado"
    ESPECIAL = "Documento Especial"
    PERDIDO = "Reportado como Perdido"

class TipoVisa(Enum):
    """Tipos de visa venezolanas"""
    TURISTA_T1 = "T-1 (90 días)"
    TURISTA_T2 = "T-2 (180 días)"
    NEGOCIOS_N1 = "N-1"
    NEGOCIOS_N2 = "N-2"
    DIPLOMATICA_D1 = "D-1"
    DIPLOMATICA_D2 = "D-2"
    ESTUDIANTE_E1 = "E-1"
    TRABAJADOR_W1 = "W-1"
    HUMANITARIA_H1 = "H-1"

class TipoConexion(Enum):
    """Tipos de conexiones entre pasajeros"""
    MISMO_VUELO = "Mismo Vuelo"
    FAMILIA_DIRECTA = "Familia Directa"
    FAMILIA_EXTENDIDA = "Familia Extendida"
    MISMO_HOTEL = "Mismo Hotel"
    CONTACTO_EMERGENCIA = "Contacto de Emergencia"
    TRANSACCION_BANCARIA = "Transacción Bancaria"
    EMPRESA_COMUN = "Empresa Común"
    UNIVERSIDAD_COMUN = "Universidad Común"
    SOSPECHOSA = "Conexión Sospechosa"

# ============================================================================
# DATOS VENEZOLANOS (NOMBRES, LUGARES, ETC.)
# ============================================================================

NOMBRES_VENEZOLANOS_MASC = [
    "Carlos", "José", "Luis", "Juan", "Pedro", "Miguel", "Jesús", 
    "Manuel", "Francisco", "Antonio", "Alejandro", "Daniel", "Rafael",
    "Gabriel", "Andrés", "Jorge", "Ricardo", "Fernando", "Roberto",
    "Diego", "Ángel", "Mauricio", "Simón", "Leonardo", "Eduardo"
]

NOMBRES_VENEZOLANOS_FEM = [
    "María", "Ana", "Luisa", "Carmen", "Isabel", "Rosa", "Teresa",
    "Andrea", "Gabriela", "Patricia", "Laura", "Carolina", "Valentina",
    "Sofía", "Camila", "Victoria", "Daniela", "Natalia", "Alejandra",
    "Mariana", "Génesis", "Yusmery", "Yohana", "Yulitza", "Yosmary"
]

APELLIDOS_VENEZOLANOS = [
    "González", "Rodríguez", "Pérez", "García", "López", "Martínez",
    "Hernández", "Sánchez", "Ramírez", "Torres", "Flores", "Rivera",
    "Gómez", "Díaz", "Reyes", "Morales", "Cruz", "Ortiz", "Gutiérrez",
    "Chávez", "Rojas", "Mendoza", "Aguilar", "Vargas", "Castillo",
    "Jiménez", "Moreno", "Salazar", "Herrera", "Medina", "Peña", "Ramos"
]

CIUDADES_VENEZOLANAS = [
    ("CCS", "Caracas", "Distrito Capital"),
    ("MAR", "Maracaibo", "Zulia"),
    ("VLN", "Valencia", "Carabobo"),
    ("BRS", "Barquisimeto", "Lara"),
    ("CUM", "Cumaná", "Sucre"),
    ("MTR", "Maturín", "Monagas"),
    ("BNA", "Barcelona", "Anzoátegui"),
    ("MCA", "Maracay", "Aragua"),
    ("SLM", "San Cristóbal", "Táchira"),
    ("CIU", "Ciudad Guayana", "Bolívar"),
    ("PCR", "Punto Fijo", "Falcón"),
    ("CBS", "Cabimas", "Zulia")
]

VUELOS_INTERNACIONALES = [
    ("MAD", "Madrid", "España", "IB6832"),
    ("BOG", "Bogotá", "Colombia", "AV143"),
    ("LIM", "Lima", "Perú", "LA2441"),
    ("SCL", "Santiago", "Chile", "LA453"),
    ("MIA", "Miami", "EE.UU.", "AA945"),
    ("PTY", "Panamá", "Panamá", "CM291"),
    ("IST", "Estambul", "Turquía", "TK801"),
    ("MEX", "Ciudad de México", "México", "AM672"),
    ("BUE", "Buenos Aires", "Argentina", "AR1342"),
    ("SDQ", "Santo Domingo", "Rep. Dominicana", "DOM112")
]

# ============================================================================
# CLASES PRINCIPALES - CORREGIDAS
# ============================================================================

@dataclass
class PasaporteVenezolano:
    """
    Modela un pasaporte venezolano con características reales
    """
    numero: str  # Formato: V1234567
    fecha_emision: str  # DD/MM/AAAA
    fecha_vencimiento: str  # DD/MM/AAAA
    estado: EstadoDocumento
    lugar_expedicion: str
    observaciones: List[str] = field(default_factory=list)
    
    def es_valido_para_entrada(self) -> bool:
        """
        Verifica si el pasaporte es válido según reglas SAIME
        """
        # Pasaportes vencidos con prórroga SÍ son válidos
        if self.estado in [EstadoDocumento.VIGENTE, EstadoDocumento.PRORROGA]:
            return True
        
        # Documentos consulares pueden tener validación especial
        if self.estado == EstadoDocumento.CONSULAR:
            # Verificar si no está en lista negra
            return "NO_INGRESO" not in self.observaciones
        
        return False
    
    def tiempo_restante(self) -> int:
        """
        Retorna días restantes de validez
        """
        try:
            hoy = datetime.datetime.now()
            vencimiento = datetime.datetime.strptime(self.fecha_vencimiento, "%d/%m/%Y")
            return (vencimiento - hoy).days
        except:
            return -1  # Error en cálculo
    
    def __str__(self) -> str:
        estado_color = {
            EstadoDocumento.VIGENTE: "🟢",
            EstadoDocumento.VENCIDO: "🔴",
            EstadoDocumento.PRORROGA: "🟡",
            EstadoDocumento.CONSULAR: "🔵"
        }
        return f"{estado_color.get(self.estado, '⚫')} Pasaporte {self.numero}"

@dataclass
class VisaVenezolana:
    """
    Modela una visa venezolana
    """
    tipo: TipoVisa
    numero: str
    fecha_emision: str
    fecha_vencimiento: str
    motivo_emision: str
    restricciones: List[str] = field(default_factory=list)
    
    def es_valida(self) -> bool:
        """Verifica si la visa está vigente"""
        try:
            hoy = datetime.datetime.now()
            vencimiento = datetime.datetime.strptime(self.fecha_vencimiento, "%d/%m/%Y")
            return hoy <= vencimiento
        except:
            return False
    
    def permite_actividad(self, actividad: str) -> bool:
        """
        Verifica si la visa permite cierta actividad
        """
        restricciones_por_tipo = {
            TipoVisa.TURISTA_T1: ["trabajar", "estudiar_largo_plazo"],
            TipoVisa.TURISTA_T2: ["trabajar", "estudiar_largo_plazo"],
            TipoVisa.NEGOCIOS_N1: ["trabajar_remunerado"],
            TipoVisa.ESTUDIANTE_E1: ["trabajar_remunerado"],
            TipoVisa.TRABAJADOR_W1: []  # Permite trabajar
        }
        
        if actividad in restricciones_por_tipo.get(self.tipo, []):
            return False
        return actividad not in self.restricciones

@dataclass
class DeclaracionCONAPRE:
    """
    Declaración de divisas ante CONAPRE
    """
    efectivo_usd: float = 0.0
    efectivo_eur: float = 0.0
    efectivo_otros: Dict[str, float] = field(default_factory=dict)
    cheques_viajero: float = 0.0
    oro_gramos: float = 0.0
    diamantes_quilates: float = 0.0
    declarado: bool = False
    numero_declaracion: Optional[str] = None
    
    def total_divisas(self) -> float:
        """Calcula el total en USD equivalentes"""
        total = self.efectivo_usd + self.efectivo_eur * 1.07  # EUR a USD aprox
        total += self.cheques_viajero
        total += sum(self.efectivo_otros.values())
        return total
    
    def requiere_declaracion(self) -> bool:
        """
        Determina si requiere declaración según límites CONAPRE
        """
        LIMITES = {
            "efectivo_usd": 10000,
            "efectivo_eur": 9000,
            "oro": 100,  # gramos
            "diamantes": 5  # quilates
        }
        
        return (self.efectivo_usd > LIMITES["efectivo_usd"] or
                self.efectivo_eur > LIMITES["efectivo_eur"] or
                self.oro_gramos > LIMITES["oro"] or
                self.diamantes_quilates > LIMITES["diamantes"])
    
    def tiene_exceso(self) -> Tuple[bool, List[str]]:
        """Verifica excesos y retorna detalles"""
        LIMITES = {
            "efectivo_usd": 10000,
            "efectivo_eur": 9000,
            "oro": 100,
            "diamantes": 5
        }
        
        excesos = []
        if self.efectivo_usd > LIMITES["efectivo_usd"]:
            excesos.append(f"USD: ${self.efectivo_usd:,.2f} > ${LIMITES['efectivo_usd']:,.2f}")
        if self.efectivo_eur > LIMITES["efectivo_eur"]:
            excesos.append(f"EUR: €{self.efectivo_eur:,.2f} > €{LIMITES['efectivo_eur']:,.2f}")
        if self.oro_gramos > LIMITES["oro"]:
            excesos.append(f"Oro: {self.oro_gramos}g > {LIMITES['oro']}g")
        if self.diamantes_quilates > LIMITES["diamantes"]:
            excesos.append(f"Diamantes: {self.diamantes_quilates}q > {LIMITES['diamantes']}q")
        
        return len(excesos) > 0, excesos

@dataclass
class Pasajero:
    """
    Clase principal que representa un pasajero
    CORREGIDO: Atributos sin default van primero
    """
    # ========================================================================
    # ATRIBUTOS SIN VALOR POR DEFECTO (OBLIGATORIOS)
    # ========================================================================
    id: str
    nombre: str
    apellido: str
    nacionalidad: str  # Código ISO: VE, US, ES, etc.
    tipo: TipoPasajero
    edad: int
    genero: str  # "M", "F"
    pasaporte: PasaporteVenezolano
    
    # Información de viaje (sin default)
    vuelo_origen: str  # Código IATA
    ciudad_origen: str
    pais_origen: str
    motivo_viaje: str
    duracion_estancia: int  # Días
    
    # ========================================================================
    # ATRIBUTOS CON VALOR POR DEFECTO (OPCIONALES)
    # ========================================================================
    visa: Optional[VisaVenezolana] = None
    otros_documentos: List[str] = field(default_factory=list)
    direccion_venezuela: Optional[str] = None
    contacto_emergencia: Optional[str] = None
    
    # Información financiera
    declaracion_conapre: DeclaracionCONAPRE = field(default_factory=DeclaracionCONAPRE)
    tiene_criptomonedas: bool = False
    transacciones_sunacrip: List[Dict] = field(default_factory=list)
    
    # Conexiones con otros pasajeros (para teoría de grafos)
    conexiones: Dict[str, Dict] = field(default_factory=dict)
    # Formato: {id_otro_pasajero: {"tipo": TipoConexion, "peso": int, "detalle": str}}
    
    # Atributos de juego (ocultos al jugador)
    es_sospechoso: bool = False
    red_criminal: Optional[str] = None
    explicacion_sospecha: str = ""
    riesgo_nivel: int = 1  # 1-5, donde 5 es máximo riesgo
    
    # Historial
    historial_viajes: List[Dict] = field(default_factory=list)
    
    # ========================================================================
    # PROPIEDADES CALCULADAS
    # ========================================================================
    
    @property
    def nombre_completo(self) -> str:
        return f"{self.nombre} {self.apellido}"
    
    @property
    def es_venezolano(self) -> bool:
        return self.nacionalidad == "VE"
    
    @property
    def es_diplomatico(self) -> bool:
        return self.tipo == TipoPasajero.DIPLOMATICO
    
    @property
    def es_retornado(self) -> bool:
        return (self.es_venezolano and 
                self.tipo == TipoPasajero.VENEZOLANO_RETORNADO)
    
    @property
    def tiene_documentos_validos(self) -> bool:
        """Verifica si todos los documentos están en orden"""
        if not self.pasaporte.es_valido_para_entrada():
            return False
        
        if self.visa and not self.visa.es_valida():
            return False
        
        if self.declaracion_conapre.requiere_declaracion() and not self.declaracion_conapre.declarado:
            return False
        
        return True
    
    @property
    def grado_conexiones(self) -> int:
        """Número de conexiones (grado del vértice)"""
        return len(self.conexiones)
    
    @property
    def peso_total_conexiones(self) -> int:
        """Suma de pesos de todas las conexiones"""
        return sum(conn.get("peso", 1) for conn in self.conexiones.values())
    
    # ========================================================================
    # MÉTODOS
    # ========================================================================
    
    def agregar_conexion(self, otro_id: str, tipo: TipoConexion, peso: int = 1, detalle: str = ""):
        """
        Agrega una conexión con otro pasajero
        """
        self.conexiones[otro_id] = {
            "tipo": tipo,
            "peso": peso,
            "detalle": detalle
        }
    
    def eliminar_conexion(self, otro_id: str):
        """Elimina una conexión"""
        if otro_id in self.conexiones:
            del self.conexiones[otro_id]
    
    def obtener_vecinos(self) -> List[str]:
        """Retorna lista de IDs de pasajeros conectados"""
        return list(self.conexiones.keys())
    
    def obtener_conexiones_por_tipo(self, tipo: TipoConexion) -> List[str]:
        """Retorna IDs de conexiones de un tipo específico"""
        return [
            pid for pid, conn in self.conexiones.items()
            if conn["tipo"] == tipo
        ]
    
    def tiene_conexion_familiar(self) -> bool:
        """Verifica si tiene conexiones familiares"""
        tipos_familiares = [TipoConexion.FAMILIA_DIRECTA, TipoConexion.FAMILIA_EXTENDIDA]
        return any(
            conn["tipo"] in tipos_familiares
            for conn in self.conexiones.values()
        )
    
    def calcular_riesgo(self) -> int:
        """
        Calcula nivel de riesgo basado en múltiples factores
        """
        riesgo = 1  # Base
        
        # Documentación
        if not self.pasaporte.es_valido_para_entrada():
            riesgo += 1
        if self.visa and not self.visa.es_valida():
            riesgo += 1
        
        # Finanzas
        if self.declaracion_conapre.requiere_declaracion() and not self.declaracion_conapre.declarado:
            riesgo += 2
        if self.tiene_criptomonedas:
            riesgo += 1
        
        # Conexiones
        if self.grado_conexiones > 10:  # Demasiadas conexiones
            riesgo += 1
        if self.grado_conexiones == 0:  # Aislado
            riesgo += 1
        
        # Tipo de pasajero
        if self.tipo == TipoPasajero.DIPLOMATICO:
            riesgo -= 1  # Menos riesgo por inmunidad
        if self.es_retornado:
            riesgo += 1  # Más escrutinio
        
        # Asegurar que esté entre 1 y 5
        return max(1, min(5, riesgo))
    
    def resumen_para_oficial(self) -> Dict:
        """
        Retorna un resumen para mostrar al oficial de control
        """
        tiene_exceso, detalles_exceso = self.declaracion_conapre.tiene_exceso()
        
        return {
            "id": self.id,
            "nombre": self.nombre_completo,
            "nacionalidad": self.nacionalidad,
            "tipo": self.tipo.value,
            "edad": self.edad,
            "pasaporte": {
                "numero": self.pasaporte.numero,
                "estado": self.pasaporte.estado.value,
                "valido": self.pasaporte.es_valido_para_entrada()
            },
            "visa": {
                "tiene": self.visa is not None,
                "valida": self.visa.es_valida() if self.visa else True
            },
            "origen": f"{self.ciudad_origen}, {self.pais_origen}",
            "motivo": self.motivo_viaje,
            "finanzas": {
                "efectivo_usd": self.declaracion_conapre.efectivo_usd,
                "requiere_declaracion": self.declaracion_conapre.requiere_declaracion(),
                "declarado": self.declaracion_conapre.declarado,
                "tiene_exceso": tiene_exceso,
                "detalles_exceso": detalles_exceso,
                "tiene_cripto": self.tiene_criptomonedas
            },
            "conexiones": {
                "total": self.grado_conexiones,
                "familiares": len(self.obtener_conexiones_por_tipo(TipoConexion.FAMILIA_DIRECTA)) +
                            len(self.obtener_conexiones_por_tipo(TipoConexion.FAMILIA_EXTENDIDA))
            },
            "riesgo": self.calcular_riesgo(),
            "validacion_saime": self.tiene_documentos_validos
        }
    
    def __str__(self) -> str:
        return f"{self.nombre_completo} ({self.nacionalidad}) - {self.tipo.value}"

# ============================================================================
# GENERADOR DE PASAJEROS VENEZOLANOS - CORREGIDO
# ============================================================================

class GeneradorPasajerosVenezolanos:
    """
    Genera pasajeros venezolanos realistas con documentación apropiada
    """
    
    @staticmethod
    def generar_id() -> str:
        """Genera ID único para pasajero"""
        return f"PAX-{random.randint(10000, 99999)}"
    
    @staticmethod
    def generar_nombre(genero: str = None) -> Tuple[str, str, str]:
        """Genera nombre y apellido venezolano"""
        if genero is None:
            genero = random.choice(["M", "F"])
        
        if genero == "M":
            nombre = random.choice(NOMBRES_VENEZOLANOS_MASC)
        else:
            nombre = random.choice(NOMBRES_VENEZOLANOS_FEM)
        
        apellido = f"{random.choice(APELLIDOS_VENEZOLANOS)} {random.choice(APELLIDOS_VENEZOLANOS)}"
        return nombre, apellido, genero
    
    @staticmethod
    def generar_pasaporte(es_venezolano: bool = True) -> PasaporteVenezolano:
        """Genera un pasaporte venezolano realista"""
        
        # Número de pasaporte
        if es_venezolano:
            numero = f"V{random.randint(1000000, 9999999)}"
        else:
            # Para extranjeros, formato diferente
            letras = random.choice(["A", "B", "C", "D", "E", "F", "G", "P"])
            numero = f"{letras}{random.randint(100000, 999999)}"
        
        # Fechas
        hoy = datetime.datetime.now()
        emision = hoy - datetime.timedelta(days=random.randint(0, 365*5))
        vencimiento = emision + datetime.timedelta(days=365*5)  # 5 años
        
        # Estado del documento
        if es_venezolano:
            estados = [
                (EstadoDocumento.VIGENTE, 0.6),
                (EstadoDocumento.VENCIDO, 0.2),
                (EstadoDocumento.PRORROGA, 0.15),
                (EstadoDocumento.CONSULAR, 0.05)
            ]
            
            estados_list, pesos = zip(*estados)
            estado = random.choices(estados_list, weights=pesos)[0]
            
            lugares = [ciudad[1] for ciudad in CIUDADES_VENEZOLANAS] + ["Madrid", "Bogotá", "Lima", "Miami"]
        else:
            estado = EstadoDocumento.VIGENTE
            lugares = [f"Consulado en {pais}" for _, _, pais, _ in VUELOS_INTERNACIONALES]
        
        # Observaciones posibles
        observaciones = []
        if random.random() < 0.05:  # 5% chance
            observaciones.append("REPORTE_PREVIO")
        if random.random() < 0.02:  # 2% chance
            observaciones.append("OBSERVACION_ESPECIAL")
        
        return PasaporteVenezolano(
            numero=numero,
            fecha_emision=emision.strftime("%d/%m/%Y"),
            fecha_vencimiento=vencimiento.strftime("%d/%m/%Y"),
            estado=estado,
            lugar_expedicion=random.choice(lugares),
            observaciones=observaciones
        )
    
    @staticmethod
    def generar_visa(tipo_pasajero: TipoPasajero) -> Optional[VisaVenezolana]:
        """Genera visa apropiada para el tipo de pasajero"""
        
        if tipo_pasajero in [TipoPasajero.VENEZOLANO_RETORNADO, 
                           TipoPasajero.VENEZOLANO_RESIDENTE,
                           TipoPasajero.VENEZOLANO_TURISTA,
                           TipoPasajero.FUNCIONARIO_PUBLICO]:
            # Venezolanos no necesitan visa para entrar
            return None
        
        # Asignar tipo de visa según tipo de pasajero
        mapeo_visas = {
            TipoPasajero.EXTRANJERO_TURISTA: [TipoVisa.TURISTA_T1, TipoVisa.TURISTA_T2],
            TipoPasajero.EXTRANJERO_NEGOCIOS: [TipoVisa.NEGOCIOS_N1, TipoVisa.NEGOCIOS_N2],
            TipoPasajero.DIPLOMATICO: [TipoVisa.DIPLOMATICA_D1, TipoVisa.DIPLOMATICA_D2],
            TipoPasajero.ESTUDIANTE: [TipoVisa.ESTUDIANTE_E1],
            TipoPasajero.TRABAJADOR: [TipoVisa.TRABAJADOR_W1],
            TipoPasajero.AYUDA_HUMANITARIA: [TipoVisa.HUMANITARIA_H1]
        }
        
        tipos_posibles = mapeo_visas.get(tipo_pasajero, [TipoVisa.TURISTA_T1])
        tipo_visa = random.choice(tipos_posibles)
        
        # Fechas
        hoy = datetime.datetime.now()
        emision = hoy - datetime.timedelta(days=random.randint(0, 180))
        vencimiento = emision + datetime.timedelta(days=random.choice([90, 180, 365]))
        
        # Motivos comunes
        motivos = {
            TipoVisa.TURISTA_T1: "Turismo y visita familiar",
            TipoVisa.TURISTA_T2: "Turismo extendido",
            TipoVisa.NEGOCIOS_N1: "Reuniones de negocios",
            TipoVisa.NEGOCIOS_N2: "Proyecto comercial",
            TipoVisa.ESTUDIANTE_E1: "Estudios universitarios",
            TipoVisa.TRABAJADOR_W1: "Contrato laboral",
            TipoVisa.HUMANITARIA_H1: "Ayuda humanitaria"
        }
        
        # Restricciones posibles
        restricciones = []
        if random.random() < 0.3:
            restricciones.append("NO_RENOVACION")
        if random.random() < 0.2:
            restricciones.append("SOLO_ENTRADA_UNICA")
        
        return VisaVenezolana(
            tipo=tipo_visa,
            numero=f"VV-{random.randint(100000, 999999)}",
            fecha_emision=emision.strftime("%d/%m/%Y"),
            fecha_vencimiento=vencimiento.strftime("%d/%m/%Y"),
            motivo_emision=motivos.get(tipo_visa, "Visita"),
            restricciones=restricciones
        )
    
    @staticmethod
    def generar_declaracion_conapre(tipo_pasajero: TipoPasajero) -> DeclaracionCONAPRE:
        """Genera declaración CONAPRE realista"""
        
        declaracion = DeclaracionCONAPRE()
        
        # Determinar montos según tipo de pasajero
        if tipo_pasajero == TipoPasajero.VENEZOLANO_RETORNADO:
            # Retornados traen ahorros
            declaracion.efectivo_usd = random.randint(5000, 50000)
            declaracion.efectivo_eur = random.randint(0, 10000)
            
        elif tipo_pasajero == TipoPasajero.EXTRANJERO_TURISTA:
            # Turistas con presupuesto
            declaracion.efectivo_usd = random.randint(1000, 20000)
            declaracion.efectivo_eur = random.randint(1000, 15000)
            
        elif tipo_pasajero == TipoPasajero.EXTRANJERO_NEGOCIOS:
            # Ejecutivos
            declaracion.efectivo_usd = random.randint(5000, 30000)
            declaracion.cheques_viajero = random.randint(1000, 10000)
            
        elif tipo_pasajero == TipoPasajero.FUNCIONARIO_PUBLICO:
            # Funcionarios (posible corrupción)
            declaracion.efectivo_usd = random.randint(10000, 100000)
            if random.random() < 0.3:  # 30% chance
                declaracion.oro_gramos = random.randint(50, 500)
                
        else:
            # Otros
            declaracion.efectivo_usd = random.randint(100, 10000)
        
        # ¿Declaró?
        requiere = declaracion.requiere_declaracion()
        declaracion.declarado = requiere and random.random() < 0.7  # 70% declara si requiere
        
        if declaracion.declarado:
            declaracion.numero_declaracion = f"CON-{random.randint(100000, 999999)}"
        
        return declaracion
    
    @staticmethod
    def generar_historial_viajes(nacionalidad: str) -> List[Dict]:
        """Genera historial de viajes realista"""
        
        historial = []
        n_viajes = random.randint(0, 10)
        
        destinos_posibles = VUELOS_INTERNACIONALES.copy()
        if nacionalidad != "VE":
            destinos_posibles.append(("CCS", "Caracas", "Venezuela", "XX000"))
        
        for _ in range(n_viajes):
            destino = random.choice(destinos_posibles)
            fecha = datetime.datetime.now() - datetime.timedelta(days=random.randint(30, 365*3))
            
            historial.append({
                "fecha": fecha.strftime("%d/%m/%Y"),
                "destino": f"{destino[1]}, {destino[2]}",
                "codigo": destino[0],
                "motivo": random.choice(["Turismo", "Negocios", "Visita Familiar", "Tránsito"])
            })
        
        return historial
    
    @classmethod
    def generar_pasajero(cls, tipo_forzado: TipoPasajero = None) -> Pasajero:
        """
        Genera un pasajero completo y realista
        """
        
        # ====================================================================
        # 1. DECIDIR CARACTERÍSTICAS BÁSICAS
        # ====================================================================
        
        if tipo_forzado:
            tipo = tipo_forzado
        else:
            # Distribución realista de tipos
            distribucion = [
                (TipoPasajero.VENEZOLANO_RETORNADO, 0.35),   # 35% retornados
                (TipoPasajero.VENEZOLANO_RESIDENTE, 0.15),   # 15% residentes
                (TipoPasajero.EXTRANJERO_TURISTA, 0.25),     # 25% turistas
                (TipoPasajero.EXTRANJERO_NEGOCIOS, 0.10),    # 10% negocios
                (TipoPasajero.FUNCIONARIO_PUBLICO, 0.05),    # 5% funcionarios
                (TipoPasajero.DIPLOMATICO, 0.03),            # 3% diplomáticos
                (TipoPasajero.AYUDA_HUMANITARIA, 0.04),      # 4% ayuda
                (TipoPasajero.ESTUDIANTE, 0.02),             # 2% estudiantes
                (TipoPasajero.TRABAJADOR, 0.01)              # 1% trabajadores
            ]
            
            tipos, pesos = zip(*distribucion)
            tipo = random.choices(tipos, weights=pesos)[0]
        
        # Nacionalidad según tipo
        if tipo in [TipoPasajero.VENEZOLANO_RETORNADO, 
                   TipoPasajero.VENEZOLANO_RESIDENTE,
                   TipoPasajero.VENEZOLANO_TURISTA,
                   TipoPasajero.FUNCIONARIO_PUBLICO]:
            nacionalidad = "VE"
            es_venezolano = True
        else:
            nacionalidad = random.choice(["US", "ES", "CO", "PE", "CL", "MX", "DE", "FR"])
            es_venezolano = False
        
        # ====================================================================
        # 2. GENERAR DATOS PERSONALES
        # ====================================================================
        
        if es_venezolano:
            nombre, apellido, genero = cls.generar_nombre()
        else:
            # Nombres internacionales simples
            nombres_int_m = ["John", "Michael", "David", "James", "Robert", "William"]
            nombres_int_f = ["Maria", "Anna", "Sophie", "Emma", "Olivia", "Isabella"]
            
            genero = random.choice(["M", "F"])
            if genero == "M":
                nombre = random.choice(nombres_int_m)
            else:
                nombre = random.choice(nombres_int_f)
            
            apellidos_int = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia"]
            apellido = random.choice(apellidos_int)
        
        edad = random.randint(18, 70)
        
        # ====================================================================
        # 3. GENERAR DOCUMENTACIÓN
        # ====================================================================
        
        pasaporte = cls.generar_pasaporte(es_venezolano)
        visa = cls.generar_visa(tipo)
        declaracion = cls.generar_declaracion_conapre(tipo)
        
        # ====================================================================
        # 4. GENERAR INFORMACIÓN DE VIAJE
        # ====================================================================
        
        # Obtener datos de vuelo
        vuelo_data = random.choice(VUELOS_INTERNACIONALES)
        vuelo_origen, ciudad_origen, pais_origen, _ = vuelo_data
        
        # Ajustar para retornados (vienen de diáspora)
        if es_venezolano and tipo == TipoPasajero.VENEZOLANO_RETORNADO:
            origenes_diaspora = ["MAD", "BOG", "LIM", "SCL", "MIA", "PTY"]
            vuelo_origen = random.choice(origenes_diaspora)
            # Actualizar ciudad y país según origen
            for v in VUELOS_INTERNACIONALES:
                if v[0] == vuelo_origen:
                    ciudad_origen, pais_origen = v[1], v[2]
                    break
        
        motivos_viaje = {
            TipoPasajero.VENEZOLANO_RETORNADO: "Retorno al país",
            TipoPasajero.VENEZOLANO_RESIDENTE: "Visita familiar",
            TipoPasajero.EXTRANJERO_TURISTA: "Turismo",
            TipoPasajero.EXTRANJERO_NEGOCIOS: "Negocios",
            TipoPasajero.FUNCIONARIO_PUBLICO: "Misión oficial",
            TipoPasajero.DIPLOMATICO: "Funciones diplomáticas",
            TipoPasajero.AYUDA_HUMANITARIA: "Ayuda humanitaria",
            TipoPasajero.ESTUDIANTE: "Estudios",
            TipoPasajero.TRABAJADOR: "Trabajo"
        }
        
        motivo = motivos_viaje.get(tipo, "Visita")
        duracion = random.randint(1, 90)
        
        # ====================================================================
        # 5. INFORMACIÓN ADICIONAL
        # ====================================================================
        
        tiene_cripto = random.random() < 0.3  # 30% chance
        historial = cls.generar_historial_viajes(nacionalidad)
        
        # ====================================================================
        # 6. DETERMINAR SI ES SOSPECHOSO (lógica oculta)
        # ====================================================================
        
        es_sospechoso = False
        explicacion = ""
        red_criminal = None
        
        # Patrones sospechosos
        if random.random() < 0.15:  # 15% son sospechosos
            es_sospechoso = True
            
            patrones = [
                ("Documentación falsificada", 
                 "Pasaporte con irregularidades detectables bajo análisis avanzado"),
                
                ("Divisas no declaradas", 
                 f"Porta ${declaracion.efectivo_usd:,.0f} USD sin declaración CONAPRE"),
                
                ("Conexiones con redes conocidas", 
                 "Relacionado con individuos en listas de vigilancia"),
                
                ("Historial sospechoso", 
                 "Viajes frecuentes a zonas de riesgo sin justificación clara"),
                
                ("Información contradictoria", 
                 "Datos personales no coinciden entre sistemas")
            ]
            
            explicacion = random.choice(patrones)[1]
            
            # Asignar a red criminal si aplica
            if random.random() < 0.5:
                red_criminal = random.choice(["RED-ALFA", "RED-BETA", "RED-GAMMA"])
        
        # ====================================================================
        # 7. CREAR EL PASAJERO
        # ====================================================================
        
        pasajero = Pasajero(
            id=cls.generar_id(),
            nombre=nombre,
            apellido=apellido,
            nacionalidad=nacionalidad,
            tipo=tipo,
            edad=edad,
            genero=genero,
            pasaporte=pasaporte,
            vuelo_origen=vuelo_origen,
            ciudad_origen=ciudad_origen,
            pais_origen=pais_origen,
            motivo_viaje=motivo,
            duracion_estancia=duracion,
            visa=visa,
            declaracion_conapre=declaracion,
            tiene_criptomonedas=tiene_cripto,
            es_sospechoso=es_sospechoso,
            red_criminal=red_criminal,
            explicacion_sospecha=explicacion,
            historial_viajes=historial
        )
        
        # Calcular riesgo inicial
        pasajero.riesgo_nivel = pasajero.calcular_riesgo()
        
        return pasajero
    
    @classmethod
    def generar_familia(cls, tamano: int = 4) -> List[Pasajero]:
        """
        Genera una familia venezolana (será un clique en el grafo)
        """
        if tamano < 2:
            tamano = 2
        
        familia = []
        apellido = random.choice(APELLIDOS_VENEZOLANOS)
        
        # Elegir un origen común
        vuelo_data = random.choice(VUELOS_INTERNACIONALES)
        vuelo_origen, ciudad_origen, pais_origen, _ = vuelo_data
        
        # Generar miembros
        for i in range(tamano):
            if i == 0:
                # Padre
                nombre, _, genero = cls.generar_nombre("M")
                edad = random.randint(35, 60)
                tipo = TipoPasajero.VENEZOLANO_RETORNADO
            elif i == 1:
                # Madre
                nombre, _, genero = cls.generar_nombre("F")
                edad = random.randint(30, 55)
                tipo = TipoPasajero.VENEZOLANO_RETORNADO
            else:
                # Hijos
                nombre, _, genero = cls.generar_nombre()
                edad = random.randint(2, 25)
                tipo = TipoPasajero.VENEZOLANO_RETORNADO
            
            # Generar pasajero base
            pasajero = cls.generar_pasajero(tipo_forzado=tipo)
            
            # Sobrescribir datos familiares
            pasajero.nombre = nombre
            pasajero.apellido = apellido
            pasajero.edad = edad
            pasajero.genero = genero
            pasajero.vuelo_origen = vuelo_origen
            pasajero.ciudad_origen = ciudad_origen
            pasajero.pais_origen = pais_origen
            
            familia.append(pasajero)
        
        return familia

# ============================================================================
# FUNCIÓN DE PRUEBA
# ============================================================================

def probar_generador():
    """Función para probar el generador de pasajeros"""
    
    print("=" * 70)
    print("PRUEBA DEL GENERADOR DE PASAJEROS VENEZOLANOS")
    print("=" * 70)
    
    generador = GeneradorPasajerosVenezolanos()
    
    print("\n🔸 Generando 3 pasajeros aleatorios:")
    for i in range(3):
        p = generador.generar_pasajero()
        print(f"\n{i+1}. {p.nombre_completo}")
        print(f"   Nacionalidad: {p.nacionalidad}")
        print(f"   Tipo: {p.tipo.value}")
        print(f"   Pasaporte: {p.pasaporte}")
        print(f"   Visa: {'Sí' if p.visa else 'No'}")
        print(f"   Efectivo USD: ${p.declaracion_conapre.efectivo_usd:,.2f}")
        print(f"   Riesgo: {'🔴' * p.riesgo_nivel if p.riesgo_nivel >= 3 else '🟡' * p.riesgo_nivel}")
        print(f"   Sospechoso: {'🚨 SÍ' if p.es_sospechoso else '✅ NO'}")
    
    print("\n🔸 Generando una familia:")
    familia = generador.generar_familia(4)
    for i, p in enumerate(familia):
        print(f"   {i+1}. {p.nombre} {p.apellido} ({p.edad} años, {p.genero})")
    
    print("\n" + "=" * 70)
    print("✅ Generador funcionando correctamente")
    print("=" * 70)

if __name__ == "__main__":
    probar_generador()
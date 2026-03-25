from abc import ABC, abstractmethod
from datetime import datetime

# ==========================================
# 1. SEGURIDAD Y AUTENTICACIÓN
# ==========================================

class Usuario:
    def __init__(self, username: str, rol: str):
        self.username = username
        self.rol = rol  # Roles: 'Encargado', 'Restaurador Jefe', 'Director', 'Visitante'

class SistemaAutenticacion:
    def __init__(self):
        # Simulamos una base de datos de usuarios
        self.usuarios = {
            "juan_encargado": Usuario("juan_encargado", "Encargado"),
            "ana_restauradora": Usuario("ana_restauradora", "Restaurador Jefe"),
            "carlos_director": Usuario("carlos_director", "Director"),
            "visitante_01": Usuario("visitante_01", "Visitante")
        }
        self.usuario_actual = None

    def login(self, username: str) -> bool:
        if username in self.usuarios:
            self.usuario_actual = self.usuarios[username]
            print(f"🔐 [Auth] Login exitoso. Bienvenido {username} (Rol: {self.usuario_actual.rol})")
            return True
        print("❌ [Auth] Usuario no encontrado.")
        return False

    def verificar_permiso(self, rol_requerido: str) -> bool:
        if self.usuario_actual and self.usuario_actual.rol == rol_requerido:
            return True
        print(f"⛔ [Seguridad] Acceso denegado. Se requiere el rol: {rol_requerido}")
        return False

# ==========================================
# 2. CLASES DE HISTORIAL Y GESTIÓN
# ==========================================

class Restauracion:
    def __init__(self, tipo_restauracion: str):
        self.tipo_restauracion = tipo_restauracion
        self.fecha_inicio = datetime.now()
        self.fecha_fin = None

    def finalizar_restauracion(self):
        self.fecha_fin = datetime.now()

class Cesion:
    def __init__(self, museo_destino: str, importe: float):
        self.museo_destino = museo_destino
        self.importe = importe
        self.fecha_inicio = datetime.now()

# ==========================================
# 3. JERARQUÍA DE OBRAS DE ARTE (Herencia)
# ==========================================

class ObraArte(ABC):  # Clase abstracta base
    def __init__(self, id_obra: str, titulo: str, autor: str, periodo: str, valoracion: float):
        self.id_obra = id_obra
        self.titulo = titulo
        self.autor = autor
        self.periodo = periodo
        self.valoracion = valoracion
        self.estado = "Expuesta"  # Estados: Expuesta, En Restauración, Cedida
        self.historial_restauraciones = []
        self.historial_cesiones = []

    @abstractmethod
    def mostrar_detalles(self) -> str:
        pass

class Cuadro(ObraArte):
    def __init__(self, id_obra, titulo, autor, periodo, valoracion, tecnica: str):
        super().__init__(id_obra, titulo, autor, periodo, valoracion)
        self.tecnica = tecnica

    def mostrar_detalles(self) -> str:
        return f"🖼️ [Cuadro] '{self.titulo}' por {self.autor} ({self.tecnica}) - ${self.valoracion}"

class Escultura(ObraArte):
    def __init__(self, id_obra, titulo, autor, periodo, valoracion, material: str):
        super().__init__(id_obra, titulo, autor, periodo, valoracion)
        self.material = material

    def mostrar_detalles(self) -> str:
        return f"🗿 [Escultura] '{self.titulo}' por {self.autor} ({self.material}) - ${self.valoracion}"

# ==========================================
# 4. SISTEMA PRINCIPAL DEL MUSEO
# ==========================================

class Museo:
    def __init__(self, auth: SistemaAutenticacion):
        self.catalogo = []
        self.auth = auth

    def agregar_obra(self, obra: ObraArte):
        if self.auth.verificar_permiso("Encargado"):
            self.catalogo.append(obra)
            print(f"✅ [Catálogo] Obra registrada correctamente: {obra.titulo}")

    def iniciar_restauracion(self, id_obra: str, tipo: str):
        if self.auth.verificar_permiso("Restaurador Jefe"):
            for obra in self.catalogo:
                if obra.id_obra == id_obra:
                    obra.estado = "En Restauración"
                    obra.historial_restauraciones.append(Restauracion(tipo))
                    print(f"🛠️ [Restauración] Iniciada para: '{obra.titulo}'")
                    return

    def ceder_obra(self, id_obra: str, museo_destino: str, importe: float):
        if self.auth.verificar_permiso("Director"):
            for obra in self.catalogo:
                if obra.id_obra == id_obra:
                    if obra.estado == "Expuesta":
                        obra.estado = "Cedida"
                        obra.historial_cesiones.append(Cesion(museo_destino, importe))
                        print(f"🤝 [Cesión] '{obra.titulo}' cedida al {museo_destino} por ${importe}")
                    else:
                        print(f"⚠️ [Cesión] '{obra.titulo}' no se puede ceder. Estado: {obra.estado}")
                    return

    def calcular_valoracion_total(self):
        if self.auth.verificar_permiso("Director"):
            total = sum(obra.valoracion for obra in self.catalogo)
            print(f"💰 [Finanzas] Valoración total de la colección: ${total:,.2f}")
            return total

    def mostrar_catalogo_publico(self):
        print("\n--- 🏛️ MONITOR VESTÍBULO: OBRAS EXPUESTAS ---")
        obras_expuestas = [obra for obra in self.catalogo if obra.estado == "Expuesta"]
        if not obras_expuestas:
            print("Actualmente no hay obras expuestas en las salas.")
        for obra in obras_expuestas:
            print(obra.mostrar_detalles())
        print("----------------------------------------------\n")

# ==========================================
# 5. SIMULACIÓN DEL FLUJO (Pruebas)
# ==========================================

if __name__ == "__main__":
    auth = SistemaAutenticacion()
    museo = Museo(auth)

    print("\n--- PASO 1: ENCARGADO REGISTRA OBRAS ---")
    auth.login("juan_encargado")
    cuadro1 = Cuadro("O001", "La noche estrellada", "Vincent van Gogh", "Postimpresionismo", 100000000, "Óleo sobre lienzo")
    escultura1 = Escultura("O002", "El Pensador", "Auguste Rodin", "Impresionismo", 85000000, "Bronce")
    museo.agregar_obra(cuadro1)
    museo.agregar_obra(escultura1)

    print("\n--- PASO 2: RESTAURADOR INICIA MANTENIMIENTO ---")
    auth.login("ana_restauradora")
    museo.iniciar_restauracion("O001", "Limpieza profunda de barniz")

    print("\n--- PASO 3: DIRECTOR GESTIONA CESIONES Y VALORACIÓN ---")
    auth.login("carlos_director")
    museo.ceder_obra("O002", "Museo del Louvre", 50000)
    museo.calcular_valoracion_total()

    print("\n--- PASO 4: VISITANTE CONSULTA MONITOR (Prueba de seguridad) ---")
    auth.login("visitante_01")
    # Intentará ver las finanzas, el sistema debe bloquearlo:
    museo.calcular_valoracion_total() 
    # El visitante ve el catálogo (ambas obras están no expuestas ahora):
    museo.mostrar_catalogo_publico()
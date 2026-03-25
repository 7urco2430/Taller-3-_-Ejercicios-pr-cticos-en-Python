from abc import ABC, abstractmethod
from datetime import datetime

# ==========================================
# 1. INTERFACES (Principios S.O.L.I.D - DIP)
# ==========================================

class IMetodoPago(ABC):
    @abstractmethod
    def procesar_transaccion(self, monto: float) -> bool:
        pass

class IServicioInventario(ABC):
    @abstractmethod
    def consultar_disponibilidad(self, codigo: str) -> int:
        pass
    
    @abstractmethod
    def descontar_stock(self, codigo: str, cantidad: int) -> bool:
        pass

class IServicioTransporte(ABC):
    @abstractmethod
    def coordinar_entrega(self, direccion_origen: str, direccion_destino: str) -> str:
        pass

# ==========================================
# 2. IMPLEMENTACIONES DE LAS INTERFACES
# ==========================================

class PagoTarjetaCredito(IMetodoPago):
    def procesar_transaccion(self, monto: float) -> bool:
        print(f"💳 [Pago] Procesando pago de ${monto} con Tarjeta de Crédito... Aprobado.")
        return True

class InventarioLocal(IServicioInventario):
    def __init__(self):
        self.stock = {"P001": 10, "P002": 5}  # Simulación de base de datos

    def consultar_disponibilidad(self, codigo: str) -> int:
        return self.stock.get(codigo, 0)

    def descontar_stock(self, codigo: str, cantidad: int) -> bool:
        if self.stock.get(codigo, 0) >= cantidad:
            self.stock[codigo] -= cantidad
            return True
        return False

class TransportadoraServientrega(IServicioTransporte):
    def coordinar_entrega(self, direccion_origen: str, direccion_destino: str) -> str:
        guia = f"GUIA-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        print(f"🚚 [Logística] Despachado con Servientrega. Guía: {guia}")
        return guia

# ==========================================
# 3. CLASES DE ENTIDAD (Dominio)
# ==========================================

class Producto:
    def __init__(self, codigo: str, descripcion: str, precio: float):
        self.codigo = codigo
        self.descripcion = descripcion
        self.precio = precio

    def __str__(self):
        return f"[{self.codigo}] {self.descripcion} - ${self.precio}"

class Catalogo:
    def __init__(self):
        self.productos = []

    def agregar_producto(self, producto: Producto):
        self.productos.append(producto)

    def mostrar_catalogo(self, inventario: IServicioInventario):
        print("\n--- 📖 CATÁLOGO DE TELEVENTAS ---")
        for p in self.productos:
            disp = inventario.consultar_disponibilidad(p.codigo)
            print(f"{p} (Disponibles: {disp})")
        print("---------------------------------\n")

class Queja:
    def __init__(self, cliente_nombre: str, motivo: str):
        self.id_queja = f"QJ-{datetime.now().strftime('%M%S')}"
        self.cliente = cliente_nombre
        self.motivo = motivo
        self.fecha = datetime.now()

    def enviar_a_gerencia(self):
        print(f"⚠️ [Gerencia] Nueva queja recibida ({self.id_queja}) de {self.cliente}: {self.motivo}")

class OrdenCompra:
    def __init__(self, cliente_nombre: str, metodo_pago: IMetodoPago):
        self.id_orden = f"ORD-{datetime.now().strftime('%M%S')}"
        self.cliente_nombre = cliente_nombre
        self.metodo_pago = metodo_pago
        self.productos = []
        self.estado = "Pendiente"

    def agregar_producto(self, producto: Producto):
        self.productos.append(producto)

    def calcular_total(self) -> float:
        return sum([p.precio for p in self.productos])

    def confirmar_orden(self, inventario: IServicioInventario):
        total = self.calcular_total()
        if self.metodo_pago.procesar_transaccion(total):
            for p in self.productos:
                inventario.descontar_stock(p.codigo, 1)
            self.estado = "Confirmada"
            print(f"✅ [Orden] Orden {self.id_orden} confirmada exitosamente.")
        else:
            self.estado = "Rechazada"

class Pedido:
    def __init__(self, orden: OrdenCompra):
        self.orden = orden
        self.empaquetado = False

    def armar_pedido(self):
        if self.orden.estado == "Confirmada":
            self.empaquetado = True
            print(f"📦 [Depósito] Pedido de la orden {self.orden.id_orden} armado y empaquetado.")
        
    def despachar(self, transportadora: IServicioTransporte):
        if self.empaquetado:
            transportadora.coordinar_entrega("Bodega Central", "Dirección Cliente")

# ==========================================
# 4. SIMULACIÓN DEL FLUJO (Pruebas de consola)
# ==========================================

if __name__ == "__main__":
    # 1. Inicializar servicios externos
    inventario = InventarioLocal()
    metodo_pago = PagoTarjetaCredito()
    transportadora = TransportadoraServientrega()

    # 2. Configurar Catálogo
    catalogo = Catalogo()
    prod1 = Producto("P001", "Televisor Smart 50'", 1500.0)
    prod2 = Producto("P002", "Licuadora Portátil", 120.0)
    catalogo.agregar_producto(prod1)
    catalogo.agregar_producto(prod2)

    # 3. Flujo del Cliente
    print("👤 CLIENTE: Consulta el catálogo")
    catalogo.mostrar_catalogo(inventario)

    print("👤 CLIENTE: Crea una orden de compra por un Televisor")
    orden = OrdenCompra("Juan Pérez", metodo_pago)
    orden.agregar_producto(prod1)
    orden.confirmar_orden(inventario)

    # 4. Flujo del Agente de Depósito
    print("\n👷 AGENTE DEPÓSITO: Procesa la orden")
    pedido = Pedido(orden)
    pedido.armar_pedido()
    pedido.despachar(transportadora)

    # 5. Flujo de Queja
    print("\n👤 CLIENTE: Presenta una queja por demora (Simulación)")
    queja = Queja("Juan Pérez", "El pedido no ha llegado a la hora acordada.")
    queja.enviar_a_gerencia()

    print("\n📦 CATÁLOGO ACTUALIZADO (Verificando stock):")
    catalogo.mostrar_catalogo(inventario)
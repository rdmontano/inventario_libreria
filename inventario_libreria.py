import sqlite3
from typing import Dict, List, Optional

class Producto:
    """Clase que representa un producto en el inventario"""
    
    def __init__(self, id_producto: int, nombre: str, cantidad: int, precio: float):
        self._id = id_producto
        self._nombre = nombre
        self._cantidad = cantidad
        self._precio = precio
    
    # Métodos getter
    @property
    def id(self) -> int:
        return self._id
    
    @property
    def nombre(self) -> str:
        return self._nombre
    
    @property
    def cantidad(self) -> int:
        return self._cantidad
    
    @property
    def precio(self) -> float:
        return self._precio
    
    # Métodos setter
    @nombre.setter
    def nombre(self, nuevo_nombre: str):
        self._nombre = nuevo_nombre
    
    @cantidad.setter
    def cantidad(self, nueva_cantidad: int):
        if nueva_cantidad >= 0:
            self._cantidad = nueva_cantidad
        else:
            raise ValueError("La cantidad no puede ser negativa")
    
    @precio.setter
    def precio(self, nuevo_precio: float):
        if nuevo_precio >= 0:
            self._precio = nuevo_precio
        else:
            raise ValueError("El precio no puede ser negativo")
    
    def __str__(self) -> str:
        return f"ID: {self._id}, Nombre: {self._nombre}, Cantidad: {self._cantidad}, Precio: ${self._precio:.2f}"


class Inventario:
    """Clase que gestiona el inventario de productos utilizando un diccionario para acceso rápido por ID"""
    
    def __init__(self):
        # Usamos un diccionario para acceso rápido por ID (O(1) para búsquedas por ID)
        self._productos: Dict[int, Producto] = {}
        # Conexión a la base de datos SQLite
        self._conn = sqlite3.connect('inventario_libreria.db')
        self._crear_tabla()
        self._cargar_desde_bd()
    
    def _crear_tabla(self):
        """Crea la tabla de productos en la base de datos si no existe"""
        cursor = self._conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                cantidad INTEGER NOT NULL,
                precio REAL NOT NULL
            )
        ''')
        self._conn.commit()
    
    def _cargar_desde_bd(self):
        """Carga los productos desde la base de datos al diccionario en memoria"""
        cursor = self._conn.cursor()
        cursor.execute('SELECT id, nombre, cantidad, precio FROM productos')
        filas = cursor.fetchall()
        
        for fila in filas:
            id_producto, nombre, cantidad, precio = fila
            self._productos[id_producto] = Producto(id_producto, nombre, cantidad, precio)
    
    def añadir_producto(self, producto: Producto):
        """Añade un nuevo producto al inventario"""
        if producto.id in self._productos:
            raise ValueError(f"Ya existe un producto con ID {producto.id}")
        
        self._productos[producto.id] = producto
        
        # Guardar en la base de datos
        cursor = self._conn.cursor()
        cursor.execute(
            'INSERT INTO productos (id, nombre, cantidad, precio) VALUES (?, ?, ?, ?)',
            (producto.id, producto.nombre, producto.cantidad, producto.precio)
        )
        self._conn.commit()
    
    def eliminar_producto(self, id_producto: int):
        """Elimina un producto del inventario por su ID"""
        if id_producto not in self._productos:
            raise ValueError(f"No existe un producto con ID {id_producto}")
        
        del self._productos[id_producto]
        
        # Eliminar de la base de datos
        cursor = self._conn.cursor()
        cursor.execute('DELETE FROM productos WHERE id = ?', (id_producto,))
        self._conn.commit()
    
    def actualizar_producto(self, id_producto: int, cantidad: Optional[int] = None, precio: Optional[float] = None):
        """Actualiza la cantidad o precio de un producto existente"""
        if id_producto not in self._productos:
            raise ValueError(f"No existe un producto con ID {id_producto}")
        
        producto = self._productos[id_producto]
        actualizaciones = []
        parametros = []
        
        if cantidad is not None:
            producto.cantidad = cantidad
            actualizaciones.append("cantidad = ?")
            parametros.append(cantidad)
        
        if precio is not None:
            producto.precio = precio
            actualizaciones.append("precio = ?")
            parametros.append(precio)
        
        if actualizaciones:
            # Actualizar en la base de datos
            cursor = self._conn.cursor()
            query = f"UPDATE productos SET {', '.join(actualizaciones)} WHERE id = ?"
            parametros.append(id_producto)
            cursor.execute(query, parametros)
            self._conn.commit()
    
    def buscar_por_nombre(self, nombre: str) -> List[Producto]:
        """Busca productos por nombre (búsqueda parcial case-insensitive)"""
        # Usamos una lista para los resultados ya que pueden haber múltiples coincidencias
        resultados = []
        nombre_lower = nombre.lower()
        
        for producto in self._productos.values():
            if nombre_lower in producto.nombre.lower():
                resultados.append(producto)
        
        return resultados
    
    def mostrar_todos(self) -> List[Producto]:
        """Devuelve todos los productos del inventario"""
        # Convertimos los valores del diccionario a una lista
        return list(self._productos.values())
    
    def __del__(self):
        """Cierra la conexión a la base de datos cuando el objeto es destruido"""
        self._conn.close()


class InterfazUsuario:
    """Clase para manejar la interfaz de usuario por consola"""
    
    def __init__(self):
        self.inventario = Inventario()
    
    def mostrar_menu(self):
        """Muestra el menú principal y maneja las opciones"""
        while True:
            print("\n--- Sistema de Gestión de Inventario - Librería ---")
            print("1. Añadir producto")
            print("2. Eliminar producto")
            print("3. Actualizar producto")
            print("4. Buscar producto por nombre")
            print("5. Mostrar todos los productos")
            print("6. Salir")
            
            opcion = input("Seleccione una opción: ")
            
            try:
                if opcion == '1':
                    self._añadir_producto()
                elif opcion == '2':
                    self._eliminar_producto()
                elif opcion == '3':
                    self._actualizar_producto()
                elif opcion == '4':
                    self._buscar_producto()
                elif opcion == '5':
                    self._mostrar_productos()
                elif opcion == '6':
                    print("Saliendo del sistema...")
                    break
                else:
                    print("Opción no válida. Por favor, seleccione una opción del 1 al 6.")
            except Exception as e:
                print(f"Error: {e}")
    
    def _añadir_producto(self):
        """Maneja la adición de un nuevo producto"""
        print("\n--- Añadir nuevo producto ---")
        
        try:
            id_producto = int(input("ID del producto: "))
            nombre = input("Nombre: ")
            cantidad = int(input("Cantidad: "))
            precio = float(input("Precio: "))
            
            producto = Producto(id_producto, nombre, cantidad, precio)
            self.inventario.añadir_producto(producto)
            print("Producto añadido exitosamente.")
        except ValueError as e:
            print(f"Error en los datos ingresados: {e}")
        except Exception as e:
            print(f"Error al añadir producto: {e}")
    
    def _eliminar_producto(self):
        """Maneja la eliminación de un producto"""
        print("\n--- Eliminar producto ---")
        
        try:
            id_producto = int(input("ID del producto a eliminar: "))
            self.inventario.eliminar_producto(id_producto)
            print("Producto eliminado exitosamente.")
        except ValueError as e:
            print(f"Error en los datos ingresados: {e}")
        except Exception as e:
            print(f"Error al eliminar producto: {e}")
    
    def _actualizar_producto(self):
        """Maneja la actualización de un producto existente"""
        print("\n--- Actualizar producto ---")
        
        try:
            id_producto = int(input("ID del producto a actualizar: "))
            
            # Preguntar qué campos actualizar
            actualizar_cantidad = input("¿Actualizar cantidad? (s/n): ").lower() == 's'
            actualizar_precio = input("¿Actualizar precio? (s/n): ").lower() == 's'
            
            cantidad = None
            precio = None
            
            if actualizar_cantidad:
                cantidad = int(input("Nueva cantidad: "))
            
            if actualizar_precio:
                precio = float(input("Nuevo precio: "))
            
            self.inventario.actualizar_producto(id_producto, cantidad, precio)
            print("Producto actualizado exitosamente.")
        except ValueError as e:
            print(f"Error en los datos ingresados: {e}")
        except Exception as e:
            print(f"Error al actualizar producto: {e}")
    
    def _buscar_producto(self):
        """Maneja la búsqueda de productos por nombre"""
        print("\n--- Buscar producto por nombre ---")
        
        try:
            nombre = input("Nombre a buscar: ")
            resultados = self.inventario.buscar_por_nombre(nombre)
            
            if resultados:
                print("\nResultados de la búsqueda:")
                for producto in resultados:
                    print(producto)
            else:
                print("No se encontraron productos con ese nombre.")
        except Exception as e:
            print(f"Error al buscar producto: {e}")
    
    def _mostrar_productos(self):
        """Muestra todos los productos del inventario"""
        print("\n--- Todos los productos en el inventario ---")
        
        try:
            productos = self.inventario.mostrar_todos()
            
            if productos:
                for producto in productos:
                    print(producto)
            else:
                print("El inventario está vacío.")
        except Exception as e:
            print(f"Error al mostrar productos: {e}")


# Punto de entrada del programa
if __name__ == "__main__":
    interfaz = InterfazUsuario()
    interfaz.mostrar_menu()
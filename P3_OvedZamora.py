import json
from tkinter import filedialog
import tkinter as tk
from tkinter import messagebox

# Clase base para los nodos del arbol.
class Nodo:

    # Inicializa el tipo de nodo.
    def __init__(self, tipo):
        self.tipo = tipo

# Representa una pregunta con dos posibles caminos.
class NodoPregunta(Nodo):

    # Guarda la pregunta y prepara sus dos hijos.
    def __init__(self, pregunta):
        super().__init__("pregunta")
        self.pregunta = pregunta
        self.hijo_si = None
        self.hijo_no = None


# Representa una respuesta final del arbol.
class NodoRespuesta(Nodo):

    # Guarda el texto de la respuesta.
    def __init__(self, respuesta):
        super().__init__("respuesta")
        self.respuesta = respuesta

# Construye el arbol de decision inicial.
class ArbolDecision:

    # Inicializa los elementos de la clase.
    def __init__(self):
        pregunta = NodoPregunta("¿Es un animal?")
        respuesta1 = NodoRespuesta("Perro")
        respuesta2 = NodoRespuesta("Computadora")

        pregunta.hijo_si = respuesta1
        pregunta.hijo_no = respuesta2

        self.raiz = pregunta

# Se encarga de cargar y guardar el arbol en archivos JSON.
class GestorArchivos:

    # Lee un archivo JSON y reconstruye el arbol.
    def cargar_arbol(self, ruta):
        with open(ruta, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        raiz = self.crear_nodo(datos)

        if not isinstance(raiz, NodoPregunta):
            raise ValueError("El arbol debe comenzar con una pregunta.")

        return raiz

    # Crea cada nodo segun la informacion del archivo.
    def crear_nodo(self, datos):
        if not isinstance(datos, dict):
            raise ValueError("Estructura de nodo incorrecta.")

        tipo = datos.get("tipo")

        if tipo == "respuesta":
            respuesta = datos.get("respuesta")

            if not isinstance(respuesta, str) or not respuesta.strip():
                raise ValueError("La respuesta esta vacia o es incorrecta.")

            return NodoRespuesta(respuesta)

        elif tipo == "pregunta":
            pregunta = datos.get("pregunta")

            if not isinstance(pregunta, str) or not pregunta.strip():
                raise ValueError("La pregunta esta vacia o es incorrecta.")

            if "hijo_si" not in datos or "hijo_no" not in datos:
                raise ValueError("La pregunta debe tener dos hijos.")

            nodo = NodoPregunta(pregunta)
            nodo.hijo_si = self.crear_nodo(datos["hijo_si"])
            nodo.hijo_no = self.crear_nodo(datos["hijo_no"])

            return nodo

        else:
            raise ValueError("Tipo de nodo desconocido.")

    
    # Guarda el arbol actual en el archivo indicado.
    def guardar_arbol(self, raiz, ruta):
        datos = self.convertir_nodo(raiz)

        with open(ruta, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, ensure_ascii=False, indent=4)


    # Convierte los nodos a una estructura compatible con JSON.
    def convertir_nodo(self, nodo):
        if nodo.tipo == "respuesta":
            return {
                "tipo": "respuesta",
                "respuesta": nodo.respuesta
            }

        return {
            "tipo": "pregunta",
            "pregunta": nodo.pregunta,
            "hijo_si": self.convertir_nodo(nodo.hijo_si),
            "hijo_no": self.convertir_nodo(nodo.hijo_no)
        }

# Controla las ventanas y la interaccion con el usuario.
class PantallaInicial:

    # Inicializa los elementos de la clase.
    def __init__(self):
        self.ventana = tk.Tk()
        self.ventana.title("Arbol de Decision Interactivo")
        self.ventana.geometry("750x550")
        self.ventana.resizable(False, False)

        self.arbol = ArbolDecision()
        self.gestor = GestorArchivos()
        self.ruta_arbol = "predeterminado.json"

        self.mostrar_menu()

    # Permite seleccionar y cargar un archivo de arbol.
    def cargar(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar arbol",
            filetypes=[("Archivos JSON", "*.json")]
        )

        if ruta:
            try:
                raiz = self.gestor.cargar_arbol(ruta)
                self.arbol.raiz = raiz
                self.ruta_arbol = ruta

                messagebox.showinfo(
                    "Exito",
                    "Arbol cargado correctamente."
                )

            except (OSError, json.JSONDecodeError, ValueError) as error:
                messagebox.showerror(
                    "Error al cargar",
                    str(error)
                )


    # Reinicia el recorrido desde la raiz del arbol.
    def iniciar_partida(self):
        self.nodo_actual = self.arbol.raiz
        self.nodo_anterior = None
        self.rama_anterior = None
        self.mostrar_partida()

    # Construye la pantalla donde se responden las preguntas.
    def mostrar_partida(self):
        for elemento in self.ventana.winfo_children():
            elemento.destroy()

        titulo = tk.Label(
            self.ventana,
            text="Arbol de Decision Interactivo",
            font=("Arial", 22, "bold")
        )
        titulo.pack(pady=25)

        instrucciones = tk.Label(
            self.ventana,
            text="Responde las siguientes preguntas con Si o No.",
            font=("Arial", 12)
        )
        instrucciones.pack(pady=10)

        self.pregunta = tk.Label(
            self.ventana,
            text=self.nodo_actual.pregunta,
            font=("Arial", 20, "bold"),
            width=35,
            height=4,
            relief="groove"
        )
        self.pregunta.pack(pady=30)

        botones = tk.Frame(self.ventana)
        botones.pack(pady=15)

        self.boton_si = tk.Button(
            botones,
            text="SI",
            font=("Arial", 14, "bold"),
            width=12,
            height=2,
            bg="#4CAF50",
            fg="white",
            command=lambda: self.responder("si")
        )
        self.boton_si.pack(side="left", padx=15)

        self.boton_no = tk.Button(
            botones,
            text="NO",
            font=("Arial", 14, "bold"),
            width=12,
            height=2,
            bg="#E53935",
            fg="white",
            command=lambda: self.responder("no")
        )
        self.boton_no.pack(side="left", padx=15)

        self.mensaje = tk.Label(
            self.ventana,
            text="Aqui apareceran los mensajes del sistema.",
            font=("Arial", 11)
        )
        self.mensaje.pack(pady=25)

        boton_menu = tk.Button(
            self.ventana,
            text="Volver al menu",
            font=("Arial", 11),
            width=18,
            command=self.mostrar_menu
        )
        boton_menu.pack(pady=10)

    # Muestra las opciones principales de la aplicacion.
    def mostrar_menu(self):
        for elemento in self.ventana.winfo_children():
            elemento.destroy()

        titulo = tk.Label(
            self.ventana,
            text="Arbol de Decision Interactivo",
            font=("Arial", 22, "bold")
        )
        titulo.pack(pady=25)

        instrucciones = tk.Label(
            self.ventana,
            text="Piensa en algo y respondere preguntas\npara intentar adivinarlo.",
            font=("Arial", 12),
            justify="center"
        )
        instrucciones.pack(pady=15)

        tk.Button(
            self.ventana,
            text="Iniciar partida",
            font=("Arial", 12),
            width=25,
            command=self.iniciar_partida
        ).pack(pady=10)

        tk.Button(
            self.ventana,
            text="Cargar arbol",
            font=("Arial", 12),
            width=25,
            command=self.cargar
        ).pack(pady=10)

        tk.Button(
            self.ventana,
            text="Salir",
            font=("Arial", 12),
            width=25,
            command=self.ventana.destroy
        ).pack(pady=10)
    
    # Avanza por el arbol segun la respuesta del usuario.
    def responder(self, respuesta):
        if self.nodo_actual.tipo == "pregunta":
            self.nodo_anterior = self.nodo_actual

            if respuesta == "si":
                self.rama_anterior = "si"
                self.nodo_actual = self.nodo_actual.hijo_si
            else:
                self.rama_anterior = "no"
                self.nodo_actual = self.nodo_actual.hijo_no

            if self.nodo_actual.tipo == "pregunta":
                self.pregunta.config(text=self.nodo_actual.pregunta)
                self.mensaje.config(text="Responde la siguiente pregunta.")
            else:
                self.pregunta.config(
                    text="¿Estabas pensando en " + self.nodo_actual.respuesta + "?"
                )
                self.mensaje.config(text="¿Adivine correctamente?")

        else:
            if respuesta == "si":
                messagebox.showinfo(
                    "¡Victoria!",
                    "¡Adivine correctamente! He ganado."
                )
                self.mostrar_menu()

            else:
                self.mostrar_aprendizaje()


    # Muestra el formulario para agregar una nueva respuesta.
    def mostrar_aprendizaje(self):
        for elemento in self.ventana.winfo_children():
            elemento.destroy()

        titulo = tk.Label(
            self.ventana,
            text="Aprender nueva respuesta",
            font=("Arial", 22, "bold")
        )
        titulo.pack(pady=20)

        tk.Label(
            self.ventana,
            text="¿En que estabas pensando?",
            font=("Arial", 12)
        ).pack(pady=5)

        self.entrada_respuesta = tk.Entry(self.ventana, font=("Arial", 12), width=35)
        self.entrada_respuesta.pack(pady=5)

        tk.Label(
            self.ventana,
            text="Escribe una pregunta que permita diferenciar ambas respuestas:",
            font=("Arial", 12)
        ).pack(pady=15)

        self.entrada_pregunta = tk.Entry(self.ventana, font=("Arial", 12), width=45)
        self.entrada_pregunta.pack(pady=5)

        tk.Label(
            self.ventana,
            text="Para la nueva respuesta, ¿la respuesta a la pregunta es?",
            font=("Arial", 12)
        ).pack(pady=15)

        self.respuesta_correcta = tk.StringVar(value="si")

        tk.Radiobutton(
            self.ventana,
            text="Si",
            variable=self.respuesta_correcta,
            value="si",
            font=("Arial", 12)
        ).pack()

        tk.Radiobutton(
            self.ventana,
            text="No",
            variable=self.respuesta_correcta,
            value="no",
            font=("Arial", 12)
        ).pack()

        tk.Button(
            self.ventana,
            text="Enviar respuestas",
            font=("Arial", 12),
            command=self.procesar_aprendizaje
        ).pack(pady=20)


    # Inserta la nueva informacion y guarda el arbol actualizado.
    def procesar_aprendizaje(self):
        respuesta_nueva = self.entrada_respuesta.get().strip()
        pregunta_nueva = self.entrada_pregunta.get().strip()
        respuesta = self.respuesta_correcta.get()

        if not respuesta_nueva or not pregunta_nueva:
            messagebox.showerror(
                "Datos incompletos",
                "Debes escribir una respuesta y una pregunta."
            )
            return

        nueva_pregunta = NodoPregunta(pregunta_nueva)
        nueva_respuesta = NodoRespuesta(respuesta_nueva)

        if respuesta == "si":
            nueva_pregunta.hijo_si = nueva_respuesta
            nueva_pregunta.hijo_no = self.nodo_actual
        else:
            nueva_pregunta.hijo_si = self.nodo_actual
            nueva_pregunta.hijo_no = nueva_respuesta

        if self.nodo_anterior is None:
            self.arbol.raiz = nueva_pregunta
        elif self.rama_anterior == "si":
            self.nodo_anterior.hijo_si = nueva_pregunta
        else:
            self.nodo_anterior.hijo_no = nueva_pregunta

        try:
            self.gestor.guardar_arbol(
                self.arbol.raiz,
                self.ruta_arbol
            )

        except OSError as error:
            messagebox.showerror(
                "Error al guardar",
                "No se pudo guardar el arbol actualizado.\n" + str(error)
            )

        else:
            messagebox.showinfo(
                "Aprendizaje completado",
                "¡He aprendido una nueva respuesta y he guardado el arbol!"
            )

        self.mostrar_menu()

    # Inicia el ciclo principal de Tkinter.
    def ejecutar(self):
        self.ventana.mainloop()

pantalla = PantallaInicial()
pantalla.ejecutar()

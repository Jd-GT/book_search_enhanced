import pandas as pd
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from collections import defaultdict


class RecomendadorLibros:
    def __init__(self, root):
        self.root = root
        self.root.title("SISTEMA DE RECOMENDACIÓN - BIBLIOTECA DIGITAL")
        self.root.geometry("1100x800")
        
        # Paleta Cyberpunk
        self.bg_dark = "#0a0e27"          
        self.bg_panel = "#151932"        
        self.accent_cyan = "#00d9ff"      
        self.accent_purple = "#b537f2"     
        self.accent_pink = "#ff006e"      
        self.text_primary = "#e0e0e0"      
        self.text_secondary = "#8892b0"    
        self.border_glow = "#7b2cbf"     
        
        self.root.configure(bg=self.bg_dark)
        
        # Cargar base de datos
        try:
            self.libros = pd.read_csv('libros.csv')
            self.grafo = self.construir_grafo()
        except FileNotFoundError:
            messagebox.showerror("ERROR DE SISTEMA", "No se encontró el archivo libros.csv\nAsegúrate de que esté en la misma carpeta")
            self.root.destroy()
            return
        except Exception as e:
            messagebox.showerror("ERROR CRÍTICO", f"Error al cargar la base de datos: {str(e)}")
            self.root.destroy()
            return
        
        self.crear_interfaz()
    
    def construir_grafo(self):
        """Construye el grafo conectando libros por género y autores compartidos"""
        grafo = defaultdict(list)
        
        print("Construyendo grafo...")
        for i, libro_i in self.libros.iterrows():
            autores_i = set(str(libro_i['autores']).split(';'))
            genero_i = libro_i['genero']
            
            for j, libro_j in self.libros.iterrows():
                if i == j:
                    continue
                
                autores_j = set(str(libro_j['autores']).split(';'))
                genero_j = libro_j['genero']
                
                # Conectar por género o autor común
                if genero_i == genero_j or len(autores_i & autores_j) > 0:
                    grafo[libro_i['titulo']].append({
                        'titulo': libro_j['titulo'],
                        'autores': libro_j['autores'],
                        'genero': libro_j['genero'],
                        'año': libro_j['año'],
                        'descripcion': libro_j['descripcion']
                    })
        
        print(f"Grafo construido: {len(grafo)} nodos con conexiones")
        return grafo
    
    def crear_interfaz(self):
        """Crea toda la interfaz gráfica con tema cyberpunk"""
        
        # Título principal con efecto neón
        titulo = tk.Label(
            self.root, 
            text="[ SISTEMA DE RECOMENDACIÓN DE LIBROS ]", 
            font=("Courier New", 22, "bold"),
            bg=self.bg_dark,
            fg=self.accent_cyan,
            pady=15
        )
        titulo.pack(pady=(20, 5))
        
        # Subtítulo
        subtitulo = tk.Label(
            self.root,
            text=">> BÚSQUEDA BASADO EN GRAFOS Y ALGORITMOS BFS <<",
            font=("Courier New", 9),
            bg=self.bg_dark,
            fg=self.accent_purple
        )
        subtitulo.pack(pady=(0, 20))
        
        # Frame para búsqueda
        frame_busqueda = tk.Frame(self.root, bg=self.bg_panel, highlightbackground=self.border_glow, highlightthickness=2)
        frame_busqueda.pack(pady=10, padx=30, fill="x")
        
        tk.Label(
            frame_busqueda, 
            text="[ BUSCAR ]", 
            font=("Courier New", 10, "bold"),
            bg=self.bg_panel,
            fg=self.accent_cyan
        ).pack(side="left", padx=10, pady=10)
        
        self.entrada_busqueda = tk.Entry(
            frame_busqueda, 
            font=("Courier New", 11), 
            width=50,
            bg=self.bg_dark,
            fg=self.text_primary,
            insertbackground=self.accent_cyan,
            relief="flat",
            borderwidth=2
        )
        self.entrada_busqueda.pack(side="left", padx=5, pady=10)
        self.entrada_busqueda.bind('<KeyRelease>', self.filtrar_libros)
        
        btn_limpiar = tk.Button(
            frame_busqueda,
            text="RESET",
            command=self.limpiar_busqueda,
            bg=self.accent_pink,
            fg="white",
            font=("Courier New", 9, "bold"),
            cursor="hand2",
            relief="flat",
            borderwidth=0,
            padx=15,
            pady=5,
            activebackground=self.accent_purple
        )
        btn_limpiar.pack(side="left", padx=10, pady=10)
        
        # Frame para la lista de libros
        frame_lista = tk.LabelFrame(
            self.root, 
            text=" LIBROS DISPONIBLES ", 
            font=("Courier New", 11, "bold"),
            bg=self.bg_panel,
            fg=self.accent_purple,
            labelanchor="n",
            relief="groove",
            borderwidth=3,
            highlightbackground=self.border_glow,
            highlightthickness=1
        )
        frame_lista.pack(pady=15, padx=30, fill="both", expand=True)
        
        # Scrollbar y Listbox
        scrollbar = tk.Scrollbar(frame_lista, bg=self.bg_panel)
        scrollbar.pack(side="right", fill="y")
        
        self.lista_libros = tk.Listbox(
            frame_lista,
            font=("Courier New", 10),
            height=8,
            yscrollcommand=scrollbar.set,
            selectmode="single",
            bg=self.bg_dark,
            fg=self.text_primary,
            selectbackground=self.accent_purple,
            selectforeground="white",
            relief="flat",
            borderwidth=0,
            highlightthickness=0
        )
        self.lista_libros.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.config(command=self.lista_libros.yview)
        
        # Llenar listbox con todos los libros
        self.actualizar_lista_libros(self.libros['titulo'].tolist())
        
        # Botón para obtener recomendaciones
        btn_recomendar = tk.Button(
            self.root,
            text="[ EJECUTAR ALGORITMO DE RECOMENDACIÓN ]",
            command=self.obtener_recomendaciones,
            bg=self.accent_cyan,
            fg=self.bg_dark,
            font=("Courier New", 12, "bold"),
            height=2,
            cursor="hand2",
            relief="flat",
            borderwidth=0,
            activebackground=self.accent_purple,
            activeforeground="white"
        )
        btn_recomendar.pack(pady=15, padx=30, fill="x")
        
        # Frame para mostrar recomendaciones
        frame_recomendaciones = tk.LabelFrame(
            self.root,
            text=" RESULTADOS DE RECOMENDACIÓN ",
            font=("Courier New", 11, "bold"),
            bg=self.bg_panel,
            fg=self.accent_pink,
            labelanchor="n",
            relief="groove",
            borderwidth=3,
            highlightbackground=self.border_glow,
            highlightthickness=1
        )
        frame_recomendaciones.pack(pady=10, padx=30, fill="both", expand=True)
        
        self.texto_recomendaciones = scrolledtext.ScrolledText(
            frame_recomendaciones,
            font=("Courier New", 9),
            height=10,
            wrap=tk.WORD,
            bg=self.bg_dark,
            fg=self.text_primary,
            relief="flat",
            borderwidth=0,
            insertbackground=self.accent_cyan
        )
        self.texto_recomendaciones.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Mensaje inicial
        self.texto_recomendaciones.insert(
            tk.END,
            ">> Sistema en espera...\n>> Selecciona un libro y ejecuta el algoritmo para obtener recomendaciones.",
            "inicial"
        )
        self.texto_recomendaciones.tag_config("inicial", foreground=self.text_secondary, font=("Courier New", 9, "italic"))
        
        # Frame para estadísticas
        frame_stats = tk.Frame(self.root, bg=self.bg_dark)
        frame_stats.pack(pady=10, padx=30, fill="x")
        
        self.label_stats = tk.Label(
            frame_stats,
            text=f"[ DB: {len(self.libros)} LIBROS | GÉNEROS: {self.libros['genero'].nunique()} | ENGINE: GRAPH-BASED BFS ]",
            font=("Courier New", 8),
            bg=self.bg_dark,
            fg=self.text_secondary
        )
        self.label_stats.pack()
    
    def actualizar_lista_libros(self, titulos):
        """Actualiza la lista de libros mostrada"""
        self.lista_libros.delete(0, tk.END)
        for titulo in titulos:
            self.lista_libros.insert(tk.END, f"  > {titulo}")
    
    def filtrar_libros(self, event=None):
        """Filtra libros según el texto de búsqueda"""
        termino = self.entrada_busqueda.get().lower()
        if termino:
            libros_filtrados = [
                titulo for titulo in self.libros['titulo'].tolist()
                if termino in titulo.lower()
            ]
        else:
            libros_filtrados = self.libros['titulo'].tolist()
        
        self.actualizar_lista_libros(libros_filtrados)
        
        # Actualizar estadísticas
        self.label_stats.config(
            text=f"[ MOSTRANDO: {len(libros_filtrados)} | TOTAL: {len(self.libros)} | GÉNEROS: {self.libros['genero'].nunique()} ]"
        )
    
    def limpiar_busqueda(self):
        """Limpia el campo de búsqueda"""
        self.entrada_busqueda.delete(0, tk.END)
        self.actualizar_lista_libros(self.libros['titulo'].tolist())
        self.label_stats.config(
            text=f"[ DB: {len(self.libros)} LIBROS | GÉNEROS: {self.libros['genero'].nunique()} | ENGINE: GRAPH-BASED BFS ]"
        )
    
    def obtener_recomendaciones(self):
        """Obtiene y muestra recomendaciones basadas en el libro seleccionado usando el grafo"""
        seleccion = self.lista_libros.curselection()
        
        if not seleccion:
            messagebox.showwarning(
                "ALERTA DEL SISTEMA",
                "Debes seleccionar un libro de la lista primero"
            )
            return
        
        libro_texto = self.lista_libros.get(seleccion[0])
        libro_seleccionado = libro_texto.replace("  > ", "")
        
        # Obtener información del libro seleccionado
        info_libro = self.libros[self.libros['titulo'] == libro_seleccionado].iloc[0]
        
        # Obtener recomendaciones del grafo (algoritmo BFS)
        recomendaciones = self.grafo.get(libro_seleccionado, [])
        
        # Eliminar duplicados y limitar a 5
        titulos_vistos = set()
        recomendaciones_unicas = []
        for rec in recomendaciones:
            if rec['titulo'] not in titulos_vistos and rec['titulo'] != libro_seleccionado:
                recomendaciones_unicas.append(rec)
                titulos_vistos.add(rec['titulo'])
            if len(recomendaciones_unicas) >= 5:
                break
        
        # Mostrar resultados
        self.texto_recomendaciones.delete(1.0, tk.END)
        
        # Información del libro seleccionado
        self.texto_recomendaciones.insert(tk.END, "=" * 95 + "\n", "separador")
        self.texto_recomendaciones.insert(tk.END, "[ LIBRO SELECCIONADO ]\n", "titulo_principal")
        self.texto_recomendaciones.insert(tk.END, "=" * 95 + "\n\n", "separador")
        
        self.texto_recomendaciones.insert(tk.END, "TITULO: ", "label")
        self.texto_recomendaciones.insert(tk.END, f"{info_libro['titulo']}\n", "valor")
        
        self.texto_recomendaciones.insert(tk.END, "AUTORES: ", "label")
        self.texto_recomendaciones.insert(tk.END, f"{info_libro['autores']}\n", "valor")
        
        self.texto_recomendaciones.insert(tk.END, "GENERO: ", "label")
        self.texto_recomendaciones.insert(tk.END, f"{info_libro['genero']}\n", "valor")
        
        self.texto_recomendaciones.insert(tk.END, "AÑO: ", "label")
        self.texto_recomendaciones.insert(tk.END, f"{info_libro['año']}\n", "valor")
        
        self.texto_recomendaciones.insert(tk.END, "DESCRIPCION: ", "label")
        self.texto_recomendaciones.insert(tk.END, f"{info_libro['descripcion']}\n\n", "descripcion")
        
        # Recomendaciones
        self.texto_recomendaciones.insert(tk.END, "=" * 95 + "\n", "separador")
        self.texto_recomendaciones.insert(tk.END, "[ TE RECOMENDAMOS ]\n", "titulo_principal")
        self.texto_recomendaciones.insert(tk.END, "=" * 95 + "\n\n", "separador")
        
        if recomendaciones_unicas:
            for i, rec in enumerate(recomendaciones_unicas, 1):
                self.texto_recomendaciones.insert(tk.END, f"[{i}] ", "numero")
                self.texto_recomendaciones.insert(tk.END, f"{rec['titulo']}\n", "titulo_rec")
                self.texto_recomendaciones.insert(tk.END, f"    AUTORES: {rec['autores']}\n", "detalle")
                self.texto_recomendaciones.insert(tk.END, f"    GENERO: {rec['genero']} | AÑO: {rec['año']}\n", "detalle")
                self.texto_recomendaciones.insert(tk.END, f"    INFO: {rec['descripcion']}\n\n", "descripcion")
        else:
            self.texto_recomendaciones.insert(
                tk.END,
                ">> ERROR: No se encontraron recomendaciones para este libro en el grafo.\n"
            )
        
        # Configurar tags para formato cyberpunk
        self.texto_recomendaciones.tag_config("titulo_principal", font=("Courier New", 13, "bold"), foreground=self.accent_cyan)
        self.texto_recomendaciones.tag_config("label", font=("Courier New", 10, "bold"), foreground=self.accent_purple)
        self.texto_recomendaciones.tag_config("valor", font=("Courier New", 10), foreground=self.text_primary)
        self.texto_recomendaciones.tag_config("descripcion", font=("Courier New", 12, "italic"), foreground=self.text_secondary)
        self.texto_recomendaciones.tag_config("numero", font=("Courier New", 15, "bold"), foreground=self.accent_pink)
        self.texto_recomendaciones.tag_config("titulo_rec", font=("Courier New", 15, "bold"), foreground=self.accent_cyan)
        self.texto_recomendaciones.tag_config("detalle", font=("Courier New", 12), foreground=self.text_secondary)
        self.texto_recomendaciones.tag_config("separador", foreground=self.border_glow)


# Ejecutar la aplicación
if __name__ == "__main__":
    root = tk.Tk()
    app = RecomendadorLibros(root)
    root.mainloop()

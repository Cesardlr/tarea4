#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GUI Cliente JWT para Microservicio de Libros
Tkinter + Flask + JWT + Redis + MariaDB
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import requests
import json
import os
import threading
import time
from datetime import datetime
import xml.etree.ElementTree as ET
import jwt
from pathlib import Path

class JWTBooksGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("JWT Books Client - Microservicio Flask")
        self.root.geometry("1200x800")
        
        # Configuración por defecto
        self.config_file = Path.home() / ".jwt_books_gui_config.json"
        self.base_url = "http://127.0.0.1:5000"
        self.access_token = None
        self.refresh_token = None
        self.health_status = "unknown"
        
        # Crear interfaz PRIMERO
        self.create_widgets()
        
        # Cargar configuración guardada DESPUÉS de crear widgets
        self.load_config()
        
        # Iniciar monitoreo de salud en background
        self.start_health_monitor()
        
        # Log inicial
        self.log_message("GUI iniciada", "INFO")
        
    def load_config(self):
        """Cargar configuración desde archivo local"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.base_url = config.get('base_url', 'http://127.0.0.1:5000')
                    self.access_token = config.get('access_token')
                    self.refresh_token = config.get('refresh_token')
                    self.log_message(f"Configuración cargada desde {self.config_file}", "INFO")
        except Exception as e:
            self.log_message(f"Error cargando configuración: {e}", "ERROR")
    
    def save_config(self):
        """Guardar configuración en archivo local"""
        try:
            config = {
                'base_url': self.base_url,
                'access_token': self.access_token,
                'refresh_token': self.refresh_token,
                'last_updated': datetime.now().isoformat()
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            self.log_message(f"Configuración guardada en {self.config_file}", "INFO")
        except Exception as e:
            self.log_message(f"Error guardando configuración: {e}", "ERROR")
    
    def create_widgets(self):
        """Crear todos los widgets de la interfaz"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # 1. Frame de configuración
        config_frame = ttk.LabelFrame(main_frame, text="Configuración", padding="5")
        config_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(config_frame, text="Base URL:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.url_var = tk.StringVar(value=self.base_url)
        url_entry = ttk.Entry(config_frame, textvariable=self.url_var, width=40)
        url_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        ttk.Button(config_frame, text="Actualizar URL", command=self.update_url).grid(row=0, column=2, padx=(0, 5))
        
        # Semáforo de salud
        self.health_frame = ttk.Frame(config_frame)
        self.health_frame.grid(row=0, column=3, padx=(10, 0))
        self.health_label = ttk.Label(self.health_frame, text="●", font=("Arial", 20))
        self.health_label.grid(row=0, column=0)
        ttk.Label(self.health_frame, text="Salud").grid(row=0, column=1, padx=(5, 0))
        
        config_frame.columnconfigure(1, weight=1)
        
        # 2. Frame de autenticación
        auth_frame = ttk.LabelFrame(main_frame, text="Autenticación", padding="5")
        auth_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Usuario
        ttk.Label(auth_frame, text="Usuario:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.username_var = tk.StringVar()
        ttk.Entry(auth_frame, textvariable=self.username_var, width=20).grid(row=0, column=1, padx=(0, 10))
        
        # Contraseña
        ttk.Label(auth_frame, text="Contraseña:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.password_var = tk.StringVar()
        password_entry = ttk.Entry(auth_frame, textvariable=self.password_var, show="*", width=20)
        password_entry.grid(row=0, column=3, padx=(0, 10))
        
        # Botones de auth
        ttk.Button(auth_frame, text="Login", command=self.login).grid(row=0, column=4, padx=(0, 5))
        ttk.Button(auth_frame, text="Register", command=self.register).grid(row=0, column=5, padx=(0, 5))
        ttk.Button(auth_frame, text="Refresh", command=self.refresh_token_action).grid(row=0, column=6, padx=(0, 5))
        ttk.Button(auth_frame, text="Logout", command=self.logout).grid(row=0, column=7)
        
        # 3. Frame de libros
        books_frame = ttk.LabelFrame(main_frame, text="Gestión de Libros", padding="5")
        books_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Botones de consulta
        ttk.Button(books_frame, text="GET /api/books", command=self.get_all_books).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(books_frame, text="GET por ISBN", command=self.get_book_by_isbn).grid(row=0, column=1, padx=(0, 5))
        ttk.Button(books_frame, text="GET por Formato", command=self.get_books_by_format).grid(row=0, column=2, padx=(0, 5))
        ttk.Button(books_frame, text="GET por Autor", command=self.get_books_by_author).grid(row=0, column=3, padx=(0, 5))
        
        # Frame para formulario de libro
        book_form_frame = ttk.Frame(books_frame)
        book_form_frame.grid(row=1, column=0, columnspan=8, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Campos del libro
        ttk.Label(book_form_frame, text="ISBN:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.isbn_var = tk.StringVar()
        ttk.Entry(book_form_frame, textvariable=self.isbn_var, width=15).grid(row=0, column=1, padx=(0, 10))
        
        ttk.Label(book_form_frame, text="Título:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.title_var = tk.StringVar()
        ttk.Entry(book_form_frame, textvariable=self.title_var, width=20).grid(row=0, column=3, padx=(0, 10))
        
        ttk.Label(book_form_frame, text="Autor:").grid(row=0, column=4, sticky=tk.W, padx=(0, 5))
        self.author_var = tk.StringVar()
        ttk.Entry(book_form_frame, textvariable=self.author_var, width=20).grid(row=0, column=5, padx=(0, 10))
        
        ttk.Label(book_form_frame, text="Formato:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5))
        self.format_var = tk.StringVar()
        format_combo = ttk.Combobox(book_form_frame, textvariable=self.format_var, width=12, 
                                  values=["Físico", "Digital", "Audiolibro"])
        format_combo.grid(row=1, column=1, padx=(0, 10))
        
        ttk.Label(book_form_frame, text="Precio:").grid(row=1, column=2, sticky=tk.W, padx=(0, 5))
        self.price_var = tk.StringVar()
        ttk.Entry(book_form_frame, textvariable=self.price_var, width=10).grid(row=1, column=3, padx=(0, 10))
        
        # Botones CRUD
        ttk.Button(book_form_frame, text="CREATE", command=self.create_book).grid(row=1, column=4, padx=(0, 5))
        ttk.Button(book_form_frame, text="UPDATE", command=self.update_book).grid(row=1, column=5, padx=(0, 5))
        ttk.Button(book_form_frame, text="DELETE", command=self.delete_book).grid(row=1, column=6, padx=(0, 5))
        
        books_frame.columnconfigure(0, weight=1)
        
        # 4. Frame de resultados (tabla de libros)
        results_frame = ttk.LabelFrame(main_frame, text="Resultados", padding="5")
        results_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Treeview para mostrar libros
        columns = ("ISBN", "Título", "Autor", "Formato", "Precio")
        self.tree = ttk.Treeview(results_frame, columns=columns, show="headings", height=8)
        
        # Configurar columnas con anchos apropiados
        self.tree.heading("ISBN", text="ISBN")
        self.tree.heading("Título", text="Título")
        self.tree.heading("Autor", text="Autor")
        self.tree.heading("Formato", text="Formato")
        self.tree.heading("Precio", text="Precio")
        
        self.tree.column("ISBN", width=100)
        self.tree.column("Título", width=200)
        self.tree.column("Autor", width=150)
        self.tree.column("Formato", width=100)
        self.tree.column("Precio", width=80)
        
        # Scrollbar para la tabla
        tree_scroll = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Bind para mostrar detalles del libro seleccionado
        self.tree.bind('<<TreeviewSelect>>', self.on_book_select)
        
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        # 5. Frame de logs
        log_frame = ttk.LabelFrame(main_frame, text="Logs en Vivo", padding="5")
        log_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Área de texto para logs
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, width=80)
        self.log_text.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Botones de utilidades
        util_frame = ttk.Frame(log_frame)
        util_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(util_frame, text="Limpiar Logs", command=self.clear_logs).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(util_frame, text="Guardar Log", command=self.save_log).grid(row=0, column=1, padx=(0, 5))
        ttk.Button(util_frame, text="Copiar cURL", command=self.copy_curl).grid(row=0, column=2, padx=(0, 5))
        ttk.Button(util_frame, text="Decodificar JWT", command=self.decode_jwt).grid(row=0, column=3)
        
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # Variables para el último request
        self.last_request = None
        self.last_response = None
    
    def update_url(self):
        """Actualizar URL base"""
        self.base_url = self.url_var.get().rstrip('/')
        self.log_message(f"URL actualizada a: {self.base_url}", "INFO")
    
    def log_message(self, message, level="INFO"):
        """Agregar mensaje al log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
        # Colorear según el nivel
        if level == "ERROR":
            self.log_text.tag_add("error", f"end-2l", "end-1l")
            self.log_text.tag_config("error", foreground="red")
        elif level == "WARNING":
            self.log_text.tag_add("warning", f"end-2l", "end-1l")
            self.log_text.tag_config("warning", foreground="orange")
        elif level == "SUCCESS":
            self.log_text.tag_add("success", f"end-2l", "end-1l")
            self.log_text.tag_config("success", foreground="green")
    
    def clear_logs(self):
        """Limpiar área de logs"""
        self.log_text.delete(1.0, tk.END)
        self.log_message("Logs limpiados", "INFO")
    
    def save_log(self):
        """Guardar log en archivo"""
        try:
            filename = f"jwt_books_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.log_text.get(1.0, tk.END))
            self.log_message(f"Log guardado en: {filename}", "SUCCESS")
        except Exception as e:
            self.log_message(f"Error guardando log: {e}", "ERROR")
    
    def copy_curl(self):
        """Copiar último request como cURL"""
        if self.last_request:
            try:
                curl_cmd = self.format_curl(self.last_request, self.last_response)
                self.root.clipboard_clear()
                self.root.clipboard_append(curl_cmd)
                self.log_message("cURL copiado al portapapeles", "SUCCESS")
            except Exception as e:
                self.log_message(f"Error generando cURL: {e}", "ERROR")
        else:
            self.log_message("No hay request previo para copiar", "WARNING")
    
    def format_curl(self, request, response):
        """Formatear request como cURL"""
        curl_parts = [f"curl -X {request.method}"]
        
        # Headers
        for key, value in request.headers.items():
            curl_parts.append(f'-H "{key}: {value}"')
        
        # URL
        curl_parts.append(f'"{request.url}"')
        
        # Body si existe
        if hasattr(request, 'body') and request.body:
            curl_parts.append(f"-d '{request.body}'")
        
        return " \\\n  ".join(curl_parts)
    
    def decode_jwt(self):
        """Decodificar y mostrar información del JWT"""
        if self.access_token:
            try:
                # Decodificar sin verificar (solo para mostrar info)
                decoded = jwt.decode(self.access_token, options={"verify_signature": False})
                jwt_info = f"JWT Info:\n"
                jwt_info += f"Subject: {decoded.get('sub', 'N/A')}\n"
                jwt_info += f"Expires: {datetime.fromtimestamp(decoded.get('exp', 0))}\n"
                jwt_info += f"Issued At: {datetime.fromtimestamp(decoded.get('iat', 0))}\n"
                jwt_info += f"Roles: {decoded.get('roles', 'N/A')}\n"
                
                self.log_message(jwt_info, "INFO")
            except Exception as e:
                self.log_message(f"Error decodificando JWT: {e}", "ERROR")
        else:
            self.log_message("No hay token para decodificar", "WARNING")
    
    def make_request(self, method, endpoint, data=None, headers=None):
        """Realizar request HTTP con manejo detallado de errores"""
        if headers is None:
            headers = {}
        
        # Agregar token si existe
        if self.access_token:
            headers['Authorization'] = f'Bearer {self.access_token}'
        
        url = f"{self.base_url}{endpoint}"
        
        try:
            self.log_message(f"{method} {url}", "INFO")
            if data:
                self.log_message(f"Data: {data}", "INFO")
            
            # Realizar request
            if method.upper() == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method.upper() == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method.upper() == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                raise ValueError(f"Método HTTP no soportado: {method}")
            
            # Guardar para cURL
            self.last_request = type('Request', (), {
                'method': method.upper(),
                'url': url,
                'headers': headers,
                'body': json.dumps(data) if data else None
            })()
            self.last_response = response
            
            # Log de respuesta con manejo detallado de errores
            status_code = response.status_code
            self.log_message(f"Status: {status_code}", "INFO")
            self.log_message(f"Headers: {dict(response.headers)}", "INFO")
            
            # Manejar diferentes códigos de estado con mensajes específicos
            if status_code >= 200 and status_code < 300:
                self.log_message(f"Response: {response.text[:500]}...", "INFO")
            elif status_code == 400:
                self.log_message("Error 400: Bad Request - Datos inválidos en la petición", "ERROR")
                self.log_message(f"Response: {response.text}", "ERROR")
            elif status_code == 401:
                self.log_message("Error 401: Unauthorized - Token expirado o inválido", "ERROR")
                self.log_message(f"Response: {response.text}", "ERROR")
            elif status_code == 403:
                self.log_message("Error 403: Forbidden - Sin permisos suficientes", "ERROR")
                self.log_message(f"Response: {response.text}", "ERROR")
            elif status_code == 404:
                self.log_message("Error 404: Not Found - Recurso no encontrado", "ERROR")
                self.log_message(f"Response: {response.text}", "ERROR")
            elif status_code == 409:
                self.log_message("Error 409: Conflict - Conflicto con el estado actual", "ERROR")
                self.log_message(f"Response: {response.text}", "ERROR")
            elif status_code == 422:
                self.log_message("Error 422: Unprocessable Entity - Datos de entrada inválidos", "ERROR")
                self.log_message(f"Response: {response.text}", "ERROR")
            elif status_code == 500:
                self.log_message("Error 500: Internal Server Error - Error interno del servidor", "ERROR")
                self.log_message(f"Response: {response.text}", "ERROR")
            elif status_code == 502:
                self.log_message("Error 502: Bad Gateway - Error de comunicación con servicios externos", "ERROR")
                self.log_message(f"Response: {response.text}", "ERROR")
            elif status_code == 503:
                self.log_message("Error 503: Service Unavailable - Servicio temporalmente no disponible", "ERROR")
                self.log_message(f"Response: {response.text}", "ERROR")
            else:
                self.log_message(f"Status inesperado: {status_code}", "WARNING")
                self.log_message(f"Response: {response.text}", "WARNING")
            
            return response
            
        except requests.exceptions.Timeout:
            self.log_message("Error: Timeout - El servidor no respondió a tiempo (10s)", "ERROR")
            return None
        except requests.exceptions.ConnectionError:
            self.log_message("Error: Connection Error - No se pudo conectar al servidor", "ERROR")
            return None
        except requests.exceptions.HTTPError as e:
            self.log_message(f"Error HTTP: {e}", "ERROR")
            return None
        except requests.exceptions.RequestException as e:
            self.log_message(f"Error en request: {e}", "ERROR")
            return None
        except Exception as e:
            self.log_message(f"Error inesperado: {e}", "ERROR")
            return None
    
    def login(self):
        """Iniciar sesión"""
        username = self.username_var.get()
        password = self.password_var.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Usuario y contraseña son requeridos")
            return
        
        data = {"username": username, "password": password}
        response = self.make_request('POST', '/auth/login', data)
        
        if response and response.status_code == 200:
            try:
                result = response.json()
                self.access_token = result.get('access_token')
                self.refresh_token = result.get('refresh_token')
                
                if not self.access_token:
                    self.log_message("Error: No se recibió access_token en la respuesta", "ERROR")
                    messagebox.showerror("Error", "No se recibió token de acceso")
                    return
                
                self.save_config()
                self.log_message("Login exitoso", "SUCCESS")
                messagebox.showinfo("Éxito", "Login exitoso")
            except json.JSONDecodeError as e:
                self.log_message(f"Error: La respuesta no es JSON válido: {e}", "ERROR")
                messagebox.showerror("Error", "Respuesta del servidor inválida")
            except Exception as e:
                self.log_message(f"Error procesando respuesta de login: {e}", "ERROR")
                messagebox.showerror("Error", "Error procesando respuesta")
        elif response and response.status_code == 401:
            self.log_message("Error 401: Credenciales inválidas", "ERROR")
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")
        elif response and response.status_code == 422:
            self.log_message("Error 422: Datos de login inválidos", "ERROR")
            messagebox.showerror("Error", "Formato de datos inválido")
        elif response and response.status_code == 500:
            self.log_message("Error 500: Error interno del servidor", "ERROR")
            messagebox.showerror("Error", "Error interno del servidor")
        else:
            self.log_message("Login fallido", "ERROR")
            messagebox.showerror("Error", "Login fallido")
    
    def register(self):
        """Registrar nuevo usuario"""
        username = self.username_var.get()
        password = self.password_var.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Usuario y contraseña son requeridos")
            return
        
        data = {"username": username, "password": password}
        response = self.make_request('POST', '/auth/register', data)
        
        if response and response.status_code == 201:
            self.log_message("Usuario registrado exitosamente", "SUCCESS")
            messagebox.showinfo("Éxito", "Usuario registrado exitosamente")
        elif response and response.status_code == 400:
            self.log_message("Error 400: Datos de registro inválidos", "ERROR")
            messagebox.showerror("Error", "Datos de registro inválidos")
        elif response and response.status_code == 409:
            self.log_message("Error 409: Usuario ya existe", "ERROR")
            messagebox.showerror("Error", "El usuario ya existe")
        elif response and response.status_code == 422:
            self.log_message("Error 422: Formato de datos inválido", "ERROR")
            messagebox.showerror("Error", "Formato de datos inválido")
        elif response and response.status_code == 500:
            self.log_message("Error 500: Error interno del servidor", "ERROR")
            messagebox.showerror("Error", "Error interno del servidor")
        else:
            self.log_message("Registro fallido", "ERROR")
            messagebox.showerror("Error", "Registro fallido")
    
    def refresh_token_action(self):
        """Refrescar token"""
        if not self.refresh_token:
            messagebox.showerror("Error", "No hay refresh token disponible")
            return
        
        data = {"refresh_token": self.refresh_token}
        response = self.make_request('POST', '/auth/refresh', data)
        
        if response and response.status_code == 200:
            try:
                result = response.json()
                self.access_token = result.get('access_token')
                self.save_config()
                self.log_message("Token refrescado exitosamente", "SUCCESS")
                messagebox.showinfo("Éxito", "Token refrescado exitosamente")
            except json.JSONDecodeError as e:
                self.log_message(f"Error: La respuesta no es JSON válido: {e}", "ERROR")
                messagebox.showerror("Error", "Respuesta del servidor inválida")
            except Exception as e:
                self.log_message(f"Error procesando refresh: {e}", "ERROR")
                messagebox.showerror("Error", "Error procesando respuesta")
        elif response and response.status_code == 401:
            self.log_message("Error 401: Refresh token inválido o expirado", "ERROR")
            messagebox.showerror("Error", "Refresh token inválido o expirado")
        elif response and response.status_code == 422:
            self.log_message("Error 422: Formato de refresh token inválido", "ERROR")
            messagebox.showerror("Error", "Formato de refresh token inválido")
        elif response and response.status_code == 500:
            self.log_message("Error 500: Error interno del servidor", "ERROR")
            messagebox.showerror("Error", "Error interno del servidor")
        else:
            self.log_message("Refresh fallido", "ERROR")
            messagebox.showerror("Error", "Refresh fallido")
    
    def logout(self):
        """Cerrar sesión"""
        if self.access_token:
            response = self.make_request('POST', '/auth/logout')
            if response and response.status_code == 200:
                self.log_message("Logout exitoso", "SUCCESS")
            else:
                self.log_message("Logout fallido", "WARNING")
        
        self.access_token = None
        self.refresh_token = None
        self.save_config()
        self.log_message("Sesión cerrada localmente", "INFO")
        messagebox.showinfo("Info", "Sesión cerrada")
    
    def start_health_monitor(self):
        """Iniciar monitoreo de salud en background"""
        def monitor():
            while True:
                try:
                    response = requests.get(f"{self.base_url}/health", timeout=5)
                    if response.status_code == 200:
                        self.health_status = "healthy"
                        self.health_label.config(text="●", foreground="green")
                    else:
                        self.health_status = "unhealthy"
                        self.health_label.config(text="●", foreground="orange")
                except:
                    self.health_status = "unreachable"
                    self.health_label.config(text="●", foreground="red")
                
                time.sleep(10)  # Verificar cada 10 segundos
        
        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()
    
    def get_all_books(self):
        """Obtener todos los libros"""
        response = self.make_request('GET', '/api/books')
        if response and response.status_code == 200:
            self.parse_books_xml(response.text)
        else:
            self.log_message("Error obteniendo libros", "ERROR")
    
    def get_book_by_isbn(self):
        """Obtener libro por ISBN"""
        isbn = self.isbn_var.get()
        if not isbn:
            messagebox.showerror("Error", "ISBN es requerido")
            return
        
        # URL encoding para parámetros
        import urllib.parse
        encoded_isbn = urllib.parse.quote(isbn)
        response = self.make_request('GET', f'/api/books/ISBN?isbn={encoded_isbn}')
        
        if response and response.status_code == 200:
            self.parse_books_xml(response.text)
        elif response and response.status_code == 404:
            self.log_message("No se encontró libro con ese ISBN", "WARNING")
            messagebox.showwarning("Advertencia", "No se encontró libro con ese ISBN")
        elif response and response.status_code == 400:
            self.log_message("Error 400: Formato de ISBN inválido", "ERROR")
            messagebox.showerror("Error", "Formato de ISBN inválido")
        elif response and response.status_code == 500:
            self.log_message("Error 500: Error interno del servidor", "ERROR")
            messagebox.showerror("Error", "Error interno del servidor")
        else:
            self.log_message("Error obteniendo libro por ISBN", "ERROR")
            messagebox.showerror("Error", "Error obteniendo libro por ISBN")
    
    def get_books_by_format(self):
        """Obtener libros por formato"""
        format_type = self.format_var.get()
        if not format_type:
            messagebox.showerror("Error", "Formato es requerido")
            return
        
        # URL encoding para parámetros
        import urllib.parse
        encoded_format = urllib.parse.quote(format_type)
        response = self.make_request('GET', f'/api/books/format/?format={encoded_format}')
        
        if response and response.status_code == 200:
            self.parse_books_xml(response.text)
        elif response and response.status_code == 404:
            self.log_message("No se encontraron libros con ese formato", "WARNING")
            messagebox.showwarning("Advertencia", "No se encontraron libros con ese formato")
        elif response and response.status_code == 400:
            self.log_message("Error 400: Formato inválido", "ERROR")
            messagebox.showerror("Error", "Formato inválido")
        elif response and response.status_code == 500:
            self.log_message("Error 500: Error interno del servidor", "ERROR")
            messagebox.showerror("Error", "Error interno del servidor")
        else:
            self.log_message("Error obteniendo libros por formato", "ERROR")
            messagebox.showerror("Error", "Error obteniendo libros por formato")
    
    def get_books_by_author(self):
        """Obtener libros por autor"""
        author = self.author_var.get()
        if not author:
            messagebox.showerror("Error", "Autor es requerido")
            return
        
        # URL encoding para parámetros
        import urllib.parse
        encoded_author = urllib.parse.quote(author)
        response = self.make_request('GET', f'/api/books/autor/?name={encoded_author}')
        
        if response and response.status_code == 200:
            self.parse_books_xml(response.text)
        elif response and response.status_code == 404:
            self.log_message("No se encontraron libros de ese autor", "WARNING")
            messagebox.showwarning("Advertencia", "No se encontraron libros de ese autor")
        elif response and response.status_code == 400:
            self.log_message("Error 400: Formato de autor inválido", "ERROR")
            messagebox.showerror("Error", "Formato de autor inválido")
        elif response and response.status_code == 500:
            self.log_message("Error 500: Error interno del servidor", "ERROR")
            messagebox.showerror("Error", "Error interno del servidor")
        else:
            self.log_message("Error obteniendo libros por autor", "ERROR")
            messagebox.showerror("Error", "Error obteniendo libros por autor")
    
    def on_book_select(self, event):
        """Manejar selección de libro en la tabla"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            if len(values) >= 5:
                isbn, titulo, autor, formato, precio = values[:5]
                self.log_message(f"Libro seleccionado: {titulo} por {autor} (ISBN: {isbn})", "INFO")
                
                # Rellenar campos del formulario con el libro seleccionado
                self.isbn_var.set(isbn)
                self.title_var.set(titulo)
                self.author_var.set(autor)
                self.format_var.set(formato)
                # Extraer precio numérico (quitar $ y convertir)
                try:
                    precio_num = precio.replace('$', '').replace(',', '')
                    self.price_var.set(precio_num)
                except:
                    self.price_var.set('0.00')
    
    def parse_books_xml(self, xml_content):
        """Parsear XML de libros y mostrar en tabla"""
        try:
            # Limpiar tabla
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            root = ET.fromstring(xml_content)
            
            # Buscar libros en el XML - estructura: <libros><libro>...</libro></libros>
            books = root.findall('.//libro')
            
            if not books:
                self.log_message("No se encontraron libros en la respuesta", "WARNING")
                return
            
            for book in books:
                # Extraer campos del XML según la estructura real
                isbn = book.find('isbn')
                titulo = book.find('titulo')
                autor = book.find('autor')
                formato = book.find('formato')
                precio = book.find('precio')
                descripcion = book.find('descripcion')
                created_at = book.find('created_at')
                
                # Formatear precio para mostrar
                precio_text = 'N/A'
                if precio is not None and precio.text:
                    try:
                        precio_float = float(precio.text)
                        precio_text = f"${precio_float:.2f}"
                    except ValueError:
                        precio_text = precio.text
                
                # Insertar en la tabla
                self.tree.insert('', 'end', values=(
                    isbn.text if isbn is not None else 'N/A',
                    titulo.text if titulo is not None else 'N/A',
                    autor.text if autor is not None else 'N/A',
                    formato.text if formato is not None else 'N/A',
                    precio_text
                ))
                
                # Log de información adicional
                self.log_message(f"Libro cargado: {titulo.text if titulo is not None else 'Sin título'} - {autor.text if autor is not None else 'Sin autor'}", "INFO")
            
            self.log_message(f"Se cargaron {len(books)} libros en la tabla", "SUCCESS")
            
        except ET.ParseError as e:
            self.log_message(f"Error parseando XML: {e}", "ERROR")
            self.log_message(f"Contenido XML recibido: {xml_content[:200]}...", "ERROR")
        except Exception as e:
            self.log_message(f"Error procesando libros: {e}", "ERROR")
    
    def create_book(self):
        """Crear nuevo libro"""
        data = {
            "isbn": self.isbn_var.get(),
            "titulo": self.title_var.get(),
            "autor": self.author_var.get(),
            "formato": self.format_var.get(),
            "precio": float(self.price_var.get()) if self.price_var.get() else 0.0
        }
        
        # Validar campos requeridos
        if not all([data["isbn"], data["titulo"], data["autor"], data["formato"]]):
            messagebox.showerror("Error", "ISBN, Título, Autor y Formato son requeridos")
            return
        
        response = self.make_request('POST', '/api/books/create', data)
        if response and response.status_code == 201:
            self.log_message("Libro creado exitosamente", "SUCCESS")
            messagebox.showinfo("Éxito", "Libro creado exitosamente")
            self.get_all_books()  # Refrescar lista
        elif response and response.status_code == 400:
            self.log_message("Error 400: Datos del libro inválidos", "ERROR")
            messagebox.showerror("Error", "Datos del libro inválidos")
        elif response and response.status_code == 409:
            self.log_message("Error 409: El libro con ese ISBN ya existe", "ERROR")
            messagebox.showerror("Error", "El libro con ese ISBN ya existe")
        elif response and response.status_code == 422:
            self.log_message("Error 422: Formato de datos inválido", "ERROR")
            messagebox.showerror("Error", "Formato de datos inválido")
        elif response and response.status_code == 500:
            self.log_message("Error 500: Error interno del servidor", "ERROR")
            messagebox.showerror("Error", "Error interno del servidor")
        else:
            self.log_message("Error creando libro", "ERROR")
            messagebox.showerror("Error", "Error creando libro")
    
    def update_book(self):
        """Actualizar libro existente"""
        data = {
            "isbn": self.isbn_var.get(),
            "titulo": self.title_var.get(),
            "autor": self.author_var.get(),
            "formato": self.format_var.get(),
            "precio": float(self.price_var.get()) if self.price_var.get() else 0.0
        }
        
        if not data["isbn"]:
            messagebox.showerror("Error", "ISBN es requerido para actualizar")
            return
        
        response = self.make_request('PUT', '/api/books/update', data)
        if response and response.status_code == 200:
            self.log_message("Libro actualizado exitosamente", "SUCCESS")
            messagebox.showinfo("Éxito", "Libro actualizado exitosamente")
            self.get_all_books()  # Refrescar lista
        elif response and response.status_code == 400:
            self.log_message("Error 400: Datos del libro inválidos", "ERROR")
            messagebox.showerror("Error", "Datos del libro inválidos")
        elif response and response.status_code == 404:
            self.log_message("Error 404: Libro no encontrado para actualizar", "ERROR")
            messagebox.showerror("Error", "Libro no encontrado para actualizar")
        elif response and response.status_code == 422:
            self.log_message("Error 422: Formato de datos inválido", "ERROR")
            messagebox.showerror("Error", "Formato de datos inválido")
        elif response and response.status_code == 500:
            self.log_message("Error 500: Error interno del servidor", "ERROR")
            messagebox.showerror("Error", "Error interno del servidor")
        else:
            self.log_message("Error actualizando libro", "ERROR")
            messagebox.showerror("Error", "Error actualizando libro")
    
    def delete_book(self):
        """Eliminar libro"""
        isbn = self.isbn_var.get()
        if not isbn:
            messagebox.showerror("Error", "ISBN es requerido para eliminar")
            return
        
        # URL encoding para parámetros
        import urllib.parse
        encoded_isbn = urllib.parse.quote(isbn)
        response = self.make_request('DELETE', f'/api/books/delete?isbn={encoded_isbn}')
        
        if response and response.status_code == 200:
            self.log_message("Libro eliminado exitosamente", "SUCCESS")
            messagebox.showinfo("Éxito", "Libro eliminado exitosamente")
            self.get_all_books()  # Refrescar lista
        elif response and response.status_code == 404:
            self.log_message("Error 404: Libro no encontrado para eliminar", "ERROR")
            messagebox.showerror("Error", "Libro no encontrado para eliminar")
        elif response and response.status_code == 400:
            self.log_message("Error 400: Formato de ISBN inválido", "ERROR")
            messagebox.showerror("Error", "Formato de ISBN inválido")
        elif response and response.status_code == 500:
            self.log_message("Error 500: Error interno del servidor", "ERROR")
            messagebox.showerror("Error", "Error interno del servidor")
        else:
            self.log_message("Error eliminando libro", "ERROR")
            messagebox.showerror("Error", "Error eliminando libro")

def main():
    """Función principal"""
    root = tk.Tk()
    app = JWTBooksGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()

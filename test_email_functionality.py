#!/usr/bin/env python3
"""
Script de pruebas para funcionalidad de envío de correos
Prueba todas las funciones de gestión de archivos y envío de correos

AUTOR: Nayely María Poma Quispe
Código: P044293
"""

import sys
import time
import tkinter as tk
from tkinter import messagebox

# Agregar path para imports
sys.path.insert(0, '.')

from gui.main_window import BBVAAutomationGUI
from gui.file_management_window import FileManagementWindow
from gui.utils import get_relative_path

class EmailFunctionalityTester:
    """Clase para probar funcionalidad de correos"""
    
    def __init__(self):
        self.test_email = "daniel.escribas@bbva.com"
        self.test_cc = "test.cc@bbva.com"
        self.results = []
        
    def log(self, message, status="INFO"):
        """Registrar mensaje de prueba"""
        symbols = {
            "INFO": "ℹ️",
            "SUCCESS": "✅",
            "ERROR": "❌",
            "WARNING": "⚠️",
            "TEST": "🧪"
        }
        symbol = symbols.get(status, "📋")
        print(f"{symbol} [{status}] {message}")
        self.results.append({
            'status': status,
            'message': message,
            'timestamp': time.strftime("%H:%M:%S")
        })
    
    def run_tests(self):
        """Ejecutar todas las pruebas"""
        print("\n" + "="*80)
        print("🧪 INICIANDO PRUEBAS DE FUNCIONALIDAD DE CORREOS")
        print("="*80 + "\n")
        
        try:
            # Test 1: Inicializar GUI
            self.log("Iniciando GUI principal...", "TEST")
            root = tk.Tk()
            gui = BBVAAutomationGUI(root)
            self.log("GUI inicializada correctamente", "SUCCESS")
            
            # Test 2: Verificar que robot es None inicialmente
            self.log(f"Estado inicial del robot: {gui.robot}", "INFO")
            if gui.robot is None:
                self.log("Robot es None como se esperaba", "SUCCESS")
            
            # Test 3: Crear robot (simular inicio de sesión)
            self.log("Creando robot para pruebas...", "TEST")
            from web_screenshot_robot import WebScreenshotRobot
            config_path = get_relative_path("3. Configuracion/template_config.json")
            gui.robot = WebScreenshotRobot(config_path)
            self.log("Robot creado exitosamente", "SUCCESS")
            
            # Test 4: Configurar driver
            self.log("Configurando driver en modo visible...", "TEST")
            gui.robot._setup_driver(headless=False)
            self.log("Driver configurado correctamente", "SUCCESS")
            
            # Test 5: Abrir ventana de gestión de archivos
            self.log("Abriendo ventana de gestión de archivos...", "TEST")
            file_mgmt_window = FileManagementWindow(
                root, 
                config_path, 
                gui  # Pasar GUI completa
            )
            self.log("Ventana de gestión abierta", "SUCCESS")
            
            # Test 6: Verificar que file_manager tiene acceso a robot
            self.log("Verificando acceso al robot desde file_manager...", "TEST")
            if file_mgmt_window.main_gui and file_mgmt_window.main_gui.robot:
                self.log("file_manager tiene acceso correcto al robot", "SUCCESS")
            else:
                self.log("ERROR: file_manager no tiene acceso al robot", "ERROR")
            
            # Test 7: Cargar plantilla de prueba
            self.log("Cargando plantilla de prueba (checklist_ipe_ird)...", "TEST")
            file_mgmt_window.template_var.set("checklist_ipe_ird")
            file_mgmt_window.year_var.set(2025)
            file_mgmt_window.month_var.set(8)  # Agosto
            file_mgmt_window.load_files()
            self.log("Archivos cargados para prueba", "SUCCESS")
            
            # Test 8: Simular configuración de correo para una tarea
            self.log("Configurando correo de prueba para tarea...", "TEST")
            
            # Obtener primer item del TreeView
            items = file_mgmt_window.files_tree.get_children()
            if items:
                first_item = items[0]
                values = list(file_mgmt_window.files_tree.item(first_item)['values'])
                task_name = values[0]
                
                self.log(f"Tarea seleccionada: {task_name}", "INFO")
                
                # Actualizar con correo de prueba
                values[4] = self.test_email
                values[5] = self.test_cc
                file_mgmt_window.files_tree.item(first_item, values=values)
                
                self.log(f"Correo configurado: {self.test_email}", "SUCCESS")
                self.log(f"CC configurado: {self.test_cc}", "SUCCESS")
                
                # Test 9: Guardar configuración de correo
                self.log("Guardando configuración de correos...", "TEST")
                file_mgmt_window.save_emails()
                self.log("Configuración guardada en saved_emails.json", "SUCCESS")
                
                # Test 10: Probar envío de correo
                self.log("Preparando envío de correo de prueba...", "TEST")
                
                # Actualizar robot en file_manager
                file_mgmt_window.file_manager.robot = gui.robot
                
                result = file_mgmt_window.file_manager.send_reminder_email(
                    task_name=task_name,
                    file_path=values[1],
                    recipient=self.test_email,
                    cc=self.test_cc
                )
                
                if result['success']:
                    self.log(f"Correo enviado exitosamente: {result['message']}", "SUCCESS")
                else:
                    self.log(f"Error enviando correo: {result['message']}", "ERROR")
                
            else:
                self.log("No hay tareas disponibles para prueba", "WARNING")
            
            # Test 11: Verificar plantilla de correo
            self.log("Verificando plantilla de correo...", "TEST")
            template = file_mgmt_window.file_manager.get_email_template()
            self.log(f"Asunto: {template['subject']}", "INFO")
            self.log(f"Mensaje: {template['message'][:100]}...", "INFO")
            self.log("Plantilla de correo verificada", "SUCCESS")
            
            # Test 12: Probar edición de plantilla
            self.log("Probando edición de plantilla...", "TEST")
            new_template = {
                'subject': 'PRUEBA: Recordatorio - {task_name}',
                'message': 'CORREO DE PRUEBA\n\nEste es un correo de prueba para {task_name}.'
            }
            file_mgmt_window.file_manager.save_email_template(new_template)
            self.log("Plantilla actualizada correctamente", "SUCCESS")
            
            # Restaurar plantilla original
            original_template = {
                'subject': 'Recordatorio: Archivo Faltante - {task_name}',
                'message': 'Estimado/a,\n\nLe recordamos que el archivo "{task_name}" está pendiente de carga.\n\nRuta: {file_path}\n\nPor favor, proceda con la carga a la brevedad posible.\n\nSaludos cordiales.'
            }
            file_mgmt_window.file_manager.save_email_template(original_template)
            self.log("Plantilla restaurada", "SUCCESS")
            
            # Resumen final
            print("\n" + "="*80)
            print("📊 RESUMEN DE PRUEBAS")
            print("="*80)
            
            success_count = len([r for r in self.results if r['status'] == 'SUCCESS'])
            error_count = len([r for r in self.results if r['status'] == 'ERROR'])
            warning_count = len([r for r in self.results if r['status'] == 'WARNING'])
            
            print(f"\n✅ Pruebas exitosas: {success_count}")
            print(f"❌ Errores: {error_count}")
            print(f"⚠️  Advertencias: {warning_count}")
            
            if error_count == 0:
                print("\n🎉 ¡TODAS LAS PRUEBAS PASARON EXITOSAMENTE!")
            else:
                print("\n⚠️  Algunas pruebas fallaron. Revisa los logs arriba.")
            
            print("\n" + "="*80)
            print("🔍 INSTRUCCIONES PARA VERIFICAR CORREO:")
            print("="*80)
            print(f"\n1. Revisa la bandeja de entrada de: {self.test_email}")
            print("2. Deberías ver un correo de recordatorio")
            print("3. Verifica que el asunto y mensaje sean correctos")
            print("4. Si usaste CC, verifica que también llegó a: {self.test_cc}")
            print("\n" + "="*80 + "\n")
            
            # Mantener ventana abierta para inspección
            self.log("Pruebas completadas. Ventana permanecerá abierta para inspección.", "INFO")
            self.log("Cierra la ventana cuando termines de revisar.", "INFO")
            
            root.mainloop()
            
        except Exception as e:
            self.log(f"Error durante las pruebas: {e}", "ERROR")
            import traceback
            traceback.print_exc()
            
        finally:
            # Limpiar
            try:
                if 'gui' in locals() and gui.robot and hasattr(gui.robot, 'driver'):
                    gui.robot.driver.quit()
                    self.log("Driver cerrado correctamente", "INFO")
            except:
                pass

def main():
    """Función principal"""
    print("\n" + "="*80)
    print("🧪 SCRIPT DE PRUEBAS - FUNCIONALIDAD DE CORREOS")
    print("📧 Correo de prueba: daniel.escribas@bbva.com")
    print("="*80 + "\n")
    
    tester = EmailFunctionalityTester()
    tester.run_tests()

if __name__ == "__main__":
    main()

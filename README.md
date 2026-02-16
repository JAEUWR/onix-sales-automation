# Onix Sales & Portability System

### Descripción
Motor RPA diseñado para la navegación profunda en portales empresariales con arquitecturas de seguridad y navegación complejas. Especializado en el manejo de flujos de trabajo asíncronos que requieren interacción múltiple entre ventanas, diálogos y marcos de navegación.

### Key Features
- **Context Switching Avanzado:** Gestión experta de navegación a través de múltiples iFrames anidados y ventanas emergentes (modals), manteniendo el control del contexto del navegador en todo momento.
- **JavaScript Injection:** Uso de ejecución de scripts en el lado del cliente para interactuar con elementos ocultos o protegidos del DOM que son inaccesibles para selectores estándar.
- **Arquitectura de Autorecuperación:** Bucle de verificación de persistencia con hasta 25 intentos programados para garantizar el guardado de la información frente a inestabilidades del servidor Onix.
- **Eficiencia de Datos:** Integración con la librería Pandas para el filtrado previo y limpieza de registros, asegurando que solo los datos válidos consuman recursos de automatización.

### Stack
- Python
- Selenium WebDriver (Context management focus)
- Pandas (Data manipulation)
- JavaScript
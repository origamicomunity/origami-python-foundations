# Python Foundations · Proyecto del estudiante

Abre esta carpeta en VS Code. Necesitas Python 3.11 o posterior. En Windows reemplaza python3 por py -3. El curso se ejecuta localmente. La guía web debe estar disponible en la dirección de plataforma.json. Si tienes el frontend origami-agent-playground, puedes iniciar ambos cursos con npm run local desde ese repositorio. En ese caso, usa el enlace privado de Foundations y pasa a la terminal 2, pues el servidor ya está en ejecución.

## Terminal 1 · Conexión

    python3 comprobar.py entorno
    python3 visualizer/server.py

Abre el enlace privado que imprime el servidor. También puedes pegar el código en Práctica → Conectar el proyecto. Deja abierta esta terminal. La página muestra el archivo guardado del reto seleccionado y los resultados de tus comprobaciones. Con Ctrl+C detienes el servidor. Para abrir la guía automáticamente añade --abrir. Para reemplazar un código compartido por accidente reinicia con --nuevo-token.

## Terminal 2 · Proyecto

En main.py conserva las marcas TODO. Edita primero la zona 1.1. Ejecuta estos comandos después de guardar.

    python3 main.py
    python3 comprobar.py 1.1

Añade las barras en 1.2A y 1.2B y ejecuta python3 comprobar.py 1.2. Añade la línea vacía y el saludo en 1.3. La prueba final python3 comprobar.py 1 vuelve a comprobar todo el proyecto. También acepta 1.3.

En los laboratorios usa el archivo de la consigna. Los errores y huecos iniciales son intencionales.

    python3 labs/01.1.py
    python3 comprobar.py lab 01.1

Cambia 01.1 por la lección correspondiente hasta 01.8. La práctica de transferencia usa labs/extra.py y python3 comprobar.py lab extra.

## Privacidad

El código de conexión es privado. No compartas .curso ni pegues datos sensibles en los ejercicios. El puente lee únicamente los archivos del curso incluidos en su lista y los resultados. La última salida incorrecta se guarda localmente hasta 500 caracteres. El navegador guarda la conexión y las respuestas de repaso. Olvidar la conexión no borra los ejercicios.

## Unidad 02 · Texto y formato

Continúa en el mismo main.py después de aprobar la unidad 01. Guarda una copia de tu primera entrega si quieres comparar ambas versiones. Conserva los comentarios TODO, la línea vacía y el saludo. Si ya estás en la unidad 02, no vuelvas a comprobar la entrega de 36 columnas sobre la versión final de 44.

1. Sustituye las dos barras por repeticiones de un signo con * y el entero 36. Ejecuta python3 comprobar.py 2.1.
2. Aplica center(36) al título sin espacios manuales. Ejecuta python3 comprobar.py 2.2.
3. Cambia los tres anchos a 44. Ejecuta python3 comprobar.py 2.3 o python3 comprobar.py 2 para validar la entrega completa.

Para los ocho laboratorios usa python3 comprobar.py lab 02.1 hasta 02.8. El desafío adicional se comprueba con python3 comprobar.py lab extra02. Reinicia el servidor local tras actualizar los archivos del curso.

## Unidad 03 · Variables

Conserva el main.py de la unidad 02 con sus cinco llamadas a print y las marcas originales. Guarda una copia si quieres comparar versiones. Las asignaciones van antes del primer print.

1. Define ancho con el entero 44 y úsalo en las dos repeticiones y en center. Ejecuta python3 comprobar.py 3.1.
2. Define nombre con el título original y version con el texto "1.0". Forma titulo uniendo nombre, " v" y version con +. Centra titulo con ancho. Ejecuta python3 comprobar.py 3.2.
3. Cambia únicamente los valores iniciales de version a "1.1" y ancho a 48. Ejecuta python3 comprobar.py 3.3 o python3 comprobar.py 3 para comprobar la entrega completa.

Los laboratorios se comprueban con python3 comprobar.py lab 03.1 hasta 03.8 y con python3 comprobar.py lab extra03. Si actualizaste esta carpeta, reinicia el servidor local para que reconozca los archivos nuevos.

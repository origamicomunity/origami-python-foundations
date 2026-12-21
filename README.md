# Python Foundations · Proyecto del estudiante

Un mismo proyecto conecta dos cursos. En **Python Foundations I** (00–06) creas una terminal interactiva. En **Python Foundations II** (07–12) la conviertes en una aplicación modular. Conserva la misma carpeta y el mismo servidor.

## Unidades 00 a 06 · Editor integrado

Para probar el curso desde el navegador, sigue la [guía de inicio del aula](https://github.com/origamicomunity/origami-agent-playground/blob/piloto-foundations-i/scripts/AULA.md). El comando `npm run aula` del frontend obtiene automáticamente la versión compatible de este proyecto.

En el **paso 0** elige **Probar sin GitHub** o conecta un repositorio personal vacío desde tu cuenta de GitHub. Para la conexión real, autoriza GitHub CLI desde la cuenta propietaria. Nunca pegues una contraseña, un token ni el código de autorización en el editor.

- **Ejecutar** prueba el borrador y muestra su salida. El editor admite variables, texto, conversiones, operadores y las llamadas del curso. Cuando aparezca una pregunta de `input()`, responde debajo del código y pulsa Enter.
- **Comprobar y enviar** vuelve a evaluar el código. Si apruebas, el aula guarda el archivo, crea un commit y lo envía a la rama de tu repositorio. Si el envío falla, elige **Reintentar envío**.
- Los 31 pasos numerados incluyen 24 entregas de `main.py` y 7 ejercicios en archivos de `labs/`. Los ejercicios con archivo propio conservan tu programa intacto. Abre un paso aprobado para consultar y volver a ejecutar esa versión.
- En las misiones 03, 04 y 05 cambia solo los datos indicados. El aula comprueba que las instrucciones de tu tercer reto sigan intactas.
- En la entrega 06 se verifica el archivo de 6.3 con Ana Sol, Leo e Inés. El commit de entrega documenta la aprobación de las tres sesiones y conserva el código de 6.3.
- **Desconectar** cierra la sesión local. Tus commits siguen en GitHub. Para retomar el proyecto en este piloto usa la misma instalación.

## Alternativa por terminal · Tu propio repositorio

Para las unidades 00 a 02 necesitas Git, Python 3.11 o posterior y un editor. En Windows sustituye `python3` por `py -3`. Configura tu nombre y correo de Git y comprueba que tienes permiso para escribir en tu cuenta de GitHub.

1. Crea un repositorio vacío en tu cuenta de GitHub. Puede ser privado. Déjalo sin README, licencia ni .gitignore.
2. En la unidad 00 abre «Conectar mi repositorio» y pega la URL HTTPS o SSH de tu repo. La guía genera los comandos para tu terminal. Nunca pegues contraseñas ni tokens.
3. Si ya tienes este repositorio de Origami junto a tu carpeta de proyectos, también puedes conectar un clon vacío directamente. Sustituye `TU_CUENTA` y `TU_REPO` por tus datos.

    ```bash
    git clone https://github.com/TU_CUENTA/TU_REPO.git mi-terminal
    cd mi-terminal
    python3 ../origami-python-foundations/conectar.py
    ```

4. Revisa el repositorio y la rama antes de escribir `SI`. Abre la carpeta `mi-terminal` en tu editor. Ahí vas a trabajar durante todo el curso. Si tu proyecto ya está iniciado, conserva esa carpeta y abre el servidor directamente.

Cada reto y laboratorio de las unidades 00, 01 y 02 pasa por el comprobador. Al aprobar un cambio, Git guarda únicamente el archivo comprobado y lo envía a tu rama. La confirmación se hace una sola vez. No escribas secretos en los ejercicios. Las pruebas, copias, marcas de progreso y datos de conexión permanecen en tu equipo. Una comprobación fallida o repetida sin cambios no genera otro commit.

Si falla el envío, tus commits quedan en el equipo. Recupera la conexión y ejecuta `python3 comprobar.py sincronizar`. La guía distingue las pruebas aprobadas de los envíos pendientes. Si cambias el remoto, la rama o el historial manualmente, se detienen los envíos para que puedas revisarlos. Las unidades posteriores conservan su flujo habitual.

## Terminal 1 · Conexión

    python3 comprobar.py entorno
    python3 visualizer/server.py

Abre el enlace privado que imprime el servidor. También puedes pegar el código en Práctica → Conectar el proyecto. Deja abierta esta terminal. La página muestra el archivo guardado del reto seleccionado y los resultados de tus comprobaciones. Con Ctrl+C detienes el servidor. Para abrir la guía automáticamente añade --abrir. Para reemplazar un código compartido por accidente reinicia con --nuevo-token.

## Terminal 2 · Unidad 00

Abre otra terminal en la misma carpeta. Ejecuta `python3 main.py`. Añade una marca ficticia al título, por ejemplo `Python Command Center - Luz`, guarda y ejecuta `python3 comprobar.py 0.1`. Cuando se confirme la marca, restaura el título original y ejecuta `python3 comprobar.py 0`.

## Unidad 01 · La bienvenida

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

Continúa en el mismo main.py después de aprobar la unidad 01. El comprobador conserva la primera pantalla en `.curso/versiones`. Usa `python3 comprobar.py recuperar` para abrir otra copia junto a tu proyecto sin sobrescribirlo. Si todavía no tienes una versión aprobada, se genera una referencia independiente. No cuenta como entrega 01.

1. Sustituye las dos barras por repeticiones de su mismo signo con * y el entero 36. Ejecuta python3 comprobar.py 2.1. Se comparan las cinco líneas con tu pantalla anterior, incluidos los espacios.
2. Aplica center(36) al título sin espacios manuales. Ejecuta python3 comprobar.py 2.2.
3. Cambia los tres anchos a 44. Ejecuta python3 comprobar.py 2.3 o python3 comprobar.py 2 para validar la entrega completa.

Para los ocho laboratorios usa python3 comprobar.py lab 02.1 hasta 02.8. El desafío adicional se comprueba con python3 comprobar.py lab extra02. Reinicia el servidor local tras actualizar los archivos del curso.

## Unidad 03 · Variables

Continúa en main.py desde el marco de 44 columnas. Abre Práctica en la guía para ver la salida de cada paso. Usa una llamada a print por línea, incluso las vacías.

1. **Configura tu aplicación.** Define nombre = "PYTHON COMMAND CENTER", version = "1.1", usuario = "Rene", entorno = "Desarrollo" y ancho = 48. Calcula titulo, barra y separador. Centra el título y sustituye el saludo anterior por la ficha del sistema. Ejecuta `python3 comprobar.py 3.1`.
2. **Simula el arranque.** Muestra estado y modulos con los valores "Iniciando" y 0. Suma uno tras cada mensaje de carga. Reasigna "Operativo" a estado y muestra los valores finales. Ejecuta `python3 comprobar.py 3.2`.
3. **Personaliza el saludo.** Construye saludo con usuario y completa el cierre. Aprueba `python3 comprobar.py 3.3` antes de continuar. El comprobador guarda una firma local de las instrucciones.
4. **Misión final.** Cambia solo los cinco valores iniciales a "ORIGAMI TERMINAL", "2.0", "Sofia", "Producción" y 56, en ese orden. Ejecuta `python3 main.py` y `python3 comprobar.py 3`. Si necesitas modificar las instrucciones, vuelve a aprobar 3.3 con los datos originales.

Los laboratorios se comprueban con python3 comprobar.py lab 03.1 hasta 03.8 y con python3 comprobar.py lab extra03. Si actualizaste esta carpeta, reinicia el servidor local para que reconozca los archivos nuevos.

## Unidad 04 · Tipos y conversiones

Continúa en el mismo main.py tras la misión 03. Al ejecutar `python3 main.py` debes ver ORIGAMI TERMINAL v2.0, un marco de 56 columnas y la bienvenida a Sofia. Conserva un print por línea. La guía de Práctica muestra cada resultado completo.

1. **Recupera el ancho.** Sustituye el ancho fijo por ancho_texto = "056" y convierte ese valor con int para obtener ancho. Conserva version como texto. Ejecuta `python3 comprobar.py 4.1`.
2. **Configura la sesión.** Define limite_texto = "05" y pausa_texto = "1.50". Obtén limite con int y pausa con float. Usa str y + para formar resumen. Añade el panel de sesión debajo de la bienvenida. Ejecuta `python3 comprobar.py 4.2`.
3. **Registra el estado.** Inicializa en_marcha con False y ultimo con None. Muestra el indicador inicial y cámbialo a True al pasar a Operativo. Completa el panel con el indicador final, ultimo y la consulta isinstance(ultimo, str). Aprueba `python3 comprobar.py 4.3` para registrar tus instrucciones.
4. **Misión final.** Prueba qué ocurre si ancho_texto contiene "ancho" o "-3". Después cambia únicamente version, ancho_texto, limite_texto y pausa_texto a "2.10", "064", "08" y "0.75". Ejecuta `python3 main.py` y `python3 comprobar.py 4`. Si necesitas retocar las instrucciones, vuelve a aprobar 4.3 con el perfil inicial.

Los laboratorios opcionales tienen sus propios archivos. Por ejemplo, ejecuta `python3 labs/04.1.py` y `python3 comprobar.py lab 04.1`. Hay ocho laboratorios y un desafío adicional en labs/extra04.py. Reinicia el servidor si estaba en ejecución al actualizar la carpeta.

## Unidad 05 · Operadores

Retoma el main.py de la misión 04 con ORIGAMI TERMINAL v2.10, el límite de 8 operaciones y la sesión activa. Añade la calculadora después del último print. Usa una llamada a print por línea y consulta la salida de cada paso en la guía.

1. **Calcula con dos valores.** Define primero = 10 y segundo = 5. Guarda suma, resta, producto y division. Añade una línea vacía, CALCULADORA, separador, la línea de valores y tus cuatro resultados. Ejecuta `python3 comprobar.py 5.1`.
2. **Completa las ocho operaciones.** Calcula grupos con //, resto con %, potencia con ** y promedio dividiendo la suma entre dos. Ejecuta `python3 comprobar.py 5.2`.
3. **Interpreta los resultados.** Compara producto con suma y resto con cero. Usa en_marcha y limite para indicar la disponibilidad. Pide revisión si falta disponibilidad o el reparto deja sobrantes. Aprueba `python3 comprobar.py 5.3` antes de cambiar los datos.
4. **Misión final.** Cambia solo primero y segundo a 17 y 4. Predice el reparto y ejecuta `python3 main.py` y `python3 comprobar.py 5`. Si necesitas modificar una fórmula, vuelve a aprobar 5.3 con 10 y 5.

El divisor del panel debe ser positivo. Ensaya el caso cero en labs/05.8.py. Para practicar por separado usa `python3 comprobar.py lab 05.1` hasta `05.8` o `extra05`. Reinicia el servidor al actualizar la carpeta.

## Unidad 06 · Entrada de datos con input()

Continúa en el main.py de la misión 05. Debes ver ORIGAMI TERMINAL v2.10, Sofia y el reparto de 17 piezas en grupos de 4. Conserva el resto de la salida. Al ejecutar `python3 main.py`, responde en esa misma terminal, sin comillas y con Enter después de cada dato. Para practicar usa números enteros positivos pequeños.

1. **Pregunta el nombre.** Sustituye la asignación fija por `usuario = input("Nombre: ")` antes del primer print. Prueba con Nora. Conserva los números anteriores y ejecuta `python3 comprobar.py 6.1`.
2. **Lee los dos números.** Justo donde estaban las dos asignaciones de la calculadora, después del panel de sesión, pide "Piezas: " y "Por grupo: ". Convierte cada lectura con int para obtener primero y segundo. Prueba con Leo, 10 y 5. Ejecuta `python3 comprobar.py 6.2`.
3. **Entrega un informe.** Añade al final un print que use usuario, grupos y resto. Para el ejemplo se verá «Informe de Leo | Grupos: 2 | Resto: 0». Aprueba `python3 comprobar.py 6.3`.
4. **Misión final.** Ejecuta el mismo archivo tres veces con los datos de la tabla. Después ejecuta `python3 comprobar.py 6`. Si modificas el archivo, vuelve a comprobar 6.3.

| Nombre | Piezas | Por grupo |
| --- | ---: | ---: |
| Ana Sol | 17 | 4 |
| Leo | 10 | 5 |
| Inés | 3 | 5 |

El comprobador envía las respuestas por la entrada estándar. No necesitas escribir nada durante las pruebas automáticas. La salida capturada incluye las preguntas sin el eco de las teclas, por lo que dos preguntas pueden verse juntas. Si aparece EOFError, revisa si el archivo hace más preguntas de las que requiere la prueba.

Cada laboratorio indica qué respuestas introducir. Por ejemplo, ejecuta `python3 labs/06.1.py` y después `python3 comprobar.py lab 06.1`. Hay ocho laboratorios y un desafío en labs/extra06.py. Reinicia el servidor si actualizaste la carpeta mientras estaba en uso.

### Entrega final de Python Foundations I

Una vez aprobado el reto 6.3, ejecuta `python3 comprobar.py 6`. Si las tres sesiones pasan, encontrarás `Terminal-Interactiva.zip` junto a comprobar.py. Las entregas posteriores se numeran. Extrae el archivo en una carpeta nueva, abre esa carpeta y ejecuta `python3 main.py`. Prueba Luz, 20 y 4. Deben aparecer 5 grupos completos y resto 0. Usa solo enteros positivos en esta versión.

## Python Foundations II · Del informe al menú

Vuelve al repositorio original para editar main.py. No reemplaces una versión más avanzada por el ZIP. Si llegas directamente a la segunda parte sin proyecto, abre una copia nueva del repositorio y usa la base de la unidad 07 que ofrece la ficha del curso.

## Unidad 07 · Condicionales

Continúa en el main.py de la misión 06. Conserva la pregunta del nombre, el arranque y la ficha hasta Hay comando. Guarda una copia del bloque que empieza con la lectura de primero y termina en el informe. Vas a colocarlo dentro del menú.

1. **Abre el menú.** Tras una línea vacía, muestra MENÚ, 1. Saludar y 5. Salir en líneas separadas. Lee `opcion = input("Opción: ")`. Usa una cadena if, elif y else para el saludo personalizado, la despedida y el mensaje de opción inválida. Ejecuta `python3 comprobar.py 7.1`.
2. **Protege la calculadora.** Añade 2. Calcular y mueve dentro de esa rama las preguntas Piezas y Por grupo. Usa un if interior para aceptar primero >= 0 y segundo > 0 antes de calcular. Si no se cumple, muestra «Revisa las cantidades.». Ejecuta `python3 comprobar.py 7.2`.
3. **Añade dos herramientas.** Completa el menú con 3. Convertir temperatura y 4. Consultar información. Lee celsius con float y calcula fahrenheit a partir de celsius. En la opción 4 reutiliza titulo y resumen. Aprueba `python3 comprobar.py 7.3` antes de la misión.
4. **Misión final.** Ejecuta `python3 comprobar.py 7` para comprobar once sesiones del mismo archivo. Si editas el programa vuelve a pasar 7.3. La guía muestra las respuestas de prueba y las salidas esperadas.

Elige una opción por ejecución de `python3 main.py`. La opción se lee como texto. Para las cantidades utiliza enteros pequeños y para las temperaturas usa punto decimal. En esta unidad se comprueban las opciones desconocidas, los números negativos de piezas y los tamaños de grupo no positivos. La conversión de texto no numérico con int o float todavía puede producir ValueError.

Los ejercicios opcionales están en labs/07.1.py hasta labs/07.8.py y labs/extra07.py. Ejecuta por ejemplo `python3 comprobar.py lab 07.5`. Cuando hay varias ramas, el comprobador también ensaya otras respuestas. Reinicia el servidor si estaba abierto al actualizar el repositorio.

## Unidad 08 · Listas y bucles

Continúa en el mismo archivo de la misión 07. Guarda una copia antes de mover las instrucciones. Ejecuta `python3 main.py` después de cada cambio. Si el menú aparece sin parar, interrumpe el programa con Ctrl+C y revisa dónde quedó la lectura de la opción.

1. **Genera las opciones.** Guarda los cinco textos en la lista opciones. Recorre la lista con for y enumerate desde 1. Mantén la misma salida y una sola elección. Ejecuta python3 comprobar.py 8.1.
2. **Mantén abierta la sesión.** Usa while en_marcha para repetir el menú, la lectura y las decisiones. Deja el perfil fuera del bucle. Sal con break al elegir 5. Prueba con Ana Sol → 1 → 4 → 5. Ejecuta python3 comprobar.py 8.2.
3. **Recuerda las acciones.** Crea historial vacío antes del while. Usa continue para descartar opciones desconocidas. Añade a la lista el nombre de cada herramienta abierta, incluso si se repite o pide revisar las cantidades. Al salir muestra el total y la última acción. Para la sesión anterior verás «Acciones: 2» y «Última: Consultar información». Si sales inmediatamente se espera «Acciones: 0» y «Última: Ninguna». Ejecuta python3 comprobar.py 8.3.
4. **Misión final.** Ejecuta python3 comprobar.py 8 con el archivo aprobado en 8.3. Se prueban seis sesiones independientes. Cada una empieza con un historial vacío.

Los laboratorios van desde labs/08.1.py hasta labs/08.8.py. Prueba con python3 comprobar.py lab 08.1. El desafío adicional está en labs/extra08.py. Reinicia el servidor si estaba abierto al actualizar la carpeta.

## Unidad 09 · Funciones

Parte de la misión 08 aprobada. Guarda una copia de main.py y ejecuta una vez la sesión Inés → x → 3 → 25 → 5. Debes ver la opción inválida, la temperatura en Fahrenheit y una única acción registrada. Conserva esa salida durante los tres retos.

1. **Menú y saludo.** Tras el perfil y antes del bucle define mostrar_menu(opciones) para imprimir la línea vacía, el título y las opciones numeradas. Define saludar(nombre) para devolver el texto del saludo. Llama a la primera al empezar cada vuelta y muestra el retorno de la segunda en la opción 1. Ejecuta python3 comprobar.py 9.1.
2. **Temperatura.** Define convertir(celsius) para devolver el número en Fahrenheit. Mantén la lectura y la impresión en la opción 3. Ejecuta python3 comprobar.py 9.2.
3. **Calculadora.** Define calcular(a, b). Devuelve None si a es negativo o b no es positivo. Para el resto devuelve una lista con la suma, resta, producto, división, grupos completos, resto, potencia y promedio. En la opción 2 comprueba el retorno antes de desempaquetarlo. Conserva los indicadores y el informe. Ejecuta python3 comprobar.py 9.3.
4. **Misión final.** Ejecuta python3 comprobar.py 9 sobre el mismo archivo. Si lo editas, comprueba de nuevo 9.3.

El comprobador ejecuta cada definición por separado en un proceso temporal. Usa solo los parámetros dentro de las funciones y deja las llamadas a input en el programa principal. Después se prueban las seis sesiones de la unidad 08. No agregues las llamadas de ejemplo a main.py.

Los ocho laboratorios están en labs/09.1.py a labs/09.8.py. Por ejemplo, ejecuta python3 labs/09.4.py y después python3 comprobar.py lab 09.4. Para el desafío opcional de historial usa python3 comprobar.py lab extra09. Reinicia el servidor si estaba abierto al actualizar el repositorio.

## Unidad 10 · Validación y errores

Trabaja sobre una copia de tu entrega de la 09. Conserva las cuatro funciones, los mensajes del menú y las cinco opciones. Ejecuta `python3 main.py` y prueba Ana → 3 → frío. Localiza en el rastro del error la línea que intenta convertir la temperatura.

1. **Temperatura.** Protege la lectura de Celsius con `try` y `except ValueError`. Si falla, muestra `Temperatura inválida.` y vuelve al menú con `continue`. Prueba Ana → 3 → frío → 3 → 25 → 5. Comprueba con `python3 comprobar.py 10.1`.
2. **Cantidades.** Protege las dos conversiones a entero en un mismo bloque. Muestra `Usa números enteros.` ante un ValueError y vuelve al menú. Si falla la primera, omite la segunda. Ejecuta `python3 comprobar.py 10.2`.
3. **Historial.** A partir de esta unidad solo cuentan las acciones completadas. Cuando calcular devuelva None, conserva el aviso `Revisa las cantidades.` y salta el registro. Acepta cero piezas con un tamaño de grupo positivo. Ejecuta `python3 comprobar.py 10.3`.
4. **Misión final.** Con el mismo archivo, prueba Eva → x → 3 → 2,5 → 2 → 8 → 0 → 3 → -2.5 → 2 → Enter sin texto → 5. Debe quedar una sola acción, Convertir temperatura. Ejecuta `python3 comprobar.py 10`. Si cambias el archivo, aprueba de nuevo 10.3.

Si actualizaste el repositorio con el servidor abierto, reinícialo para ver los nuevos archivos. Hay ocho laboratorios desde `labs/10.1.py` hasta `labs/10.8.py` y un desafío en `labs/extra10.py`. Para probar el primero, usa `python3 labs/10.1.py` y `python3 comprobar.py lab 10.1`.

## Unidad 11 · Calidad y módulos

Trabaja en la carpeta del proyecto. Conserva una copia de la misión 10 antes de reorganizar los archivos. Puedes consultar el código base en la práctica de la unidad 11. Reinicia el servidor si estaba abierto durante la actualización.

1. **Operaciones.** Mueve convertir y calcular a `operaciones.py`. Añade anotaciones y una docstring a cada función. Importa ambas en `main.py`. Comprueba el silencio con `python3 -c "import operaciones"` y ejecuta `python3 comprobar.py 11.1`.
2. **Menú y reglas.** Mueve mostrar_menu y saludar a `menu.py`. En `validaciones.py` define cantidades_validas(a, b) para aceptar a >= 0 y b > 0. Documenta y anota las tres funciones. Usa la regla en calcular e importa el menú en main. Protege el arranque con `if __name__ == "__main__":`. Ejecuta `python3 comprobar.py 11.2`.
3. **Pruebas.** Importa las funciones en `pruebas.py`. Escribe seis assert al margen izquierdo. Comprueba convertir(25) y convertir(-40), calcular(8, 0) y calcular(0, 4)[4], cantidades_validas(-1, 2) y saludar("Ana"). Los resultados esperados son 77, -40, None, 0, False y "Hola, Ana.". Imprime `Pruebas correctas.` al final. Ejecuta `python3 pruebas.py` y `python3 comprobar.py 11.3`.
4. **Misión final.** Ejecuta `python3 comprobar.py 11` con los mismos cinco archivos. Se repiten las siete sesiones de la 10. Si editas un archivo, vuelve a comprobar 11.3.

Los laboratorios opcionales van de `labs/11.1.py` a `labs/11.8.py`. Puedes probar el primero con `python3 comprobar.py lab 11.1` y el desafío adicional con `python3 comprobar.py lab extra11`.

## Unidad 12 · Entrega final

Conserva los archivos de la unidad 11 en la raíz. El proyecto independiente se prepara dentro de `entrega/`. Si actualizaste el repositorio con el servidor abierto, reinícialo para que pueda mostrar los siete archivos nuevos.

1. **Paquete.** Copia el contenido de main.py a `entrega/centro/__main__.py` y los módulos de menú, operaciones y validaciones a la misma carpeta. Deja `__init__.py` en silencio y usa importaciones relativas como `from .menu import mostrar_menu, saludar`. Dentro de entrega ejecuta `python3 -m centro`. Prueba Ana → 1 → 2 → 8 → 2 → 3 → 25 → 4 → 5. Desde la raíz ejecuta `python3 comprobar.py 12.1`.
2. **Pruebas.** Adapta las importaciones de pruebas.py en centro. Conserva los seis assert de la 11 y añade `assert convertir(0) == 32` y `assert calcular(8, 2)[4] == 4` antes del mensaje final. Desde entrega ejecuta `python3 -m centro.pruebas` y después `python3 -m centro`. Prueba Leo → 1 → x → 2 → 8 → 0 → 3 → frío → 3 → 0 → 5. Desde la raíz ejecuta `python3 comprobar.py 12.2`.
3. **Documentación.** Completa las cuatro secciones de `entrega/README.md` con la versión mínima de Python, el directorio de trabajo, ambos comandos y la sesión de Ana con su cierre Acciones: 4. Ejecuta `python3 comprobar.py 12.3` en la raíz.
4. **Misión final.** Ejecuta `python3 comprobar.py 12` desde la raíz con los mismos siete archivos aprobados. Si todo pasa, encontrarás un ZIP junto a comprobar.py. Se conserva cualquier entrega anterior. Extrae el archivo nuevo en otra carpeta, sigue el README y prueba una salida inmediata. El comprobador no publica el archivo.

Hay ocho laboratorios opcionales desde `labs/12.1.py` hasta `labs/12.8.py` y un desafío adicional en `labs/extra12.py`. Ejemplo de prueba desde la raíz del repositorio · `python3 comprobar.py lab 12.1`.

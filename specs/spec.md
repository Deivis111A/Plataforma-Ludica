# Especificación

## Contexto

El cliente requiere una plataforma web lúdica de cursos para niños de básica primaria (edades de 6 a 10 años), asignada al curso **Inglés** con la mecánica **Niveles**. El producto permite que el docente gestione clases y actividades de vocabulario y gramática básica en inglés (saludos, números del 1 al 20, colores, animales, familia, hogar y verbos básicos), y que los niños ingresen sin correo electrónico usando únicamente un código de clase, su alias y un avatar para resolver preguntas de opción múltiple y desbloquear niveles de forma progresiva.

## Historias de usuario

### H1. El docente gestiona las actividades del curso

Como docente, quiero crear, listar, consultar, actualizar y eliminar actividades con sus preguntas de inglés, para mantener organizado el contenido del curso por niveles.

**Criterios de aceptación**

- Dado que el docente envía una actividad con un título válido, un orden mayor o igual a 1 y al menos 5 preguntas (cada una con 3 o 4 opciones y una respuesta correcta incluida en las opciones), cuando solicita crearla en la API, entonces el sistema la guarda con su identificador y responde con estado 201.
- Dado que existen actividades registradas con distintos valores de orden, cuando el docente consulta la lista de actividades, entonces el sistema responde con estado 200 y las entrega ordenadas ascendentemente por el campo `orden`.
- Dado que el docente envía una actividad con título vacío, con menos de 5 preguntas, con una pregunta de menos de 3 o más de 4 opciones, o cuya respuesta correcta no está entre las opciones, cuando intenta crearla, entonces el sistema rechaza la petición con estado 422.
- Dado que una actividad existe en el sistema, cuando el docente la actualiza o la elimina, entonces sus preguntas se reemplazan o se eliminan junto con la actividad (estado 200 al actualizar y 204 al eliminar; estado 404 si el identificador no existe).

### H2. La plataforma inicia con contenido del curso

Como docente, quiero que la plataforma cargue contenido inicial de inglés al arrancar si la base de datos está vacía, para que los niños puedan practicar desde el primer despliegue sin configuración manual.

**Criterios de aceptación**

- Dado que la base de datos no tiene ninguna clase registrada, cuando la aplicación inicia su ciclo de vida, entonces crea exactamente 1 clase con un código de 6 caracteres, 3 niños ficticios con alias y avatar válidos, y 3 actividades de inglés con al menos 5 preguntas cada una.
- Dado que la base de datos ya contiene al menos una clase registrada, cuando la aplicación se reinicia o se vuelve a ejecutar la carga inicial, entonces no inserta registros nuevos y mantiene exactamente 1 clase, 3 niños y 3 actividades.

### H3. El niño entra con el código de la clase, su alias y un avatar

Como niño, quiero ingresar a la plataforma escribiendo el código de mi clase, eligiendo mi alias y seleccionando un avatar, para acceder a las actividades sin usar correo electrónico ni contraseña.

**Criterios de aceptación**

- Dado que existe una clase con código de 6 caracteres y niños asociados, cuando el niño escribe el código válido de la clase, entonces el sistema muestra la lista de alias registrados en esa clase y los 6 avatares disponibles (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho`, `rana`).
- Dado que el niño ingresa un código de clase inexistente o distinto de 6 caracteres, cuando intenta acceder, entonces el sistema impide el ingreso y notifica que el código de clase no existe.

### H4. El niño resuelve una actividad y sabe de inmediato si acertó

Como niño, quiero responder las preguntas de una actividad una a una y ver de inmediato si mi respuesta es correcta o incorrecta, para aprender vocabulario en inglés mientras juego.

**Criterios de aceptación**

- Dado que el niño está respondiendo una pregunta con 3 o 4 opciones, cuando selecciona una opción, entonces el sistema le indica de inmediato si la opción elegida coincide con la respuesta correcta antes de pasar a la siguiente pregunta.
- Dado que el niño responde todas las preguntas de una actividad completa, cuando finaliza la última pregunta, entonces el sistema registra un intento con los aciertos, el total de preguntas, la duración en segundos, la fecha y el porcentaje de aciertos calculado como `(aciertos / total) * 100`.

### H5. La plataforma aplica la regla de la mecánica

Como niño, quiero desbloquear el siguiente nivel cuando obtengo al menos 80 % de aciertos en el nivel actual, para avanzar progresivamente por las unidades de inglés.

**Criterios de aceptación**

- Dado que el niño ingresa por primera vez al curso, cuando consulta los niveles disponibles ordenados por el campo `orden`, entonces el nivel 1 (`orden = 1`) está abierto desde el inicio y los niveles siguientes permanecen bloqueados hasta cumplir el requisito del nivel anterior.
- Dado que el niño completa un intento en el nivel actual de 5 preguntas, cuando obtiene 4 o 5 aciertos (80 % o más), entonces el sistema desbloquea el siguiente nivel (`orden + 1`); cuando obtiene 3 aciertos o menos (menos del 80 %), el siguiente nivel permanece bloqueado.
- Dado que un nivel superior ya fue desbloqueado con al menos 80 % de aciertos, cuando el niño repite el nivel anterior y obtiene menos del 80 % en un nuevo intento, entonces el nivel ya desbloqueado permanece abierto y no se vuelve a cerrar.

### H6. El docente consulta el progreso de cada niño

Como docente, quiero consultar las métricas de avance y desempeño de los niños de mi clase, para hacer seguimiento de los niveles desbloqueados y los resultados en inglés.

**Criterios de aceptación**

- Dado que un niño ha completado uno o más intentos, cuando el docente consulta el progreso del niño, entonces el sistema muestra el tiempo total de juego como la suma de `duracion_segundos` de todos sus intentos y el número de actividades completadas contadas sin repetir.
- Dado que un niño ha realizado múltiples intentos en un mismo nivel, cuando el docente revisa el detalle del niño por nivel, entonces el sistema muestra el mejor porcentaje de aciertos obtenido en cada nivel.

## Requisitos funcionales

| Código | Requisito | Historia |
| --- | --- | --- |
| RF1 | Exponer endpoints REST CRUD en `/api/actividades` para listar, crear, consultar, actualizar y eliminar actividades y sus preguntas. | H1 |
| RF2 | Validar que cada actividad tenga título no vacío, mínimo 5 preguntas, entre 3 y 4 opciones por pregunta y respuesta correcta incluida en las opciones. | H1 |
| RF3 | Ejecutar una carga inicial idempotente en el ciclo de vida de la aplicación con 1 clase, 3 niños y 3 actividades de inglés de 5 preguntas cada una. | H2 |
| RF4 | Permitir el acceso del niño mediante código de clase de 6 caracteres, alias de la clase y uno de los 6 avatares definidos. | H3 |
| RF5 | Evaluar cada pregunta de forma inmediata y persistir el `Intento` al concluir la actividad. | H4 |
| RF6 | Mantener abierto el nivel 1 por defecto y desbloquear el nivel `orden + 1` únicamente cuando exista un intento con porcentaje >= 80 % en el nivel `orden`, sin volver a cerrarlo. | H5 |
| RF7 | Calcular y mostrar al docente el tiempo total de juego, las actividades completadas sin repetir y el mejor porcentaje por nivel de cada niño. | H6 |

## Requisitos no funcionales

| Código | Requisito | Cómo se verifica |
| --- | --- | --- |
| RNF1 | Separación por capas definida en `AGENTS.md` (`app/rutas/`, `app/servicios/`, `app/modelos/`). | Revisión de código y verificación de que las rutas no contienen consultas SQL directas ni lógica de negocio. |
| RNF2 | Cumplimiento de estilo Python definido en `pyproject.toml` (Ruff reglas E, F, B, I, máximo 100 caracteres). | Ejecución de `ruff check .` con salida sin errores. |
| RNF3 | Privacidad infantil: el niño no registra correo electrónico, contraseñas ni datos personales reales. | Revisión del modelo `Nino` y de los datos iniciales ficticios con alias de animales. |
| RNF4 | Persistencia de datos configurable mediante variable de entorno `DATABASE_URL` con valor por defecto `sqlite:///./plataforma.db`. | Inspección de `app/db.py` y ejecución de pruebas con base de datos SQLite en memoria. |

## Casos límite

- Creación o actualización de una actividad con exactamente 5 preguntas y 3 o 4 opciones: debe aceptarse (201/200); con 4 preguntas o 2/5 opciones debe rechazarse con 422.
- Consulta, actualización o eliminación de una actividad con `id` inexistente: debe responder con estado 404.
- Reinicio de la aplicación cuando la base de datos ya tiene la clase inicial: no debe lanzar error de unicidad en `clase.codigo` ni duplicar registros.
- Repetición de un nivel ya aprobado (>= 80 %) con un intento posterior de 40 %: el siguiente nivel permanece desbloqueado y el mejor porcentaje del nivel conserva 80 % o el máximo histórico.

## Fuera de alcance

- Actividades distintas a preguntas de opción múltiple con 3 o 4 opciones (por ejemplo, arrastrar elementos, audio de pronunciación o tocar regiones en un mapa interactivo).
- Recuperación de contraseña o cuentas por correo electrónico para niños o docentes.
- Autenticación multiusuario con roles avanzados o gestión de múltiples cursos simultáneos en una misma instancia.
- Temporizadores decrecientes por pregunta o mecánicas ajenas a Niveles (Estrellas, Misiones e insignias, Memoria de parejas, Racha diaria).

## Criterios de terminado

- Las historias H1 a H6 tienen sus criterios de aceptación verificables documentados y alineados con `specs/respuestas-cliente.md`.
- El modelo de datos cumple el contrato con las cinco entidades (`Clase`, `Nino`, `Actividad`, `Pregunta`, `Intento`).
- Las pruebas de aceptación de `tests/aceptacion/test_actividades.py` y `tests/aceptacion/test_datos_iniciales.py` pasan sin modificaciones junto con las pruebas existentes.
- `ruff check .` finaliza sin errores y la aplicación arranca entregando las 3 actividades iniciales de inglés en `/api/actividades`.

## Dudas abiertas

| Duda | Supuesto |
| --- | --- |
| ¿Qué sucede si el niño se desconecta o cierra la ventana a mitad de una lección? | Las respuestas ya contestadas se conservan en la sesión para permitir reanudar el nivel desde la última pregunta. |
| La ficha indica que los niveles superiores presentan mayor dificultad; ¿cómo se refleja en el contenido? | La dificultad se incrementa progresivamente mediante vocabulario de mayor complejidad y distractores léxicos cercanos en las opciones. |
| ¿Qué retroalimentación visual exacta recibe el niño al equivocarse en una pregunta? | Se muestra el indicador con la respuesta correcta antes de continuar con la siguiente pregunta para reforzar el vocabulario. |

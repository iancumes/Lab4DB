```
Facultad de Ingeniería
Departamento de Ciencias de la Computación
CC3089 Base de Datos 2
```
```
Semestre I 2026
```
# Laboratorio 04

# SQL + NoSQL

**I. Modalidad y fecha de entrega**

```
a) El laboratorio debe trabajarse en grupos.
b) Debe ser enviado antes del domingo 8 de marzo, a las 23:59 horas.
c) Luego de la fecha y hora límites, se restará 10 puntos por cada hora de atraso en la entrega.
```
**II. Objetivo y descripción de la actividad**

Esta actividad tiene como propósito poner en práctica lo aprendido en la conferencia SQL + NoSQL, es decir, integrar datos que se encuentren
en una base de datos relacional con datos que se encuentren en una base de datos no relacional, para luego ser cargados en una base de datos
que haga las veces de un data warehouse y finalmente, obtener insights relevantes de los datos ya integrados. Por favor, siéntase en libertad de
consultar al catedrático en cualquier momento.

Se espera ponga utilice sus conocimientos para realizar consultas en diferentes tipos de bases de datos y que adquiera (o mejore) habilidades
para trabajar con una herramienta para realizar procesos de ETL. Además, será necesario que analice y tome decisiones en cuanto a qué
tecnologías utilizará para poder resolver lo que se requiere en este laboratorio.

**III. Instrucciones generales y observaciones**

En Canvas podrá encontrar dos conjuntos de datos: **Datos_para_SQL_laboratorio_ 04 .zip** y **Datos_para_MongoDB_laboratorio_ 04 .zip** , los
cuales deberá explorar y comprender.

Deberá elegir una tecnología de base de datos relacional (ya sea on premise o cloud), luego deberá realizar toda la labor de DDL para que pueda
cargar en esta el conjunto de datos para SQL Luego, deberá crear una instancia de MongoDB (se sugiere utilizar Atlas) y deberá cargar en esta
el conjunto de datos para MongoDB. Luego, deberá elegir una herramienta para procesos de ETL y un lenguaje de programación que permitan
integrar ambos conjuntos de datos. Finalmente, deberá elegir una tecnología de base de datos que haga las veces de data warehouse. Si en
algún momento caso necesita apoyo, no dude en contactar al catedrático. Se recomienda verificar que la herramienta para realizar procesos de
ETL pueda ingestar datos provenientes de MongoDB.

Se deberá entregar un documento PDF que muestre evidencia de haber cargado los dos conjuntos de datos proporcionados y de haber completado
cada inciso de cada ejercicio.


```
Facultad de Ingeniería
Departamento de Ciencias de la Computación
CC3089 Base de Datos 2
```
```
Semestre I 2026
```
**Ejercicio 1 - Integración de datos con una herramienta para procesos de ETL**
_Observación: podrá utilizar cualquier herramienta de procesos de ETL a su elección._

2.1 Ingeste los datos que se encuentran en la base de datos relacional. Revise si es necesario realizar algún tipo de limpieza sobre los datos.

2. 2 Ingeste los datos que se encuentran en la base de datos no relacional. Revise si es necesario realizar algún tipo de limpieza sobre los
datos.

2.3 Integre ambas fuentes de datos por medio de la herramienta de procesos de ETL.

2.4 Configure la herramienta para que el proceso de ETL se ejecute cada cierto tiempo (la frecuencia de ejecución queda a su criterio)

2.4 Los datos integrados se deberán cargar en la base de datos que hace las veces de data warehouse, sin que se necesite su intervención.

**Ejercicio 2 - Integración de datos con un lenguaje de programación**
_Observación: podrá utilizar cualquier lenguaje de programación a su elección._

2.1 Ingeste los datos que se encuentran en la base de datos relacional. Revise si es necesario realizar algún tipo de limpieza sobre los datos.

2. 2 Ingeste los datos que se encuentran en la base de datos no relacional. Revise si es necesario realizar algún tipo de limpieza sobre los
datos.

2.3 Integre ambos datos en memoria.

2.4 Cargue los datos integrados en la base de datos que hará las veces de un data warehouse.

**Ejercicio 3 - Insights sobre los datos**

Para que este laboratorio tenga un sentido y se parezca lo más posible a un escenario real, una vez se hayan integrado los datos provenientes
de la base de datos relacional y de la base de datos no relacional, se deberá buscar insights en los datos y dar recomendaciones que motiven a
la acción. Deberá obtener **tres insights** de los datos y deberá explicarlos.

**IV. Temas a reforzar**

- Consultas en bases de datos SQL.
- Consultas en bases de datos no SQL.
- Integración de datos por medio de una herramienta de procesos de ETL.
- Integración de datos por medio de un lenguaje de programación.

**V. Documentos a entregar**

- Documento con los resultados de todos los incisos y que incluya evidencias según aplique el inciso (jpeg, png o similar).
- Código fuente utilizado para integrar los datos con un lenguaje de programación.
- Script con queries utilizadas.


```
Facultad de Ingeniería
Departamento de Ciencias de la Computación
CC3089 Base de Datos 2
```
```
Semestre I 2026
```
**VI. Evaluación**

- Ejercicio #1: 5 0 puntos (10 puntos cada inciso)
- Ejercicio #2: 35 puntos (incisos 2.1-2.3: 10 puntos cada uno, inciso 2.4: 5 puntos)
- Ejercicio #3: 15 puntos (5 puntos cada insight)
    **Total: 100 puntos**

**VII. Referencias**

Dependen de las herramientas que los estudiantes elijan para trabajar.



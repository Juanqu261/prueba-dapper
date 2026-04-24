# Prueba Técnica Dapper - ETL de Normatividad ANI

Este repositorio contiene un flujo ETL refactorizado y modularizado diseñado para extraer, validar y almacenar normativas de la Agencia Nacional de Infraestructura (ANI) de Colombia.

## Ejecucion

### Docker

Al iniciar, se levantarán los servicios de Airflow (Webserver, Scheduler) y la base de datos PostgreSQL que incluye un script de auto-inicialización (`init.sql`) para crear las tablas necesarias en el primer arranque.

```bash
docker-compose up -d
```

### Usando Makefile
Si te encuentras en un entorno basado en Unix (Linux), puedes utilizar los atajos del Makefile. Por ejemplo, para levantar los contenedores:
```bash
make up
```

La interfaz de Airflow estará disponible en `http://localhost:8080`.

---

## Reglas de Validación

1. **Longitud Máxima del Título** (`max_title_length`)
   - **Tipo:** Entero (`int`) configurable desde `src/rules.json`.
   - **Lógica:** Si la longitud del título extraído supera este límite (actualmente 65), el registro es descartado en la fase de extracción.

2. **Limpieza de Caracteres y Comillas** (`clean_quotes`)
   - **Tipo:** Mapeo de diccionarios y Regex (`String` / `Regex`).
   - **Lógica:** Elimina automáticamente múltiples representaciones Unicode de comillas (simples, dobles, tipográficas) y normaliza los espacios en blanco. Es una lógica fija interna del motor.

3. **Validación de Fechas** (`is_valid_created_at`)
   - **Tipo:** Lógica de Tipos (`Boolean` / `Datetime`).
   - **Lógica:** Verifica que la fecha capturada (`created_at`) no esté vacía y que posea un formato de string o `datetime` válido antes de permitir su paso al estructurado final.

4. **Reglas Dinámicas por Campo**
   - **Tipo:** Configuraciones múltiples (`String` / `Boolean` / `Regex`).
   - **Lógica:** Desde el archivo `rules.json` se definen las propiedades de cada campo extraído:
     - `type`: Fuerza al campo a tener un tipo de dato específico (ej. "string", "datetime", "boolean").
     - `regex` (Opcional): Fuerza a los campos de tipo string a cumplir un patrón de expresión regular (ej. validar que un link empieza por http).
     - `required`: Determina la penalización. Si la validación falla (o es nula) y el campo es obligatorio (`true`), se descarta la fila completa. Si no es obligatorio (`false`), el campo simplemente se limpia y se setea a `NULL` (`None` en Python).

---

## Esquema DDL

![alt text](image.png)

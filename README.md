# Prueba Técnica Dapper - ETL de Normatividad ANI

Este repositorio contiene un flujo ETL refactorizado y modularizado diseñado para extraer, validar y almacenar normativas de la Agencia Nacional de Infraestructura (ANI) de Colombia.

## Ejecucion

Puedes levantar toda la infraestructura necesaria de forma local utilizando Docker. Al iniciar, se levantarán los servicios de Airflow (Webserver, Scheduler) y la base de datos PostgreSQL que incluye un script de auto-inicialización (`init.sql`) para crear las tablas necesarias en el primer arranque.

### Usando Docker Compose
En la terminal, ubicado en la raíz del proyecto, ejecuta:
```bash
docker-compose up -d
```

### Usando Makefile
Si te encuentras en un entorno basado en Unix (Linux), puedes utilizar los atajos del Makefile. Por ejemplo, para levantar los contenedores:
```bash
make up
```

Una vez que los contenedores estén corriendo, la interfaz de Airflow estará disponible en `http://localhost:8080`.

---

## Reglas de Validación

El proceso ETL aplica una serie de reglas de negocio antes de persistir la información. Estas reglas han sido parametrizadas para poder ajustarse sin modificar el código fuente.

1. **Longitud Máxima del Título** (`max_title_length`)
   - **Tipo:** Entero (`int`) configurable desde `src/rules.json`.
   - **Lógica:** Si la longitud del título extraído supera este límite (actualmente 65), el registro es descartado en la fase de extracción.

2. **Limpieza de Caracteres y Comillas** (`clean_quotes`)
   - **Tipo:** Mapeo de diccionarios y Regex (`String` / `Regex`).
   - **Lógica:** Elimina automáticamente múltiples representaciones Unicode de comillas (simples, dobles, tipográficas) y normaliza los espacios en blanco. Es una lógica fija interna del motor.

3. **Validación de Fechas** (`is_valid_created_at`)
   - **Tipo:** Lógica de Tipos (`Boolean` / `Datetime`).
   - **Lógica:** Verifica que la fecha capturada (`created_at`) no esté vacía y que posea un formato de string o `datetime` válido antes de permitir su paso al estructurado final.

4. **Reglas de Sanidad Estructural** (Integridad en DAG)
   - **Tipo:** Validación estructural (`Boolean`).
   - **Lógica:** La tarea de validación del DAG (`validate_task`) actúa como red de contención final verificando que campos estrictamente requeridos, como `title` y `external_link`, existan y no sean nulos (evitando excepciones en la BD causadas por caídas parciales del scraper).

---

## Esquema DDL

![alt text](image.png)

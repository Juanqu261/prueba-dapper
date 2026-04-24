from airflow import DAG
# from airflow.providers.standard.operators.python import PythonOperator
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

def extract_task(**context):
    """
    Tarea de extracción: Utiliza scrape_page.
    """
    from src.extraction import scrape_page
    from src.main import check_for_new_content
    from src.config import settings
    from airflow.exceptions import AirflowSkipException
    
    dag_run_conf = context.get('dag_run').conf if context.get('dag_run') and context.get('dag_run').conf else {}
    dag_params = context.get('params', {})
    
    # Prioridad: 1. dag_run_conf (Trigger manual) 2. params por defecto 3. settings.json
    num_pages = dag_run_conf.get('num_pages_to_scrape', dag_params.get('num_pages_to_scrape', settings.rules.scraping.default_num_pages_to_scrape))
    num_pages_to_scrape = int(num_pages)
    
    force_scrape = dag_run_conf.get('force_scrape', dag_params.get('force_scrape', False))
    if isinstance(force_scrape, str):
        force_scrape = force_scrape.lower() == 'true'
    
    check_pages = settings.rules.scraping.num_pages_to_check_for_new_content
    
    if not force_scrape:
        print(f"Verificando si hay contenido nuevo...")
        has_new_content = check_for_new_content(min(check_pages, num_pages_to_scrape))
        
        if not has_new_content:
            print("No se detectó contenido nuevo. Scraping omitido.")
            raise AirflowSkipException("No new content found, skipping downstream tasks.")
    else:
        print("Parametro force_scrape detectado. Forzando el scraping...")
    
    all_normas_data = []
    print(f"Extrayendo datos de {num_pages_to_scrape} páginas...")
    
    for page_num in range(num_pages_to_scrape):
        page_data = scrape_page(page_num, verbose=True)
        all_normas_data.extend(page_data)
        
    print(f"Total registros extraídos: {len(all_normas_data)}")
    # Pasamos los datos a la siguiente tarea por XCom
    return all_normas_data

def validate_task(**context):
    raw_data = context['ti'].xcom_pull(task_ids='extract_task')
    
    if not raw_data:
        print("No hay datos para validar.")
        return []
        
    import re
    from datetime import datetime
    from src.config import settings
    
    field_rules = settings.rules.validations.fields
    validated_data = []
    print(f"Validando {len(raw_data)} registros con {len(field_rules)} reglas de campo...")
    
    for record in raw_data:
        is_row_valid = True
        
        for field_name, rules in field_rules.items():
            value = record.get(field_name)
            field_is_valid = True
            
            # Chequeo nulos y vacios
            if value is None or (isinstance(value, str) and not value.strip()):
                field_is_valid = False
            else:
                # Validar tipos
                if rules.type == 'string' and not isinstance(value, str):
                    field_is_valid = False
                elif rules.type == 'integer' and not isinstance(value, int):
                    field_is_valid = False
                elif rules.type == 'boolean' and not isinstance(value, bool):
                    field_is_valid = False
                elif rules.type == 'datetime':
                    if not isinstance(value, datetime) and not isinstance(value, str):
                        field_is_valid = False
                        
                # Validar regex
                if field_is_valid and rules.regex and isinstance(value, str):
                    if not re.match(rules.regex, value):
                        field_is_valid = False
                        print(f"Campo '{field_name}' no cumple regex: {rules.regex}")
            
            # Aplicar reglas de obligatoriedad
            if not field_is_valid:
                if rules.required:
                    print(f"Fila DESCARTADA: Campo obligatorio '{field_name}' inválido o nulo. Valor: {value}")
                    is_row_valid = False
                    break # Dejar de validar otros campos de esta fila
                else:
                    print(f"Campo opcional '{field_name}' inválido. Seteando a NULL. Valor original: {value}")
                    record[field_name] = None
                    
        if is_row_valid:
            validated_data.append(record)
            
    print(f"Total registros validados exitosamente: {len(validated_data)}")
    return validated_data

def load_task(**context):
    """
    Insercion en DB
    """
    import pandas as pd
    from src.database import DatabaseManager, insert_new_records
    from src.config import settings
    
    validated_data = context['ti'].xcom_pull(task_ids='validate_task')
    
    if not validated_data:
        print("No hay datos para insertar.")
        return
        
    df_normas = pd.DataFrame(validated_data)
    print(f"Iniciando inserción de {len(df_normas)} registros...")
    
    db_manager = DatabaseManager()
    if not db_manager.connect():
        raise Exception("Error de conexión a la base de datos")
        
    try:
        entity_val = settings.rules.scraping.entity_value
        inserted_count, status_message = insert_new_records(db_manager, df_normas, entity_val)
        print(f"Resultado de inserción: {status_message}")
    finally:
        db_manager.close()

# DAG
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'ani_scraping_etl',
    default_args=default_args,
    description='ETL para extraer normativas de ANI',
    schedule_interval=timedelta(days=1),
    start_date=datetime(2026, 4, 24),
    catchup=False,
    tags=['scraping', 'ani'],
    params={
        'num_pages_to_scrape': 3,
        'force_scrape': True
    }
) as dag:

    t1_extract = PythonOperator(
        task_id='extract_task',
        python_callable=extract_task,
        provide_context=True,
    )

    t2_validate = PythonOperator(
        task_id='validate_task',
        python_callable=validate_task,
        provide_context=True,
    )

    t3_load = PythonOperator(
        task_id='load_task',
        python_callable=load_task,
        provide_context=True,
    )

    t1_extract >> t2_validate >> t3_load

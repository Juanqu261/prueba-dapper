from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from datetime import datetime, timedelta

def extract_task(**context):
    """
    Tarea de extracción: Utiliza scrape_page.
    """
    from src.extraction import scrape_page
    from src.main import check_for_new_content
    from src.config import settings
    from airflow.exceptions import AirflowSkipException
    
    # parametros dinamicos para el DAG
    dag_run_conf = context.get('dag_run').conf if context.get('dag_run') and context.get('dag_run').conf else {}
    
    num_pages_to_scrape = dag_run_conf.get('num_pages_to_scrape', settings.rules.scraping.default_num_pages_to_scrape)
    force_scrape = dag_run_conf.get('force_scrape', False)
    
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
        
    validated_data = []
    print(f"Validando {len(raw_data)} registros...")
    
    for record in raw_data:
        # Validación de integridad extra: asegurar que los campos obligatorios existan
        # ya que la extracción pudo haber fallado parcialmente
        is_valid = True
        
        if not record.get('title'):
            print(f"Registro sin título descartado.")
            is_valid = False
            
        if not record.get('external_link'):
            print(f"Registro sin enlace descartado: {record.get('title')}")
            is_valid = False
            
        if is_valid:
            validated_data.append(record)
            
    print(f"Total registros validados: {len(validated_data)}")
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
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['scraping', 'ani'],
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

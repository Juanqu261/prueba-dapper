"""
python -m pytest tests/test_validation.py -v
"""

import pytest
from datetime import datetime
from src.validation import validate_records
from src.config import FieldValidation

# registro base
@pytest.fixture
def base_record():
    return {
        "title": "Resolución de prueba",
        "created_at": datetime.now(),
        "update_at": datetime.now(),
        "is_active": True,
        "gtype": "Resolucion",
        "entity": "Agencia",
        "external_link": "https://www.ani.gov.co/documento",
        "rtype_id": 14,
        "summary": "Resumen corto",
        "classification_id": 13
    }

# Reglas base que imitan al json
@pytest.fixture
def base_rules():
    return {
        "title": FieldValidation(type="string", required=True),
        "created_at": FieldValidation(type="datetime", required=True),
        "external_link": FieldValidation(type="string", required=True, regex="^https?://.*"),
        "summary": FieldValidation(type="string", required=False)
    }

def test_valid_record_passes(base_record, base_rules):
    """Prueba que un registro perfectamente estructurado pase la validación."""
    result = validate_records([base_record], base_rules)
    assert len(result) == 1
    assert result[0] == base_record

def test_missing_required_field_discards_row(base_record, base_rules):
    """Prueba que si falta un campo OBLIGATORIO, la fila entera se descarte."""
    base_record["title"] = "" # Vacio
    result = validate_records([base_record], base_rules)
    assert len(result) == 0 # Descartado

def test_invalid_regex_discards_row(base_record, base_rules):
    """Prueba que un enlace sin 'http' rompa el regex y descarte el registro."""
    base_record["external_link"] = "ftp://www.ani.gov.co/documento"
    result = validate_records([base_record], base_rules)
    assert len(result) == 0

def test_invalid_optional_field_set_to_none(base_record, base_rules):
    """Prueba que si un campo OPCIONAL (ej: summary) falla en tipo, la fila pase pero el campo sea nulo."""
    base_record["summary"] = 12345 # Se esperaba string
    result = validate_records([base_record], base_rules)
    assert len(result) == 1 # La fila paso
    assert result[0]["summary"] is None # Pero el campo fue castigado a nulo

def test_dynamic_rules_modification(base_record, base_rules):
    """
    Prueba CLAVE: Demuestra que el flujo se adapta si cambiamos las reglas programáticamente (simulando cambiar rules.json).
    Vamos a hacer que 'summary' sea obligatorio, y como le pasaremos un entero, debería descartar toda la fila.
    """
    # Alteramos la regla
    base_rules["summary"] = FieldValidation(type="string", required=True)
    
    # Rompemos el campo
    base_record["summary"] = 12345 
    
    result = validate_records([base_record], base_rules)
    assert len(result) == 0 # fila se descarta

import re
from datetime import datetime

def validate_records(raw_data: list, field_rules: dict) -> list:
    """
    Valida una lista de registros extraídos contra las reglas configuradas.
    Descarta filas con campos obligatorios inválidos y setea a None los opcionales inválidos.
    """
    if not raw_data:
        print("No hay datos para validar.")
        return []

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

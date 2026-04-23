import json
import os
from typing import Dict, Any

class StorageService:
    """Servicio para persistir el estado del portafolio en un archivo JSON."""
    
    FILE_PATH = "data/portfolio_state.json"

    @staticmethod
    def save_state(state_dict: Dict[str, Any]) -> bool:
        """Serializa y guarda el diccionario del portafolio en disco."""
        os.makedirs(os.path.dirname(StorageService.FILE_PATH), exist_ok=True)
        
        try:
            with open(StorageService.FILE_PATH, 'w', encoding='utf-8') as f:
                json.dump(state_dict, f, indent=4, default=str) # default=str maneja fechas
            return True
        except Exception as e:
            print(f"Error guardando el archivo: {e}")
            return False

    @staticmethod
    def load_state() -> Dict[str, Any]:
        """Lee el archivo JSON y lo retorna como diccionario. Retorna dict vacío si no existe."""
        if not os.path.exists(StorageService.FILE_PATH):
            return {}
            
        try:
            with open(StorageService.FILE_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error leyendo el archivo: {e}")
            return {}
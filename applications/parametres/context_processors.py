"""Context processors parametres - Pharmacie Pro"""
def configuration_pharmacie(request):
    try:
        from .models import ConfigurationPharmacie
        config = ConfigurationPharmacie.obtenir_configuration()
        return {'pharmacie_config': config}
    except Exception:
        return {'pharmacie_config': None}

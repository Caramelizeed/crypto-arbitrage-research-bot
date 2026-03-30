# research.py

from exchange_utils import validate_exchange, load_exchange

def research_exchanges(exchange_names):
    
    valid_exchanges = {}
    invalid_exchanges = []
    
    for name in exchange_names:
        name = name.lower()
        
        if validate_exchange(name):
            exchange = load_exchange(name)
            if exchange:
                valid_exchanges[name] = exchange
        else:
            invalid_exchanges.append(name)
    
    return valid_exchanges, invalid_exchanges
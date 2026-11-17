"""Explicit translation of monthly baseline-comparison output, not an Excel evaluator."""
from decimal import Decimal, InvalidOperation, localcontext

def number(value):
    if value is None or value == '': return None
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError('Enter a finite number.')
    if not result.is_finite() or abs(result) > Decimal('1e12'):
        raise ValueError('Enter a finite number within the supported range.')
    return result

def output_result(energy, readings, temperature, pressure, baseline):
    """Source E. Output (BaselineCompare): D20:D29 and E33:H44; pressure mmHg."""
    raw = [number(x) for x in readings if x not in (None, '')]
    temp, press = number(temperature), number(pressure)
    base_temp, base_press = number(baseline.get('temperature')), number(baseline.get('pressure'))
    reference, tg51 = number(energy.get('raw')), number(energy.get('tg51'))
    if not raw or any(x is None for x in [temp, press, base_temp, base_press, reference, tg51]):
        return {'status': 'Incomplete', 'detail': 'Measurement and baseline inputs are required.'}
    if press <= 0 or base_press <= 0 or reference == 0 or temp <= Decimal('-273.2') or base_temp <= Decimal('-273.2'):
        return {'status': 'Invalid', 'detail': 'Check pressure, temperature, and nonzero reference reading.'}
    with localcontext() as ctx:
        ctx.prec = 28
        mean = sum(raw) / len(raw)
        corrected = (Decimal('273.2') + temp) * 760 / (press * Decimal('295.2')) * mean
        base_corrected = (Decimal('273.2') + base_temp) * 760 / (base_press * Decimal('295.2')) * reference
        result = corrected / base_corrected * tg51
        deviation = (result - 1) * 100
        tolerance = number(baseline.get('tolerance', '0.02'))
        return {'mean': str(mean), 'corrected': str(corrected), 'output': str(result), 'deviation': str(deviation),
                'status': 'Pass' if abs(result - 1) <= tolerance else 'Fail', 'detail': ''}

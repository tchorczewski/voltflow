import datetime
import json
from typing import Any, Dict


def format_and_write(reports: Dict[str, Any]) -> None:
    '''Write report dataframes to a JSON file.'''
    output = {}
    for name, df in reports.items():
        output[name] = json.loads(df.to_json(orient='records', date_format='iso'))

    with open(f'src/data/output/report_{datetime.date.today()}.json', 'w') as f:
        json.dump(output, f, indent=2)



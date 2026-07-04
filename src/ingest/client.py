import datetime
import json
import os
import re
from datetime import date
from typing import List, Optional, Tuple

import requests


def get_data(todays_date: date) -> None:
    '''Download and save a price file for the given date.'''
    url = f"https://api.energidataservice.dk/dataset/DayAheadPrices/download?format=json&start={todays_date.strftime('%Y-%m-%d')}"
    myResponse = requests.get(url)
    if myResponse.ok:
        outputpath = f'src/data/input/dayaheadprices_{todays_date}.json'
        with open(outputpath, 'w') as f:
            json.dump(myResponse.json(), f, indent=2)
    else:
        myResponse.raise_for_status()


def fill_gaps() -> None:
    '''Fill any missing daily input files.'''
    gaps = _find_gaps()
    if gaps:
        for gap in gaps:
            for i in range(1, gap[2]):
                get_data((gap[0] + datetime.timedelta(days=i)))


def _find_gaps() -> List[Tuple[date, date, int]]:
    '''Find missing date ranges between existing input files.'''
    gaps = []
    files = sorted(os.listdir('src/data/input'))
    if files:
        if len(files) >= 2:
            for i in range(len(files) - 1):
                creation_date = _find_date(files[i])
                next_file_date = _find_date(files[i + 1])
                if creation_date and next_file_date:
                    diff = (next_file_date - creation_date).days
                    if diff > 1:
                        gaps.append((creation_date, next_file_date, diff))

        last_day = _find_date(files[-1])
        if last_day is None:
            return gaps
        dff = (datetime.date.today() - last_day).days
        if dff > 1:
            gaps.append((last_day, datetime.date.today(), dff))
    return gaps


def _find_date(data: str) -> Optional[date]:
    '''Parse a YYYY-MM-DD date from a filename.'''
    reg = re.search(r'\d{4}-\d{2}-\d{2}', data)
    if reg:
        return datetime.datetime.strptime(reg.group(), '%Y-%m-%d').date()
    else:
        return None
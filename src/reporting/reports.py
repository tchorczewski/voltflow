from typing import Any, Dict

import numpy as np
import pandas as pd


class ReportRunner:
    def __init__(self, conn: Any) -> None:
        '''Load the price data for reporting.'''
        self.conn = conn
        self.df = pd.read_sql("SELECT * FROM dayaheadprices", self.conn)

    def run_reports(self) -> Dict[str, Any]:
        '''Run all report methods and collect their results.'''
        reports = {}
        for i in dir(self):
            item = getattr(self, i)
            if callable(item) and not i.startswith("__") and i != "run_reports":
                print(f'Running report: {i}')
                reports[i] = item()
        return reports

    def basic_analysis(self) -> Any:
        '''Summarize price ranges by area.'''
        return self.df.groupby('price_area').aggregate(['min', 'max', 'mean', 'median'])

    def area_comparison(self) -> Any:
        '''Compare prices between areas.'''
        pivoted_df = pd.pivot_table(self.df, 'day_ahead_price_eur', 'time_utc', 'price_area')
        pivoted_df['dk1_dk2_diff'] = pivoted_df['DK1'] - pivoted_df['DK2']
        return pivoted_df.reset_index()

    def extreme_daily_values(self) -> Any:
        '''Find the daily minimum and maximum price values.'''
        modded_df = self.df
        modded_df['date'] = pd.to_datetime(modded_df['time_utc']).dt.date
        return modded_df.groupby(['price_area', 'date'])['day_ahead_price_eur'].aggregate(['min', 'max']).reset_index()

    def day_over_trend(self) -> Any:
        '''Show the day-over-day price trend.'''
        modded_df = self.df
        modded_df['date'] = pd.to_datetime(modded_df['time_utc']).dt.date
        modded_df = modded_df.groupby(['price_area', 'date'])['day_ahead_price_eur'].aggregate('mean')
        modded_df = modded_df.groupby(level='price_area').diff().reset_index()
        return modded_df

    def hour_over_trend(self) -> Any:
        '''Show the price trend by hour.'''
        modded_df = self.df
        modded_df['date'] = pd.to_datetime(modded_df['time_utc']).dt.date
        modded_df['hour'] = pd.to_datetime(modded_df['time_utc']).dt.hour
        return modded_df.groupby(['price_area', 'date', 'hour'])['day_ahead_price_eur'].aggregate('mean').reset_index()

    def daily_volatility(self) -> Any:
        '''Measure daily volatility by area.'''
        modded_df = self.df
        modded_df['date'] = pd.to_datetime(modded_df['time_utc']).dt.date
        return modded_df.groupby(['price_area', 'date', ])['day_ahead_price_eur'].aggregate(np.std).reset_index()

    def weekday_vs_weekend(self) -> Any:
        '''Compare weekday and weekend prices.'''
        modded_df = self.df
        modded_df['weekday'] = modded_df['time_utc'].dt.day_name()
        modded_df["is_weekend"] = (modded_df['weekday'] == 'Saturday') | (modded_df['weekday'] == 'Sunday')
        return modded_df.groupby(['price_area', 'is_weekend'])['day_ahead_price_eur'].aggregate('mean').reset_index()

    def highest_lowest_avg_day(self) -> Any:
        '''Find the highest average day per area.'''
        modded_df = self.df
        modded_df['date'] = pd.to_datetime(modded_df['time_utc']).dt.date
        groupped = modded_df.groupby(['price_area', 'date'])['day_ahead_price_eur'].aggregate(['mean'])
        groupped = groupped.groupby(level='price_area')['mean'].idxmax().reset_index().rename(columns={'mean': 'highest_avg_day'})
        return groupped

    def three_day_rolling_avg(self) -> Any:
        '''Compute a three-day rolling average.'''
        modded_df = self.df
        modded_df['date'] = pd.to_datetime(modded_df['time_utc']).dt.date
        rol = modded_df.groupby(['price_area', 'date'])['day_ahead_price_eur'].aggregate('mean')
        rol = rol.groupby(level='price_area').rolling(3).mean()
        rol = rol.droplevel(0).reset_index().rename(columns={'day_ahead_price_eur': 'three_day_rolling_avg'})
        return rol

    def areas_correlation(self) -> Any:
        '''Measure correlation between areas.'''
        pivoted_df = pd.pivot_table(self.df, 'day_ahead_price_eur', 'time_utc', 'price_area')
        return pivoted_df.corr().reset_index()
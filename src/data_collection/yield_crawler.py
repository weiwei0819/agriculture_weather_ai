# src/data_collection/yield_crawler.py
import pandas as pd
import numpy as np
import os
from datetime import datetime


class YieldDataGenerator:
    """农作物产量数据生成器"""

    def __init__(self):
        # 亳州农业基本情况
        self.base_yields = {
            '小麦': 350,  # 万吨
            '玉米': 280,
            '大豆': 120
        }

        # 种植面积趋势
        self.base_area = 550  # 千公顷

        # 价格基准
        self.base_prices = {
            '小麦': 2400,  # 元/吨
            '玉米': 2200,
            '大豆': 4800
        }

    def generate_yield_data(self, start_year=2010, end_year=2024):
        """生成历年产量数据"""
        print(f"🌾 正在生成 {start_year} 到 {end_year} 年的产量数据...")

        yield_data = []

        for year in range(start_year, end_year + 1):
            year_offset = year - start_year

            # 趋势因素（技术进步）
            tech_factor = 1 + year_offset * 0.015  # 每年1.5%的技术进步

            # 随机气候因素（影响产量）
            climate_factor_wheat = np.random.normal(1, 0.08)  # 小麦气候因子
            climate_factor_corn = np.random.normal(1, 0.1)  # 玉米气候因子
            climate_factor_soybean = np.random.normal(1, 0.12)  # 大豆气候因子

            # 政策因素（某些年份有政策支持）
            policy_factor = 1.0
            if year in [2012, 2016, 2020]:  # 假设这些年份有特殊政策
                policy_factor = 1.05

            # 计算各作物产量
            wheat_yield = self.base_yields['小麦'] * tech_factor * climate_factor_wheat * policy_factor
            corn_yield = self.base_yields['玉米'] * tech_factor * climate_factor_corn * policy_factor
            soybean_yield = self.base_yields['大豆'] * tech_factor * climate_factor_soybean * policy_factor

            # 确保产量非负
            wheat_yield = max(wheat_yield, 50)
            corn_yield = max(corn_yield, 40)
            soybean_yield = max(soybean_yield, 20)

            # 种植面积（逐年略有增加）
            area = self.base_area + year_offset * 5 + np.random.uniform(-10, 10)

            yield_data.append({
                '年份': year,
                '小麦产量(万吨)': round(wheat_yield, 1),
                '玉米产量(万吨)': round(corn_yield, 1),
                '大豆产量(万吨)': round(soybean_yield, 1),
                '粮食总产量(万吨)': round(wheat_yield + corn_yield + soybean_yield, 1),
                '种植面积(千公顷)': round(area, 1),
                '单产(吨/公顷)': round((wheat_yield + corn_yield + soybean_yield) / area * 1000, 1)  # 换算成公斤/公顷
            })

        df = pd.DataFrame(yield_data)
        print(f"✅ 生成 {len(df)} 年产量数据")
        return df

    def generate_price_data(self, start_year=2010, end_year=2024):
        """生成市场价格数据"""
        print("💰 正在生成市场价格数据...")

        # 生成月度价格数据
        price_data = []
        current_date = datetime(start_year, 1, 1)
        end_date = datetime(end_year, 12, 31)

        while current_date <= end_date:
            year = current_date.year
            month = current_date.month

            # 基础价格趋势（随时间上涨）
            year_factor = 1 + (year - start_year) * 0.02  # 每年上涨2%

            # 季节性因素
            if month in [9, 10]:  # 收获季，价格较低
                season_factor = 0.9 + np.random.uniform(-0.05, 0.05)
            elif month in [2, 3]:  # 青黄不接，价格较高
                season_factor = 1.1 + np.random.uniform(-0.05, 0.05)
            else:
                season_factor = 1.0 + np.random.uniform(-0.03, 0.03)

            # 随机波动
            random_factor = np.random.normal(1, 0.05)

            # 计算价格
            wheat_price = self.base_prices['小麦'] * year_factor * season_factor * random_factor
            corn_price = self.base_prices['玉米'] * year_factor * season_factor * random_factor
            soybean_price = self.base_prices['大豆'] * year_factor * season_factor * random_factor

            price_data.append({
                '年份': year,
                '月份': month,
                '日期': current_date.strftime('%Y-%m'),
                '小麦价格(元/吨)': round(wheat_price, 1),
                '玉米价格(元/吨)': round(corn_price, 1),
                '大豆价格(元/吨)': round(soybean_price, 1),
                '蔬菜价格指数': round(100 + (year - start_year) * 2 + np.random.uniform(-10, 10), 1)
            })

            # 下一个月
            if month == 12:
                current_date = datetime(year + 1, 1, 1)
            else:
                current_date = datetime(year, month + 1, 1)

        df = pd.DataFrame(price_data)
        print(f"✅ 生成 {len(df)} 个月价格数据")
        return df

    def validate_data(self, df, data_type='产量'):
        """验证生成的数据"""
        print(f"\n🔍 {data_type}数据验证...")

        print(f"数据形状: {df.shape}")
        print(f"年份范围: {df['年份'].min()} 到 {df['年份'].max()}")

        # 检查缺失值
        missing = df.isnull().sum()
        if missing.sum() > 0:
            print(f"⚠️ 缺失值: {missing[missing > 0]}")
        else:
            print("✅ 无缺失值")

        # 检查数据范围
        if '小麦产量(万吨)' in df.columns:
            print(f"小麦产量范围: {df['小麦产量(万吨)'].min():.1f} - {df['小麦产量(万吨)'].max():.1f} 万吨")
        if '种植面积(千公顷)' in df.columns:
            print(f"种植面积范围: {df['种植面积(千公顷)'].min():.1f} - {df['种植面积(千公顷)'].max():.1f} 千公顷")

        return True


# 主程序
if __name__ == "__main__":
    print("=" * 60)
    print("🌾 亳州农作物产量数据生成器")
    print("=" * 60)

    # 创建数据生成器
    generator = YieldDataGenerator()

    # 生成产量数据
    print("\n1. 生成产量数据...")
    yield_df = generator.generate_yield_data(2010, 2024)
    generator.validate_data(yield_df, '产量')

    # 保存产量数据
    yield_dir = 'data/yield'
    os.makedirs(yield_dir, exist_ok=True)
    yield_path = os.path.join(yield_dir, '亳州历年农作物产量.csv')
    yield_df.to_csv(yield_path, index=False, encoding='utf-8-sig')
    print(f"💾 产量数据已保存到: {yield_path}")

    # 生成价格数据
    print("\n2. 生成价格数据...")
    price_df = generator.generate_price_data(2010, 2024)
    generator.validate_data(price_df, '价格')

    # 保存价格数据
    market_dir = 'data/market'
    os.makedirs(market_dir, exist_ok=True)
    price_path = os.path.join(market_dir, '农产品市场价格.csv')
    price_df.to_csv(price_path, index=False, encoding='utf-8-sig')
    print(f"💾 价格数据已保存到: {price_path}")

    # 显示数据预览
    print("\n📊 产量数据预览:")
    print(yield_df.head())

    print("\n📈 产量趋势统计:")
    print(f"平均小麦产量: {yield_df['小麦产量(万吨)'].mean():.1f} 万吨")
    print(f"平均玉米产量: {yield_df['玉米产量(万吨)'].mean():.1f} 万吨")
    print(f"平均大豆产量: {yield_df['大豆产量(万吨)'].mean():.1f} 万吨")
    print(
        f"总产量增长率: {((yield_df.iloc[-1]['粮食总产量(万吨)'] - yield_df.iloc[0]['粮食总产量(万吨)']) / yield_df.iloc[0]['粮食总产量(万吨)'] * 100):.1f}%")

    print("\n🎉 产量数据生成完成！")
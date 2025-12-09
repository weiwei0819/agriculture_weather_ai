# src/data_collection/weather_extended.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os


class WeatherDataGenerator:
    """生成模拟气象数据"""

    def __init__(self):
        self.base_temp_pattern = {
            1: 0, 2: 2, 3: 8, 4: 15, 5: 20, 6: 25,
            7: 28, 8: 27, 9: 22, 10: 16, 11: 9, 12: 3
        }

        self.rainfall_pattern = {
            1: 0.1, 2: 0.2, 3: 0.3, 4: 0.4, 5: 0.5, 6: 0.8,
            7: 1.0, 8: 0.9, 9: 0.6, 10: 0.3, 11: 0.2, 12: 0.1
        }

    def generate_daily_weather(self, date):
        """生成单日天气数据"""
        month = date.month
        year = date.year

        # 基础温度（随月份变化）
        base_temp = self.base_temp_pattern[month]

        # 年际变化趋势（模拟气候变化）
        year_trend = (year - 2010) * 0.05  # 每年升高0.05℃

        # 季节性调整
        if month in [12, 1, 2]:
            season_adj = np.random.uniform(-5, 5)  # 冬季波动大
        elif month in [6, 7, 8]:
            season_adj = np.random.uniform(-3, 3)  # 夏季波动较小
        else:
            season_adj = np.random.uniform(-4, 4)

        # 随机日波动
        daily_fluctuation = np.random.uniform(-8, 8)

        # 计算最终温度
        avg_temp = base_temp + year_trend + season_adj + daily_fluctuation

        # 高温和低温（符合日温差规律）
        if month in [6, 7, 8]:
            daily_range = np.random.uniform(6, 12)  # 夏季温差小
        else:
            daily_range = np.random.uniform(8, 15)  # 其他季节温差大

        high_temp = avg_temp + daily_range / 2
        low_temp = avg_temp - daily_range / 2

        # 降雨量
        base_rainfall = self.rainfall_pattern[month]
        rainfall = np.random.exponential(base_rainfall * 10)  # 乘以10得到mm

        # 季节性降雨调整
        if month in [6, 7, 8]:
            rainfall *= np.random.uniform(0.8, 1.5)  # 夏季降雨多
        elif month in [12, 1, 2]:
            rainfall *= np.random.uniform(0.1, 0.5)  # 冬季降雨少
        else:
            rainfall *= np.random.uniform(0.5, 1.2)

        # 日照时长（夏季长，冬季短）
        if month in [6, 7]:
            sunshine = np.random.uniform(8, 13)
        elif month in [12, 1]:
            sunshine = np.random.uniform(3, 8)
        else:
            sunshine = np.random.uniform(5, 10)

        # 湿度（夏季高，冬季低）
        if month in [7, 8]:
            humidity = np.random.uniform(70, 90)
        elif month in [1, 2]:
            humidity = np.random.uniform(40, 60)
        else:
            humidity = np.random.uniform(50, 80)

        return {
            '日期': date.strftime('%Y-%m-%d'),
            '年份': year,
            '月份': month,
            '最高温度': round(high_temp, 1),
            '最低温度': round(low_temp, 1),
            '平均温度': round(avg_temp, 1),
            '降雨量(mm)': round(max(0, rainfall), 1),  # 确保非负
            '日照时长(小时)': round(sunshine, 1),
            '湿度(%)': round(humidity, 1),
            '季节': '春' if month in [3, 4, 5] else
            '夏' if month in [6, 7, 8] else
            '秋' if month in [9, 10, 11] else '冬'
        }

    def generate_historical_weather(self, start_year=2010, end_year=2024):
        """生成多年历史天气数据"""
        print(f"🌤️ 正在生成 {start_year} 到 {end_year} 年的天气数据...")

        all_data = []
        total_days = (end_year - start_year + 1) * 365

        for year in range(start_year, end_year + 1):
            # 生成该年的所有日期
            start_date = datetime(year, 1, 1)

            # 处理闰年
            if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
                days_in_year = 366
            else:
                days_in_year = 365

            for day_offset in range(days_in_year):
                current_date = start_date + timedelta(days=day_offset)
                daily_data = self.generate_daily_weather(current_date)
                all_data.append(daily_data)

            # 显示进度
            generated_days = len([d for d in all_data if d['年份'] == year])
            print(f"  ✅ {year}年: 生成 {generated_days} 天数据")

        df = pd.DataFrame(all_data)
        print(f"\n✅ 总共生成 {len(df)} 天天气数据")
        return df

    def validate_data(self, df):
        """验证生成的数据"""
        print("\n🔍 数据验证...")

        # 检查基本统计
        print(f"数据形状: {df.shape}")
        print(f"时间范围: {df['日期'].min()} 到 {df['日期'].max()}")
        print(f"年份范围: {df['年份'].min()} 到 {df['年份'].max()}")

        # 检查缺失值
        missing = df.isnull().sum()
        if missing.sum() > 0:
            print(f"⚠️ 缺失值: {missing[missing > 0]}")
        else:
            print("✅ 无缺失值")

        # 检查温度合理性
        if '最高温度' in df.columns and '最低温度' in df.columns:
            temp_errors = df[df['最高温度'] < df['最低温度']]
            if len(temp_errors) > 0:
                print(f"⚠️ 高温低于低温的行数: {len(temp_errors)}")
            else:
                print("✅ 温度数据合理")

        return True


# 主程序
if __name__ == "__main__":
    print("=" * 60)
    print("🌤️ 亳州历史天气数据生成器")
    print("=" * 60)

    # 创建数据生成器
    generator = WeatherDataGenerator()

    # 生成数据
    weather_df = generator.generate_historical_weather(2010, 2024)

    # 验证数据
    generator.validate_data(weather_df)

    # 保存数据
    output_dir = 'data/weather'
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, '亳州历史天气数据_2010-2024.csv')
    weather_df.to_csv(output_path, index=False, encoding='utf-8-sig')

    print(f"\n💾 数据已保存到: {output_path}")
    print(f"📊 数据预览:")
    print(weather_df.head())

    # 显示统计信息
    print("\n📈 基本统计信息:")
    if '平均温度' in weather_df.columns:
        print(f"平均温度: {weather_df['平均温度'].mean():.1f}℃")
    if '降雨量(mm)' in weather_df.columns:
        print(f"总降雨量: {weather_df['降雨量(mm)'].sum():.1f}mm")
    if '日照时长(小时)' in weather_df.columns:
        print(f"平均日照: {weather_df['日照时长(小时)'].mean():.1f}小时")

    print("\n🎉 天气数据生成完成！")
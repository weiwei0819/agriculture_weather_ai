# src/analysis/data_fusion.py
import pandas as pd
import numpy as np
import warnings
import os

warnings.filterwarnings('ignore')


class AgriculturalDataFusion:
    """农业多源数据融合分析"""

    def __init__(self):
        self.weather_df = None
        self.yield_df = None
        self.price_df = None
        self.fused_df = None

    def load_all_data(self):
        """加载所有数据"""
        try:
            # 天气数据
            weather_path = 'data/weather/亳州历史天气数据_2010-2024.csv'
            if os.path.exists(weather_path):
                self.weather_df = pd.read_csv(weather_path)
                print(f"✅ 加载天气数据: {len(self.weather_df)} 条")
            else:
                print("⚠️ 天气数据文件不存在")
                return False

            # 产量数据
            yield_path = 'data/yield/亳州历年农作物产量.csv'
            if os.path.exists(yield_path):
                self.yield_df = pd.read_csv(yield_path)
                print(f"✅ 加载产量数据: {len(self.yield_df)} 条")
            else:
                print("⚠️ 产量数据文件不存在")
                return False

            # 价格数据（可选）
            price_path = 'data/market/农产品市场价格.csv'
            if os.path.exists(price_path):
                self.price_df = pd.read_csv(price_path)
                print(f"✅ 加载价格数据: {len(self.price_df)} 条")
            else:
                print("⚠️ 价格数据文件不存在（可选）")

            return True

        except Exception as e:
            print(f"❌ 数据加载失败: {e}")
            return False

    def preprocess_weather_data(self):
        """预处理天气数据"""
        if self.weather_df is None:
            print("请先加载天气数据")
            return

        # 确保日期格式
        if '日期' in self.weather_df.columns:
            self.weather_df['日期'] = pd.to_datetime(self.weather_df['日期'])
            self.weather_df['年份'] = self.weather_df['日期'].dt.year
            self.weather_df['月份'] = self.weather_df['日期'].dt.month
            self.weather_df['季节'] = self.weather_df['月份'].apply(
                lambda x: '春' if x in [3, 4, 5] else
                '夏' if x in [6, 7, 8] else
                '秋' if x in [9, 10, 11] else '冬'
            )

    def create_annual_features(self):
        """创建年度特征数据集"""
        if self.weather_df is None:
            print("请先加载并预处理天气数据")
            return None

        # 按年聚合天气特征
        annual_features = []

        for year in sorted(self.weather_df['年份'].unique()):
            year_data = self.weather_df[self.weather_df['年份'] == year]

            features = {
                '年份': year,
                # 温度特征
                '年平均温度': year_data['平均温度'].mean() if '平均温度' in year_data.columns else np.nan,
                '年最高温度': year_data['最高温度'].max() if '最高温度' in year_data.columns else np.nan,
                '年最低温度': year_data['最低温度'].min() if '最低温度' in year_data.columns else np.nan,
                '高温天数(>30℃)': (year_data['最高温度'] > 30).sum() if '最高温度' in year_data.columns else np.nan,
                '霜冻天数(<0℃)': (year_data['最低温度'] < 0).sum() if '最低温度' in year_data.columns else np.nan,
                # 降水特征
                '年总降雨量': year_data['降雨量(mm)'].sum() if '降雨量(mm)' in year_data.columns else np.nan,
                '雨季降雨量': year_data[year_data['月份'].isin([6, 7, 8])][
                    '降雨量(mm)'].sum() if '降雨量(mm)' in year_data.columns else np.nan,
                # 其他气象特征
                '年日照时数': year_data['日照时长(小时)'].sum() if '日照时长(小时)' in year_data.columns else np.nan,
                '平均湿度': year_data['湿度(%)'].mean() if '湿度(%)' in year_data.columns else np.nan
            }

            # 小麦生长季特征（10月-次年5月）
            wheat_season = year_data[year_data['月份'].isin([10, 11, 12, 1, 2, 3, 4, 5])]
            if not wheat_season.empty:
                features.update({
                    '小麦生长季平均温度': wheat_season[
                        '平均温度'].mean() if '平均温度' in wheat_season.columns else np.nan,
                    '小麦生长季降雨量': wheat_season[
                        '降雨量(mm)'].sum() if '降雨量(mm)' in wheat_season.columns else np.nan,
                    '小麦生长季有效积温': wheat_season[wheat_season['平均温度'] >= 10][
                        '平均温度'].sum() if '平均温度' in wheat_season.columns else np.nan
                })

            # 玉米生长季特征（6月-9月）
            corn_season = year_data[year_data['月份'].isin([6, 7, 8, 9])]
            if not corn_season.empty:
                features.update({
                    '玉米生长季平均温度': corn_season[
                        '平均温度'].mean() if '平均温度' in corn_season.columns else np.nan,
                    '玉米生长季降雨量': corn_season[
                        '降雨量(mm)'].sum() if '降雨量(mm)' in corn_season.columns else np.nan,
                    '玉米生长季有效积温': corn_season[corn_season['平均温度'] >= 10][
                        '平均温度'].sum() if '平均温度' in corn_season.columns else np.nan
                })

            annual_features.append(features)

        annual_df = pd.DataFrame(annual_features)

        # 合并产量数据
        if self.yield_df is not None:
            # 确保年份列名称一致
            if '年份' in self.yield_df.columns:
                annual_df = pd.merge(annual_df, self.yield_df, on='年份', how='left')
            else:
                print("⚠️ 产量数据中没有'年份'列")

        self.fused_df = annual_df
        return annual_df

    def analyze_yield_weather_correlation(self):
        """分析产量与气象因素的相关性"""
        if self.fused_df is None:
            print("请先创建融合数据")
            return {}

        # 只选择数值列
        numeric_cols = self.fused_df.select_dtypes(include=[np.number]).columns

        if len(numeric_cols) == 0:
            print("没有数值列可以计算相关性")
            return {}

        # 计算相关系数矩阵
        correlation_matrix = self.fused_df[numeric_cols].corr()

        # 提取产量相关的相关性
        yield_cols = [col for col in self.fused_df.columns if '产量' in col]

        yield_correlation = {}
        for yield_col in yield_cols:
            if yield_col in correlation_matrix.columns:
                corr_series = correlation_matrix[yield_col].sort_values(ascending=False)
                # 排除自己，取前10个相关特征
                relevant_features = corr_series[corr_series.index != yield_col][:10]
                yield_correlation[yield_col] = relevant_features

        return yield_correlation

    def detect_extreme_events(self, threshold=2):
        """检测极端气候事件"""
        if self.fused_df is None:
            print("请先创建融合数据")
            return pd.DataFrame()

        extreme_events = []

        for idx, row in self.fused_df.iterrows():
            year = row['年份']
            events = []

            # 检查数值是否有效
            for feature in ['高温天数(>30℃)', '年总降雨量', '年最低温度']:
                if feature not in row or pd.isna(row[feature]):
                    continue

            # 高温事件
            if '高温天数(>30℃)' in self.fused_df.columns:
                high_temp_mean = self.fused_df['高温天数(>30℃)'].mean()
                high_temp_std = self.fused_df['高温天数(>30℃)'].std()
                if not pd.isna(high_temp_mean) and not pd.isna(high_temp_std) and not pd.isna(row['高温天数(>30℃)']):
                    if row['高温天数(>30℃)'] > high_temp_mean + threshold * high_temp_std:
                        events.append(f"高温热害 ({row['高温天数(>30℃)']:.0f}天)")

            # 干旱事件
            if '年总降雨量' in self.fused_df.columns:
                rainfall_mean = self.fused_df['年总降雨量'].mean()
                rainfall_std = self.fused_df['年总降雨量'].std()
                if not pd.isna(rainfall_mean) and not pd.isna(rainfall_std) and not pd.isna(row['年总降雨量']):
                    if row['年总降雨量'] < rainfall_mean - threshold * rainfall_std:
                        events.append(f"干旱 ({row['年总降雨量']:.1f}mm)")

            # 多雨事件
            if '年总降雨量' in self.fused_df.columns:
                if not pd.isna(rainfall_mean) and not pd.isna(rainfall_std) and not pd.isna(row['年总降雨量']):
                    if row['年总降雨量'] > rainfall_mean + threshold * rainfall_std:
                        events.append(f"洪涝 ({row['年总降雨量']:.1f}mm)")

            # 低温事件
            if '年最低温度' in self.fused_df.columns:
                low_temp_mean = self.fused_df['年最低温度'].mean()
                low_temp_std = self.fused_df['年最低温度'].std()
                if not pd.isna(low_temp_mean) and not pd.isna(low_temp_std) and not pd.isna(row['年最低温度']):
                    if row['年最低温度'] < low_temp_mean - threshold * low_temp_std:
                        events.append(f"低温冻害 ({row['年最低温度']:.1f}℃)")

            if events:
                extreme_events.append({
                    '年份': year,
                    '极端事件': '; '.join(events),
                    '事件数量': len(events)
                })

        return pd.DataFrame(extreme_events)

    def save_results(self):
        """保存分析结果"""
        if self.fused_df is not None:
            # 确保reports目录存在
            os.makedirs('reports', exist_ok=True)

            # 保存融合数据
            output_path = 'reports/融合数据分析结果.csv'
            self.fused_df.to_csv(output_path, index=False, encoding='utf-8-sig')
            print(f"✅ 融合数据已保存到: {output_path}")

            # 分析相关性
            correlations = self.analyze_yield_weather_correlation()
            if correlations:
                print("\n📊 产量-气象相关性分析：")
                for crop, corr in correlations.items():
                    print(f"\n{crop}:")
                    for feature, value in corr.items():
                        print(f"  {feature}: {value:.3f}")

            # 检测极端事件
            extremes = self.detect_extreme_events()
            if not extremes.empty:
                extremes_path = 'reports/极端气候事件.csv'
                extremes.to_csv(extremes_path, index=False, encoding='utf-8-sig')
                print(f"\n⚠️ 极端气候事件已保存到: {extremes_path}")
                print(extremes)

            return True
        else:
            print("❌ 没有融合数据可以保存")
            return False


# 使用示例
if __name__ == "__main__":
    print("=" * 60)
    print("🌾 农业数据融合分析系统")
    print("=" * 60)

    fusion = AgriculturalDataFusion()

    # 加载数据
    print("\n📥 加载数据...")
    if not fusion.load_all_data():
        print("❌ 数据加载失败，请检查数据文件")
        exit(1)

    # 预处理
    print("\n🔄 预处理数据...")
    fusion.preprocess_weather_data()

    # 创建融合特征
    print("\n🔗 创建融合特征...")
    fused_data = fusion.create_annual_features()

    if fused_data is not None:
        print(f"✅ 创建融合数据: {len(fused_data)} 行 × {len(fused_data.columns)} 列")
        print("\n📋 数据列:")
        for i, col in enumerate(fused_data.columns, 1):
            print(f"  {i:2d}. {col}")

        # 保存结果
        print("\n💾 保存分析结果...")
        fusion.save_results()

        print("\n🎉 数据融合分析完成！")
    else:
        print("❌ 融合数据创建失败")
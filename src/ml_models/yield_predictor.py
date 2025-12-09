# src/ml_models/yield_predictor.py
import pandas as pd
import numpy as np
import warnings
import os
import joblib

warnings.filterwarnings('ignore')


class SimpleYieldPredictor:
    """简化的产量预测模型"""

    def __init__(self):
        self.models = {}
        self.feature_importance = {}

    def load_data(self):
        """加载数据"""
        data_path = 'reports/融合数据分析结果.csv'
        if os.path.exists(data_path):
            self.data = pd.read_csv(data_path)
            print(f"✅ 加载数据: {len(self.data)} 行")
            return True
        else:
            print(f"❌ 数据文件不存在: {data_path}")
            return False

    def prepare_features(self, crop='小麦'):
        """准备特征数据"""
        if not hasattr(self, 'data') or self.data is None:
            print("请先加载数据")
            return None, None

        # 特征选择
        feature_columns = [
            '年平均温度', '年最高温度', '年最低温度',
            '高温天数(>30℃)', '霜冻天数(<0℃)',
            '年总降雨量', '雨季降雨量',
            '年日照时数', '平均湿度'
        ]

        # 根据作物选择目标列
        if crop == '小麦':
            target_column = '小麦产量(万吨)'
            # 添加小麦相关特征
            feature_columns.extend(['小麦生长季平均温度', '小麦生长季降雨量', '小麦生长季有效积温'])
        elif crop == '玉米':
            target_column = '玉米产量(万吨)'
            # 添加玉米相关特征
            feature_columns.extend(['玉米生长季平均温度', '玉米生长季降雨量', '玉米生长季有效积温'])
        elif crop == '大豆':
            target_column = '大豆产量(万吨)'
        else:
            target_column = '粮食总产量(万吨)'

        # 只选择存在的列
        available_features = [col for col in feature_columns if col in self.data.columns]

        if target_column not in self.data.columns:
            print(f"❌ 目标列不存在: {target_column}")
            return None, None

        # 创建特征矩阵和目标向量
        X = self.data[available_features].copy()
        y = self.data[target_column].copy()

        # 处理缺失值
        X = X.fillna(X.mean())

        print(f"✅ 准备特征: {len(available_features)} 个特征")
        print(f"目标变量: {target_column}")

        return X, y, available_features, target_column

    def train_simple_models(self, crop='小麦'):
        """训练简单预测模型"""
        print(f"\n🤖 训练{crop}产量预测模型...")

        X, y, features, target = self.prepare_features(crop)

        if X is None or y is None:
            print("❌ 特征准备失败")
            return

        # 分割数据（简单的时间序列分割）
        split_idx = int(len(X) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        print(f"训练集: {len(X_train)} 个样本")
        print(f"测试集: {len(X_test)} 个样本")

        # 训练多个简单模型
        from sklearn.linear_model import LinearRegression, Ridge
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

        models = {
            '线性回归': LinearRegression(),
            '岭回归': Ridge(alpha=1.0),
            '随机森林': RandomForestRegressor(n_estimators=100, random_state=42)
        }

        results = {}

        for name, model in models.items():
            print(f"  训练 {name}...")

            # 训练模型
            model.fit(X_train, y_train)

            # 预测
            y_pred_train = model.predict(X_train)
            y_pred_test = model.predict(X_test)

            # 评估
            train_mae = mean_absolute_error(y_train, y_pred_train)
            test_mae = mean_absolute_error(y_test, y_pred_test)
            train_r2 = r2_score(y_train, y_pred_train)
            test_r2 = r2_score(y_test, y_pred_test)
            train_rmse = np.sqrt(mean_squared_error(y_train, y_pred_train))
            test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))

            # 特征重要性（如果模型支持）
            feature_imp = None
            if hasattr(model, 'feature_importances_'):
                importances = model.feature_importances_
                feature_imp = pd.DataFrame({
                    '特征': features,
                    '重要性': importances
                }).sort_values('重要性', ascending=False)

            results[name] = {
                '模型': model,
                '训练集MAE': train_mae,
                '测试集MAE': test_mae,
                '训练集R2': train_r2,
                '测试集R2': test_r2,
                '训练集RMSE': train_rmse,
                '测试集RMSE': test_rmse,
                '特征重要性': feature_imp
            }

            print(f"    R² = {test_r2:.3f}, MAE = {test_mae:.2f}")

        self.models[crop] = results

        # 保存最佳模型
        best_model_name = max(results.items(), key=lambda x: x[1]['测试集R2'])[0]
        best_model = results[best_model_name]['模型']

        model_dir = 'models'
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, f'{crop}_yield_predictor.pkl')
        joblib.dump(best_model, model_path)

        print(f"💾 最佳模型已保存: {model_path}")

        return results

    def predict_yield(self, crop='小麦', weather_params=None):
        """预测产量"""
        if crop not in self.models:
            print(f"❌ 未找到{crop}的模型，请先训练")
            return None

        if weather_params is None:
            # 使用默认参数
            weather_params = {
                '年平均温度': 15.0,
                '年总降雨量': 600.0,
                '高温天数(>30℃)': 20,
                '霜冻天数(<0℃)': 10,
                '年日照时数': 2000.0,
                '平均湿度': 60.0
            }

        # 获取特征顺序
        X, _, features, _ = self.prepare_features(crop)
        if X is None:
            return None

        # 创建输入向量
        input_vector = []
        for feature in features:
            if feature in weather_params:
                input_vector.append(weather_params[feature])
            else:
                # 使用平均值
                if feature in self.data.columns:
                    input_vector.append(self.data[feature].mean())
                else:
                    input_vector.append(0)

        # 转换为数组
        X_input = np.array([input_vector])

        # 使用最佳模型预测
        results = self.models[crop]
        best_model_name = max(results.items(), key=lambda x: x[1]['测试集R2'])[0]
        best_model = results[best_model_name]['模型']

        prediction = best_model.predict(X_input)[0]

        # 计算置信区间（简单版本）
        test_r2 = results[best_model_name]['测试集R2']
        test_rmse = results[best_model_name]['测试集RMSE']

        if test_r2 > 0.7:  # 模型拟合较好
            confidence = 0.1  # 10%波动
        elif test_r2 > 0.5:
            confidence = 0.15  # 15%波动
        else:
            confidence = 0.2  # 20%波动

        lower_bound = prediction * (1 - confidence)
        upper_bound = prediction * (1 + confidence)

        return {
            '预测产量': round(prediction, 1),
            '置信区间': (round(lower_bound, 1), round(upper_bound, 1)),
            '使用模型': best_model_name,
            '模型R²': round(test_r2, 3),
            '特征重要性': results[best_model_name]['特征重要性']
        }

    def analyze_feature_importance(self, crop='小麦'):
        """分析特征重要性"""
        if crop not in self.models:
            print(f"❌ 未找到{crop}的模型")
            return None

        importance_results = {}
        results = self.models[crop]

        for name, result in results.items():
            if result['特征重要性'] is not None:
                importance_results[name] = result['特征重要性']

        return importance_results


# 主程序
if __name__ == "__main__":
    print("=" * 60)
    print("🌾 农作物产量预测模型")
    print("=" * 60)

    # 创建预测器
    predictor = SimpleYieldPredictor()

    # 加载数据
    if not predictor.load_data():
        print("❌ 数据加载失败，退出")
        exit(1)

    # 训练模型
    crops = ['小麦', '玉米', '大豆']

    for crop in crops:
        print(f"\n{'=' * 40}")
        print(f"训练 {crop} 模型")
        print('=' * 40)

        results = predictor.train_simple_models(crop)

        if results:
            # 显示最佳模型结果
            best_model_name = max(results.items(), key=lambda x: x[1]['测试集R2'])[0]
            best_result = results[best_model_name]

            print(f"\n🎯 最佳模型: {best_model_name}")
            print(f"  测试集 R²: {best_result['测试集R2']:.3f}")
            print(f"  测试集 MAE: {best_result['测试集MAE']:.2f}")
            print(f"  测试集 RMSE: {best_result['测试集RMSE']:.2f}")

            # 显示特征重要性
            if best_result['特征重要性'] is not None:
                print(f"\n📊 特征重要性:")
                print(best_result['特征重要性'].head(5).to_string())

    print("\n🎉 模型训练完成！")

    # 示例预测
    print("\n🔮 示例预测:")
    test_params = {
        '年平均温度': 16.5,
        '年总降雨量': 650.0,
        '高温天数(>30℃)': 25,
        '霜冻天数(<0℃)': 8,
        '年日照时数': 2100.0,
        '平均湿度': 65.0
    }

    for crop in crops[:1]:  # 只预测小麦
        prediction = predictor.predict_yield(crop, test_params)
        if prediction:
            print(f"\n{crop}产量预测:")
            print(f"  预测产量: {prediction['预测产量']} 万吨")
            print(f"  置信区间: {prediction['置信区间'][0]} - {prediction['置信区间'][1]} 万吨")
            print(f"  使用模型: {prediction['使用模型']}")
            print(f"  模型R²: {prediction['模型R²']}")
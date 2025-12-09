# run.py - 亳州农业气象智能分析系统 | 修复 scikit-learn 安装后仍识别不到的问题
import os
import sys
import subprocess
import importlib
import importlib.util   # 用于清理缓存


# --------------------------------------------------
# 通用函数：清缓存 + 重新导入判断
# --------------------------------------------------
def is_pkg_available(import_name: str) -> bool:
    """清理 import 缓存后再尝试导入，返回是否成功"""
    importlib.invalidate_caches()
    try:
        importlib.import_module(import_name)
        return True
    except ImportError:
        return False


# --------------------------------------------------
# 1. 检查并安装依赖
# --------------------------------------------------
def check_dependencies():
    print("🔍 检查依赖...")

    # （导入名, pip 名）
    required_packages = [
        ('streamlit', 'streamlit'),
        ('pandas', 'pandas'),
        ('numpy', 'numpy'),
        ('plotly', 'plotly'),
        ('matplotlib', 'matplotlib'),
        ('sklearn', 'scikit-learn'),   # 关键映射
        ('requests', 'requests'),
        ('joblib', 'joblib')
    ]

    missing = []
    for import_name, pip_name in required_packages:
        if is_pkg_available(import_name):
            mod = importlib.import_module(import_name)
            ver = getattr(mod, '__version__', 'unknown')
            print(f"✅ {import_name} v{ver} 已安装")
        else:
            missing.append(pip_name)
            print(f"❌ {import_name} 未安装")

    return missing


# --------------------------------------------------
# 2. 安装缺失依赖
# --------------------------------------------------
def install_dependencies(packages):
    if not packages:
        return True

    print(f"\n📦 安装 {len(packages)} 个依赖包...")
    mirror = "https://pypi.tuna.tsinghua.edu.cn/simple"
    ok = True

    for pkg in packages:
        print(f"正在安装 {pkg} ...")
        cmd = [sys.executable, "-m", "pip", "install", pkg, "-i", mirror]
        rc = subprocess.run(cmd, capture_output=True, text=True).returncode
        if rc == 0:
            print(f"✅ {pkg} 安装成功")
            # 关键：立即清缓存，保证后面能 import 到
            importlib.invalidate_caches()
        else:
            print(f"❌ {pkg} 安装失败")
            ok = False
    return ok


# --------------------------------------------------
# 其余函数与原版完全一致
# --------------------------------------------------
def check_project_structure():
    print("\n📁 检查项目结构...")
    required_dirs = [
        'dashboards',
        'data/weather',
        'data/yield',
        'data/market',
        'models',
        'reports',
        'src/analysis',
        'src/data_collection',
        'src/ml_models'
    ]
    for d in required_dirs:
        os.makedirs(d, exist_ok=True)
        print(f"✅ 目录存在: {d}")


def generate_sample_data():
    print("\n📊 生成示例数据...")
    scripts = [
        ('天气数据', 'src/data_collection/weather_extended.py'),
        ('产量数据', 'src/data_collection/yield_crawler.py'),
        ('数据融合', 'src/analysis/data_fusion.py')
    ]
    for name, path in scripts:
        if not os.path.exists(path):
            print(f"⚠️ {path} 不存在，跳过")
            continue
        print(f"正在生成 {name} ...")
        try:
            with open(path, 'r', encoding='utf-8') as f:
                code = f.read()
            exec(code, {'__name__': '__main__'})
            print(f"✅ {name} 生成完成")
        except Exception as e:
            print(f"⚠️ {name} 生成时出现警告: {e}")


def run_dashboard():
    print("\n" + "=" * 50)
    print("🚀 启动亳州农业气象智能分析系统")
    print("=" * 50)
    print("🌐 系统将在浏览器中自动打开")
    print("📊 访问地址: http://localhost:8501")
    print("🛑 停止方法: 按 Ctrl+C 或关闭终端")
    print("=" * 50)

    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            "dashboards/app.py",
            "--server.port", "8501"
        ])
    except KeyboardInterrupt:
        print("\n👋 系统已停止运行")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        print("请尝试手动运行: streamlit run dashboards/app.py")


def main():
    print("=" * 60)
    print("🌾 亳州农业气象智能分析系统 - 一键启动脚本")
    print("=" * 60)

    check_project_structure()

    missing = check_dependencies()
    if missing:
        print(f"\n⚠️ 缺少 {len(missing)} 个依赖包: {missing}")
        if input("是否自动安装？(y/n): ").strip().lower() == 'y':
            if install_dependencies(missing):
                print("✅ 所有依赖安装完成")
                # 再次检查，确保都能识别到
                still_missing = check_dependencies()
                if still_missing:
                    print(f"❌ 仍有未安装的包: {still_missing}")
                    print("请手动安装: pip install", " ".join(still_missing))
                    return
            else:
                print("❌ 部分依赖安装失败")
                print("请手动安装: pip install", " ".join(missing))
                return
        else:
            print("❌ 用户选择不安装依赖")
            print("请手动安装: pip install", " ".join(missing))
            return

    print("\n✅ 所有依赖检查通过")

    # 数据文件检测与生成
    print("\n📊 数据准备")
    data_files = [
        'data/weather/亳州历史天气数据_2010-2024.csv',
        'data/yield/亳州历年农作物产量.csv',
        'reports/融合数据分析结果.csv'
    ]
    exist_flags = [os.path.exists(f) for f in data_files]
    if not all(exist_flags):
        if input("检测到缺少数据文件，是否生成示例数据？(y/n): ").strip().lower() == 'y':
            generate_sample_data()
        else:
            print("⚠️ 跳过数据生成")
            if not any(exist_flags[:2]):
                print("❌ 没有数据文件，系统可能无法正常运行")
                return
    else:
        print("✅ 数据文件已存在")

    # 启动 Streamlit
    run_dashboard()


if __name__ == "__main__":
    main()
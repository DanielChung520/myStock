import tensorflow as tf
from tensorflow.keras.models import load_model
import io
import contextlib
from tensorflow.keras.utils import plot_model
import json
import base64
import os



def get_model_summary(model_path: str) -> str:
    """
    載入模型並回傳模型結構 summary 字串
    """

    try:
        model = load_model(model_id)
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            model.summary()
        summary_str = stream.getvalue()
        return summary_str
    except Exception as e:
        return f"模型加載失敗: {str(e)}"

def print_model_details(model_path: str):
    """
    加載並打印模型的結構、權重和配置信息

    Args:
        model_path: 模型文件的路徑
    """
    try:
        # 加載模型
        model = load_model(model_path)
        print("模型加載成功！")

        # 打印模型結構
        print("\n模型結構:")
        model.summary()

        # 打印每層的權重和偏置
        print("\n模型權重:")
        for layer in model.layers:
            print(f"層名稱: {layer.name}")
            weights = layer.get_weights()
            if weights:
                print(f"權重形狀: {weights[0].shape}")
                print(f"偏置形狀: {weights[1].shape}")
            else:
                print("該層無權重（如激活層）")

        # 打印模型配置
        print("\n模型配置:")
        print(f"優化器: {model.optimizer}")
        print(f"損失函數: {model.loss}")

        # 可視化模型結構
        plot_model(model, to_file='model_structure.png', show_shapes=True, show_layer_names=True)
        print("\n模型結構圖已保存為 'model_structure.png'")

    except Exception as e:
        print(f"加載或打印模型時發生錯誤: {str(e)}")

def save_model_plot(model_path: str, output_path: str):
    model = load_model(model_path, compile=False)
    plot_model(model, to_file=output_path, show_shapes=True, show_layer_names=True)

def get_model_full_info(model_path: str, config_path: str, structure_img_path: str = "model_structure.png") -> dict:
    result = {}
    try:
        # 載入模型（不編譯）
        model = load_model(model_path, compile=False)
        # 1. summary
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            model.summary()
        result['summary'] = stream.getvalue()

        # 2. 權重資訊
        weights_info = []
        for layer in model.layers:
            w = layer.get_weights()
            if w:
                weights_info.append({
                    "layer": layer.name,
                    "weight_shape": [list(arr.shape) for arr in w],
                    "weight_mean": [float(arr.mean()) for arr in w],
                    "weight_std": [float(arr.std()) for arr in w]
                })
        result['weights'] = weights_info

        # 3. 配置
        if os.path.exists(config_path):
            with open(config_path, "r", encoding="utf-8") as f:
                result['config'] = json.load(f)
        else:
            result['config'] = None

        # 4. 結構圖
        plot_model(model, to_file=structure_img_path, show_shapes=True, show_layer_names=True)
        with open(structure_img_path, "rb") as imgf:
            img_base64 = base64.b64encode(imgf.read()).decode()
        result['structure_image'] = "data:image/png;base64," + img_base64

    except Exception as e:
        result['error'] = f"模型解析失敗: {str(e)}"
    return result

if __name__ == "__main__":
    # 假設你有一個 evaluation 檔案名稱
    eval_filename = "evaluation_20250506:1554.167e25e6e461.csv"
    
    # 先取得模型路徑
    model_path = get_model_path_from_eval_file(eval_filename)
    if model_path and os.path.exists(model_path):
        print_model_details(model_path)
    else:
        print(f"找不到模型檔案: {model_path}")
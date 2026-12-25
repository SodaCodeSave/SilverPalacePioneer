import json
from pathlib import Path

import numpy as np
from PIL import Image

from maa.agent.agent_server import AgentServer
from maa.custom_recognition import CustomRecognition
from maa.context import Context

_FPROMPT_TEMPLATE_PATH = Path(__file__).resolve().parent / "f_keycap.png"
_fprompt_cache: dict[str, object] = {}

# 匹配窗口的最小灰度标准差，低于该值视为低纹理区域，不参与归一化相关
_MIN_WINDOW_VAR = 16.0


def _next_fast_len(n: int) -> int:
    """返回不小于 n 的最小 2/3/5 光滑数，用于加速 FFT。"""
    if n <= 1:
        return 1
    best = 1 << (n - 1).bit_length()
    p5 = 1
    while p5 < best:
        p35 = p5
        while p35 < best:
            p = p35
            while p < n:
                p *= 2
            if p < best:
                best = p
            p35 *= 3
        p5 *= 5
    return best


def _load_fprompt_template() -> tuple[np.ndarray, float]:
    """加载 F 键帽模板（半分辨率），返回灰度模板与模板能量。"""
    if "tpl" not in _fprompt_cache:
        im = Image.open(_FPROMPT_TEMPLATE_PATH).convert("L")
        w, h = im.size
        im = im.resize(
            (max(4, w // 2), max(4, h // 2)), Image.LANCZOS
        )
        t = np.asarray(im, dtype=np.float32)
        t = t - float(t.mean())
        _fprompt_cache["tpl"] = t
        _fprompt_cache["tpl_energy"] = float(np.sum(t * t))
    return _fprompt_cache["tpl"], _fprompt_cache["tpl_energy"]


def _get_fprompt_fft(grid: tuple[int, int]) -> np.ndarray:
    """获取模板在指定 FFT 网格上的频域表示（带缓存）。"""
    key = ("fft", grid)
    if key not in _fprompt_cache:
        tpl = _fprompt_cache["tpl"]
        th, tw = tpl.shape
        pad = np.zeros(grid, dtype=np.float32)
        pad[:th, :tw] = tpl[::-1, ::-1]
        _fprompt_cache[key] = np.fft.rfft2(pad)
    return _fprompt_cache[key]


def _search_f_keycap(gray: np.ndarray, threshold: float) -> tuple[float, tuple[int, int, int, int] | None]:
    """在半分辨率灰度图上寻找 F 键帽，返回最高得分与识别框。"""
    tpl, tpl_energy = _load_fprompt_template()
    th, tw = tpl.shape

    small_img = Image.fromarray(np.clip(gray, 0, 255).astype(np.uint8), mode="L")
    small_img = small_img.resize(
        (max(1, small_img.width // 2), max(1, small_img.height // 2)),
        Image.LANCZOS,
    )
    small = np.asarray(small_img, dtype=np.float32)
    h, w = small.shape
    if th > h or tw > w:
        return 0.0, None

    grid = (_next_fast_len(h + th - 1), _next_fast_len(w + tw - 1))
    pad = np.zeros(grid, dtype=np.float64)
    pad[:h, :w] = small
    corr = np.fft.irfft2(
        np.fft.rfft2(pad) * _get_fprompt_fft(grid), s=grid
    )
    corr = corr[th - 1 : h, tw - 1 : w]

    g64 = small.astype(np.float64)
    ii = np.zeros((h + 1, w + 1), dtype=np.float64)
    ii[1:, 1:] = g64.cumsum(axis=0).cumsum(axis=1)
    ii2 = np.zeros((h + 1, w + 1), dtype=np.float64)
    ii2[1:, 1:] = (g64 * g64).cumsum(axis=0).cumsum(axis=1)

    n = th * tw
    sum_i = (
        ii[th : h + 1, tw : w + 1]
        - ii[: h - th + 1, tw : w + 1]
        - ii[th : h + 1, : w - tw + 1]
        + ii[: h - th + 1, : w - tw + 1]
    )
    sum_i2 = (
        ii2[th : h + 1, tw : w + 1]
        - ii2[: h - th + 1, tw : w + 1]
        - ii2[th : h + 1, : w - tw + 1]
        + ii2[: h - th + 1, : w - tw + 1]
    )
    var = np.maximum(sum_i2 - sum_i * sum_i / n, 0.0)
    denom = np.sqrt(var * tpl_energy)
    # 低纹理区域（纯色、暗部、渐变）相关系数不可靠，直接排除
    valid = (var >= _MIN_WINDOW_VAR * n) & (tpl_energy > 1e-6)
    score_map = np.where(
        valid, np.clip(corr / np.where(valid, denom, 1.0), -1.0, 1.0), -1.0
    )

    idx = np.unravel_index(int(np.argmax(score_map)), score_map.shape)
    score = float(score_map[idx])
    if score < threshold:
        return score, None
    return score, (int(idx[1]) * 2, int(idx[0]) * 2, tw * 2, th * 2)


@AgentServer.custom_recognition("f_prompt")
class FPromptRecognition(CustomRecognition):
    """识别画面中的 F 键帽交互提示（如“F 钩索”“F 交互”等）。"""

    def analyze(
        self,
        context: Context,
        argv: CustomRecognition.AnalyzeArg,
    ) -> CustomRecognition.AnalyzeResult:
        param = json.loads(argv.custom_recognition_param or "{}") or {}
        threshold = float(param.get("threshold", 0.75))

        image = np.asarray(argv.image)
        gray = (
            image.mean(axis=2).astype(np.float32)
            if image.ndim == 3
            else image.astype(np.float32)
        )

        rx, ry, rw, rh = 0, 0, 0, 0
        if argv.roi is not None:
            rx, ry, rw, rh = (
                int(argv.roi.x),
                int(argv.roi.y),
                int(argv.roi.w),
                int(argv.roi.h),
            )
        if rw > 0 and rh > 0:
            rx = max(0, rx)
            ry = max(0, ry)
            sub = gray[ry : ry + rh, rx : rx + rw]
        else:
            rx = ry = 0
            sub = gray

        score, box = _search_f_keycap(sub, threshold)
        if box is None:
            return CustomRecognition.AnalyzeResult(
                box=None, detail={"score": score}
            )

        bx, by, bw, bh = box
        return CustomRecognition.AnalyzeResult(
            box=(rx + bx, ry + by, bw, bh),
            detail={"score": score},
        )


_CUE_ICONS: dict[str, tuple[Path, dict[str, object]]] = {
    "huajie": (Path(__file__).resolve().parent / "huajie_icon.png", {}),
    "combat": (Path(__file__).resolve().parent / "combat_e_icon.png", {}),
    "qte": (Path(__file__).resolve().parent / "qte_f.png", {}),
}


def _load_icon_template(name: str) -> tuple[np.ndarray, float]:
    """加载指定提示图标模板，返回灰度模板与模板能量。"""
    path, cache = _CUE_ICONS[name]
    if "tpl" not in cache:
        t = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
        t = t - float(t.mean())
        cache["tpl"] = t
        cache["energy"] = float(np.sum(t * t))
    return cache["tpl"], cache["energy"]


def _get_icon_fft(name: str, grid: tuple[int, int]) -> np.ndarray:
    """获取指定图标模板在指定 FFT 网格上的频域表示（带缓存）。"""
    _, cache = _CUE_ICONS[name]
    key = ("fft", grid)
    if key not in cache:
        tpl = cache["tpl"]
        th, tw = tpl.shape
        pad = np.zeros(grid, dtype=np.float32)
        pad[:th, :tw] = tpl[::-1, ::-1]
        cache[key] = np.fft.rfft2(pad)
    return cache[key]


def _search_icon(
    name: str, gray: np.ndarray, threshold: float
) -> tuple[float, tuple[int, int, int, int] | None]:
    """在全分辨率灰度图上寻找指定图标，返回最高得分与识别框。"""
    tpl, tpl_energy = _load_icon_template(name)
    th, tw = tpl.shape
    h, w = gray.shape
    if th > h or tw > w:
        return 0.0, None

    grid = (_next_fast_len(h + th - 1), _next_fast_len(w + tw - 1))
    pad = np.zeros(grid, dtype=np.float64)
    pad[:h, :w] = gray
    corr = np.fft.irfft2(
        np.fft.rfft2(pad) * _get_icon_fft(name, grid), s=grid
    )
    corr = corr[th - 1 : h, tw - 1 : w]

    g64 = gray.astype(np.float64)
    ii = np.zeros((h + 1, w + 1), dtype=np.float64)
    ii[1:, 1:] = g64.cumsum(axis=0).cumsum(axis=1)
    ii2 = np.zeros((h + 1, w + 1), dtype=np.float64)
    ii2[1:, 1:] = (g64 * g64).cumsum(axis=0).cumsum(axis=1)

    n = th * tw
    sum_i = (
        ii[th : h + 1, tw : w + 1]
        - ii[: h - th + 1, tw : w + 1]
        - ii[th : h + 1, : w - tw + 1]
        + ii[: h - th + 1, : w - tw + 1]
    )
    sum_i2 = (
        ii2[th : h + 1, tw : w + 1]
        - ii2[: h - th + 1, tw : w + 1]
        - ii2[th : h + 1, : w - tw + 1]
        + ii2[: h - th + 1, : w - tw + 1]
    )
    var = np.maximum(sum_i2 - sum_i * sum_i / n, 0.0)
    denom = np.sqrt(var * tpl_energy)
    # 低纹理区域（纯色、暗部、渐变）相关系数不可靠，直接排除
    valid = (var >= _MIN_WINDOW_VAR * n) & (tpl_energy > 1e-6)
    score_map = np.where(
        valid, np.clip(corr / np.where(valid, denom, 1.0), -1.0, 1.0), -1.0
    )

    idx = np.unravel_index(int(np.argmax(score_map)), score_map.shape)
    score = float(score_map[idx])
    if score < threshold:
        return score, None
    return score, (int(idx[1]), int(idx[0]), tw, th)


def _gray_and_roi(
    image: np.ndarray, roi: object
) -> tuple[np.ndarray, int, int]:
    """把输入图像转为灰度并裁剪 ROI，返回子图与 ROI 左上角坐标。"""
    gray = (
        image.mean(axis=2).astype(np.float32)
        if image.ndim == 3
        else image.astype(np.float32)
    )
    rx, ry, rw, rh = 0, 0, 0, 0
    if roi is not None:
        rx, ry, rw, rh = (
            int(roi.x),
            int(roi.y),
            int(roi.w),
            int(roi.h),
        )
    if rw > 0 and rh > 0:
        rx = max(0, rx)
        ry = max(0, ry)
        return gray[ry : ry + rh, rx : rx + rw], rx, ry
    return gray, 0, 0


def _icon_analyze(
    name: str,
    argv: CustomRecognition.AnalyzeArg,
    default_threshold: float,
) -> CustomRecognition.AnalyzeResult:
    """通用图标识别入口：按阈值返回命中框或未命中详情。"""
    param = json.loads(argv.custom_recognition_param or "{}") or {}
    threshold = float(param.get("threshold", default_threshold))
    sub, rx, ry = _gray_and_roi(np.asarray(argv.image), argv.roi)
    score, box = _search_icon(name, sub, threshold)
    if box is None:
        return CustomRecognition.AnalyzeResult(box=None, detail={"score": score})
    bx, by, bw, bh = box
    return CustomRecognition.AnalyzeResult(
        box=(rx + bx, ry + by, bw, bh),
        detail={"score": score},
    )


@AgentServer.custom_recognition("huajie_prompt")
class HuajiePromptRecognition(CustomRecognition):
    """识别战斗画面中的“化解”右键提示。"""

    def analyze(
        self,
        context: Context,
        argv: CustomRecognition.AnalyzeArg,
    ) -> CustomRecognition.AnalyzeResult:
        return _icon_analyze("huajie", argv, 0.72)


@AgentServer.custom_recognition("combat_state")
class CombatStateRecognition(CustomRecognition):
    """识别战斗界面底部的 E 技能图标，用于判定处于战斗状态。"""

    def analyze(
        self,
        context: Context,
        argv: CustomRecognition.AnalyzeArg,
    ) -> CustomRecognition.AnalyzeResult:
        return _icon_analyze("combat", argv, 0.6)


@AgentServer.custom_recognition("qte_prompt")
class QtePromptRecognition(CustomRecognition):
    """识别战斗 QTE 的圆形 F 键提示。"""

    def analyze(
        self,
        context: Context,
        argv: CustomRecognition.AnalyzeArg,
    ) -> CustomRecognition.AnalyzeResult:
        return _icon_analyze("qte", argv, 0.8)


@AgentServer.custom_recognition("find_smallest_number")
class SmallestNumberRecognition(CustomRecognition):
    def analyze(
        self,
        context: Context,
        argv: CustomRecognition.AnalyzeArg,
    ) -> CustomRecognition.AnalyzeResult:

        param = json.loads(argv.custom_recognition_param or "{}") or {}
        rois = param.get("candidate_rois")
        if not isinstance(rois, list) or not rois:
            return CustomRecognition.AnalyzeResult(
                box=None,
                detail={"error": "candidate_rois 不能为空"},
            )

        res = []

        for roi in rois:
            # 找到 pipeline 中名为 "RecognizeNumber" 的节点，并执行它的识别逻辑
            reco_detail = context.run_recognition(
                "RecognizeNumber",
                argv.image,  # 使用当前获取到的图片
                pipeline_override={  # 临时覆盖节点参数
                    "RecognizeNumber": {  # 要覆盖的节点的名称
                        "roi": roi,  # 覆盖识别区域
                        "only_rec": True,  # 不进行文本检测，直接进行识别
                    }
                },
            )

            if reco_detail is None or not reco_detail.hit:
                print(f"无法读取到内容 {roi}")
                res.append(None)
                continue

            text = str(reco_detail.best_result.text)
            try:
                number = float(text)
            except ValueError:
                print(f"{text} 不是数字!")
                res.append(None)
                continue

            res.append(number)

        if not res or None in res:
            return CustomRecognition.AnalyzeResult(
                box=None,
                detail={"error": "存在无法读取到内容"},
            )

        min_index = res.index(min(res))
        return CustomRecognition.AnalyzeResult(
            box=rois[min_index],
            detail={"smallest_number": res[min_index]},
        )

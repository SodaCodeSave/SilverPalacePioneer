import json
import random
import time

from maa.agent.agent_server import AgentServer
from maa.context import Context
from maa.custom_action import CustomAction

_attack_state: dict[str, float] = {"last_click": 0.0, "interval": 0.0}


@AgentServer.custom_action("auto_attack")
class AutoAttackAction(CustomAction):
    """在战斗中按随机化的间隔自动点击鼠标左键。"""

    def run(
        self,
        context: Context,
        argv: CustomAction.RunArg,
    ) -> bool:
        param = json.loads(argv.custom_action_param or "{}") or {}
        interval = float(param.get("interval", 0.3))
        jitter = float(param.get("jitter", 0.08))

        now = time.monotonic()
        if now - _attack_state["last_click"] < _attack_state["interval"]:
            return True

        controller = context.tasker.controller
        w, h = controller.resolution or (1280, 720)
        x = int(w * random.uniform(0.44, 0.56))
        y = int(h * random.uniform(0.45, 0.58))
        controller.post_click(x, y).wait()

        _attack_state["last_click"] = now
        _attack_state["interval"] = max(
            0.05, interval + random.uniform(-jitter, jitter)
        )
        return True


@AgentServer.custom_action("click_target")
class ClickTargetAction(CustomAction):
    def run(
        self,
        context: Context,
        argv: CustomAction.RunArg,
    ) -> bool:

        print("ClickTargetAction is running!")

        param = json.loads(argv.custom_action_param or "{}") or {}
        target = param.get("target")
        if not isinstance(target, list) or len(target) != 2:
            return False

        # 执行点击
        click_job = context.tasker.controller.post_click(target[0], target[1])
        # 等待点击完成，这一步必须有！
        click_job.wait()

        return True

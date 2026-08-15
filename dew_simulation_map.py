#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
定向能反无人机模拟
- 图形界面选择（无需命令行输入）
- 多波次 / 双系统对比
- 概率修正（冷却开火，会漏打、突防）
- 空格暂停 | ↑加速 | ↓减速 | S导出 | Q关闭
"""

import math
import random
import time
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Tuple

import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Circle, FancyBboxPatch
from matplotlib.widgets import RadioButtons, Button, Slider

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


# ========================= 数据模型 =========================

class WeaponType(Enum):
    HEL = "高能激光"
    HPM = "高功率微波"


class Maturity(Enum):
    LAB = "实验室演示"
    RANGE = "靶场可测"
    OPS = "可实战"


@dataclass
class Drone:
    id: int
    x: float
    y: float
    vx: float
    vy: float
    alive: bool = True
    wave: int = 1


@dataclass
class DEWSystem:
    name: str
    weapon_type: WeaponType
    power_kw: float
    weight_kg: float
    size_score: float
    maturity: Maturity
    range_km: float
    cooldown_frames: int = 8
    max_tracks: int = 2
    base_p: float = 0.45

    def airborne_ok(self) -> bool:
        return self.weight_kg <= 2500 and self.size_score <= 5 and self.power_kw >= 20

    def single_shot_prob(self, dist_km: float) -> float:
        if dist_km > self.range_km:
            return 0.0
        p = self.base_p + min(self.power_kw / 250, 0.25)
        p -= (dist_km / self.range_km) * 0.28
        p += {Maturity.LAB: -0.12, Maturity.RANGE: 0.05, Maturity.OPS: 0.12}[self.maturity]
        if self.weapon_type == WeaponType.HPM:
            p += 0.05
        return max(0.05, min(0.85, p))

    def short_name(self) -> str:
        return self.name.split("（")[0]


SYSTEMS = {
    "THOR": DEWSystem("THOR（拖车 HPM）", WeaponType.HPM, 50, 8000, 8.5, Maturity.RANGE, 3.5,
                      cooldown_frames=6, max_tracks=3, base_p=0.50),
    "Mjolnir": DEWSystem("Mjolnir（后续概念）", WeaponType.HPM, 80, 6000, 7.0, Maturity.LAB, 4.0,
                         cooldown_frames=7, max_tracks=2, base_p=0.42),
    "AHEL": DEWSystem("AHEL 概念（已取消）", WeaponType.HEL, 30, 3200, 6.5, Maturity.LAB, 5.0,
                      cooldown_frames=10, max_tracks=1, base_p=0.38),
    "轻量化样机": DEWSystem("工业界轻量化样机", WeaponType.HEL, 40, 1800, 4.2, Maturity.RANGE, 4.5,
                        cooldown_frames=8, max_tracks=2, base_p=0.48),
}
SYS_NAMES = list(SYSTEMS.keys())


def make_wave(wave_id: int, n: int, id_start: int) -> List[Drone]:
    drones = []
    for i in range(n):
        x = random.uniform(6.5, 11.5)
        y = random.uniform(-4.2, 4.2)
        speed = random.uniform(0.05, 0.10)
        dx, dy = -x, -y
        norm = math.hypot(dx, dy) or 1.0
        drones.append(Drone(id_start + i, x, y, dx / norm * speed, dy / norm * speed, wave=wave_id))
    return drones


# ========================= 交战 =========================

class Engager:
    def __init__(self, system: DEWSystem):
        self.system = system
        self.cooldown_left = 0
        self.killed = 0
        self.shots = 0
        self.hits = 0

    def update_and_fire(self, drones: List[Drone], dew_x: float, dew_y: float) -> Optional[Tuple[float, float]]:
        if self.cooldown_left > 0:
            self.cooldown_left -= 1
            return None
        candidates = []
        for d in drones:
            if not d.alive:
                continue
            dist = math.hypot(d.x - dew_x, d.y - dew_y)
            if dist <= self.system.range_km:
                candidates.append((dist, d))
        if not candidates:
            return None
        candidates.sort(key=lambda t: t[0])
        dist, target = candidates[0]
        p = self.system.single_shot_prob(dist)
        self.shots += 1
        self.cooldown_left = self.system.cooldown_frames
        if random.random() < p:
            target.alive = False
            self.killed += 1
            self.hits += 1
        return (target.x, target.y)


# ========================= 控制器 =========================

class AnimController:
    def __init__(self, fig, default_interval=80):
        self.fig = fig
        self.paused = False
        self.interval = default_interval
        self.export_requested = False
        self.ani = None
        fig.canvas.mpl_connect("key_press_event", self.on_key)

    def on_key(self, event):
        if event.key == " ":
            self.paused = not self.paused
        elif event.key == "up":
            self.interval = max(25, self.interval - 20)
            if self.ani:
                self.ani.event_source.interval = self.interval
        elif event.key == "down":
            self.interval = min(250, self.interval + 20)
            if self.ani:
                self.ani.event_source.interval = self.interval
        elif event.key in ("s", "S"):
            self.export_requested = True
        elif event.key in ("q", "Q"):
            plt.close(self.fig)

    def maybe_export(self, tag: str):
        if self.export_requested:
            name = f"dew_result_{tag}_{int(time.time())}.png"
            self.fig.savefig(name, dpi=140, bbox_inches="tight")
            print(f"已导出：{name}")
            self.export_requested = False


def safe_legend(ax):
    """仅当存在带 label 的元素时才显示图例，避免警告"""
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(loc="lower right", fontsize=8)


# ========================= 多波次动画 =========================

class MultiWaveAnim:
    def __init__(self, system: DEWSystem, drones_per_wave=8, max_waves=4):
        self.system = system
        self.engager = Engager(system)
        self.drones_per_wave = drones_per_wave
        self.max_waves = max_waves
        self.drones: List[Drone] = []
        self.frame = 0
        self.max_frames = 240
        self.next_wave_frame = 8
        self.wave_interval = 50
        self.current_wave = 0
        self.next_id = 1
        self.beam = None
        self.beam_life = 0
        self.total_spawned = 0
        self.leaked = 0

        self.fig, self.ax = plt.subplots(figsize=(11, 7))
        self.fig.canvas.manager.set_window_title("多波次来袭")
        self.ctrl = AnimController(self.fig)

    def spawn(self):
        if self.current_wave >= self.max_waves:
            return
        if self.frame >= self.next_wave_frame:
            self.current_wave += 1
            new = make_wave(self.current_wave, self.drones_per_wave, self.next_id)
            self.next_id += self.drones_per_wave
            self.drones.extend(new)
            self.total_spawned += len(new)
            self.next_wave_frame = self.frame + self.wave_interval

    def step(self, frame_idx):
        if self.ctrl.paused:
            return []
        self.frame = frame_idx
        self.spawn()
        ax = self.ax
        ax.clear()
        ax.set_xlim(-2.5, 12)
        ax.set_ylim(-5.5, 5.5)
        ax.set_aspect("equal")
        ax.grid(True, alpha=0.25)

        ok = "机载SWaP较优" if self.system.airborne_ok() else "机载SWaP不足"
        ax.set_title(
            f"多波次 | {self.system.short_name()} | {self.system.weapon_type.value} | {self.system.maturity.value}\n"
            f"冷却{self.system.cooldown_frames}帧 | 波次 {self.current_wave}/{self.max_waves} | {ok} | 空格暂停 S导出",
            fontsize=11,
        )

        dew_x, dew_y = -0.15, 0.85
        color = "#c0392b" if self.system.weapon_type == WeaponType.HEL else "#8e44ad"
        ax.add_patch(FancyBboxPatch((-0.55, -0.55), 1.1, 1.1, boxstyle="round,pad=0.04",
                                    facecolor="#1f4e79", edgecolor="k", lw=1.4))
        ax.text(0, -1.05, "基地", ha="center", fontsize=9, color="#1f4e79")
        ax.scatter([dew_x], [dew_y], s=150, c=color, marker="s", zorder=5)
        ax.add_patch(Circle((dew_x, dew_y), self.system.range_km, fill=False, ls="--", color=color, alpha=0.45))

        for d in self.drones:
            if d.alive:
                d.x += d.vx
                d.y += d.vy
                if math.hypot(d.x, d.y) < 0.7:
                    d.alive = False
                    self.leaked += 1

        if self.frame >= 12:
            pos = self.engager.update_and_fire(self.drones, dew_x, dew_y)
            if pos:
                self.beam, self.beam_life = pos, 4

        alive = [(d.x, d.y) for d in self.drones if d.alive]
        dead = [(d.x, d.y) for d in self.drones if not d.alive]
        if alive:
            ax.scatter([p[0] for p in alive], [p[1] for p in alive], s=46, c="#e67e22", marker="^", label="来袭", zorder=4)
        if dead:
            ax.scatter([p[0] for p in dead], [p[1] for p in dead], s=36, c="#95a5a6", marker="x", label="失能/突防", zorder=4)
        if self.beam_life > 0 and self.beam:
            ax.plot([dew_x, self.beam[0]], [dew_y, self.beam[1]], color=color, lw=2, alpha=0.8)
            self.beam_life -= 1

        safe_legend(ax)

        alive_n = len(alive)
        acc = self.engager.hits / self.engager.shots if self.engager.shots else 0
        kr = self.engager.killed / self.total_spawned if self.total_spawned else 0
        ax.text(0.02, 0.98,
                f"帧 {frame_idx}\n存活 {alive_n}\n开火 {self.engager.shots}\n"
                f"命中 {self.engager.hits} ({acc:.0%})\n"
                f"击毁 {self.engager.killed}/{self.total_spawned} ({kr:.0%})\n突防 {self.leaked}",
                transform=ax.transAxes, va="top", fontsize=9,
                bbox=dict(boxstyle="round", fc="white", alpha=0.9))

        if frame_idx >= self.max_frames - 1:
            ax.text(0.5, 0.03, f"结束：击毁率 {kr:.0%}  命中率 {acc:.0%}  突防 {self.leaked}",
                    transform=ax.transAxes, ha="center", fontsize=9,
                    bbox=dict(boxstyle="round", fc="#fef9e7", alpha=0.92))
        self.ctrl.maybe_export("multiwave")
        return []

    def run(self):
        self.ctrl.ani = animation.FuncAnimation(
            self.fig, self.step, frames=self.max_frames,
            interval=self.ctrl.interval, blit=False, repeat=False)
        plt.tight_layout()
        plt.show()


# ========================= 双系统对比 =========================

class DualCompareAnim:
    def __init__(self, sys_a: DEWSystem, sys_b: DEWSystem, n=12):
        self.sys_a, self.sys_b = sys_a, sys_b
        self.eng_a, self.eng_b = Engager(sys_a), Engager(sys_b)
        seed = random.randint(0, 99999)
        random.seed(seed)
        self.drones_a = make_wave(1, n, 1)
        random.seed(seed)
        self.drones_b = make_wave(1, n, 1)
        random.seed()
        self.max_frames = 160
        self.beam_a = self.beam_b = None
        self.life_a = self.life_b = 0
        self.leak_a = self.leak_b = 0
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(14, 6.5))
        self.fig.canvas.manager.set_window_title("双系统对比")
        self.fig.suptitle("相同来袭条件 | 空格暂停 | S导出", fontsize=13)
        self.ctrl = AnimController(self.fig)

    def _side(self, ax, system, drones, eng, beam, life, leak, prefix):
        ax.clear()
        ax.set_xlim(-2.5, 12)
        ax.set_ylim(-5.5, 5.5)
        ax.set_aspect("equal")
        ax.grid(True, alpha=0.25)
        ok = "SWaP可机载" if system.airborne_ok() else "SWaP偏弱"
        ax.set_title(f"{prefix}{system.short_name()} | {system.maturity.value} | {ok}", fontsize=10)
        dew_x, dew_y = -0.1, 0.8
        color = "#c0392b" if system.weapon_type == WeaponType.HEL else "#8e44ad"
        ax.add_patch(FancyBboxPatch((-0.5, -0.5), 1.0, 1.0, boxstyle="round,pad=0.03",
                                    facecolor="#1f4e79", edgecolor="k", lw=1.2))
        ax.scatter([dew_x], [dew_y], s=120, c=color, marker="s", zorder=5)
        ax.add_patch(Circle((dew_x, dew_y), system.range_km, fill=False, ls="--", color=color, alpha=0.45))
        alive = [(d.x, d.y) for d in drones if d.alive]
        dead = [(d.x, d.y) for d in drones if not d.alive]
        if alive:
            ax.scatter([p[0] for p in alive], [p[1] for p in alive], s=40, c="#e67e22", marker="^",
                       label="来袭", zorder=4)
        if dead:
            ax.scatter([p[0] for p in dead], [p[1] for p in dead], s=32, c="#95a5a6", marker="x",
                       label="失能/突防", zorder=4)
        if life > 0 and beam:
            ax.plot([dew_x, beam[0]], [dew_y, beam[1]], color=color, lw=1.8, alpha=0.85)
        safe_legend(ax)
        total = len(drones)
        acc = eng.hits / eng.shots if eng.shots else 0
        kr = eng.killed / total if total else 0
        ax.text(0.02, 0.98,
                f"开火{eng.shots} 命中{eng.hits}({acc:.0%})\n击毁{eng.killed}/{total}({kr:.0%})\n突防{leak}",
                transform=ax.transAxes, va="top", fontsize=9,
                bbox=dict(boxstyle="round", fc="white", alpha=0.9))

    def step(self, frame_idx):
        if self.ctrl.paused:
            return []
        dew_x, dew_y = -0.1, 0.8
        for d in self.drones_a:
            if d.alive:
                d.x += d.vx
                d.y += d.vy
                if math.hypot(d.x, d.y) < 0.7:
                    d.alive = False
                    self.leak_a += 1
        for d in self.drones_b:
            if d.alive:
                d.x += d.vx
                d.y += d.vy
                if math.hypot(d.x, d.y) < 0.7:
                    d.alive = False
                    self.leak_b += 1
        if frame_idx >= 18:
            pos = self.eng_a.update_and_fire(self.drones_a, dew_x, dew_y)
            if pos:
                self.beam_a, self.life_a = pos, 4
            pos = self.eng_b.update_and_fire(self.drones_b, dew_x, dew_y)
            if pos:
                self.beam_b, self.life_b = pos, 4
        self._side(self.ax1, self.sys_a, self.drones_a, self.eng_a, self.beam_a, self.life_a, self.leak_a, "左：")
        self._side(self.ax2, self.sys_b, self.drones_b, self.eng_b, self.beam_b, self.life_b, self.leak_b, "右：")
        if self.life_a > 0:
            self.life_a -= 1
        if self.life_b > 0:
            self.life_b -= 1
        if frame_idx >= self.max_frames - 1:
            ra = self.eng_a.killed / len(self.drones_a)
            rb = self.eng_b.killed / len(self.drones_b)
            self.fig.suptitle(
                f"结束 | 左击毁{ra:.0%}(突防{self.leak_a}) vs 右击毁{rb:.0%}(突防{self.leak_b}) | S导出",
                fontsize=12, color="#1a5276")
        self.ctrl.maybe_export("compare")
        return []

    def run(self):
        self.ctrl.ani = animation.FuncAnimation(
            self.fig, self.step, frames=self.max_frames,
            interval=self.ctrl.interval, blit=False, repeat=False)
        plt.tight_layout()
        plt.show()


# ========================= 图形设置界面（无命令行输入） =========================

class SetupUI:
    def __init__(self):
        self.result = None  # 启动参数字典
        self.fig = plt.figure(figsize=(9, 6.5))
        self.fig.canvas.manager.set_window_title("定向能模拟 - 参数设置")
        self.fig.suptitle("定向能反无人机模拟 · 请在界面选择后点击开始", fontsize=14, y=0.97)

        # 模式
        ax_mode = plt.axes([0.08, 0.72, 0.28, 0.18])
        self.radio_mode = RadioButtons(ax_mode, ["多波次来袭", "并排对比两套系统"])
        ax_mode.set_title("模式", fontsize=11)

        # 系统A
        ax_a = plt.axes([0.42, 0.55, 0.22, 0.35])
        self.radio_a = RadioButtons(ax_a, SYS_NAMES, active=3)
        ax_a.set_title("系统 A / 单系统", fontsize=11)

        # 系统B（对比用）
        ax_b = plt.axes([0.70, 0.55, 0.22, 0.35])
        self.radio_b = RadioButtons(ax_b, SYS_NAMES, active=0)
        ax_b.set_title("系统 B（对比）", fontsize=11)

        # 滑条
        ax_wave = plt.axes([0.15, 0.40, 0.55, 0.04])
        self.s_wave = Slider(ax_wave, "波次数", 1, 6, valinit=4, valstep=1)

        ax_per = plt.axes([0.15, 0.32, 0.55, 0.04])
        self.s_per = Slider(ax_per, "每波/每侧数量", 4, 16, valinit=8, valstep=1)

        # 说明
        self.fig.text(0.08, 0.18,
                      "说明：\n"
                      "· 多波次：只用系统A，按波次刷新来袭目标\n"
                      "· 并排对比：左右分别为系统A、系统B，相同来袭条件\n"
                      "· 概率模型含冷却，会出现漏打与突防\n"
                      "· 动画中：空格暂停 | ↑加速 | ↓减速 | S导出PNG | Q关闭",
                      fontsize=10, va="top",
                      bbox=dict(boxstyle="round", fc="#f8f9f9", alpha=0.95))

        # 开始按钮
        ax_btn = plt.axes([0.35, 0.05, 0.30, 0.08])
        self.btn = Button(ax_btn, "开始模拟", color="#d5f5e3", hovercolor="#82e0aa")
        self.btn.on_clicked(self.on_start)

        plt.show()

    def on_start(self, event):
        mode = self.radio_mode.value_selected
        name_a = self.radio_a.value_selected
        name_b = self.radio_b.value_selected
        self.result = {
            "mode": mode,
            "sys_a": SYSTEMS[name_a],
            "sys_b": SYSTEMS[name_b],
            "waves": int(self.s_wave.val),
            "per": int(self.s_per.val),
        }
        plt.close(self.fig)


def main():
    setup = SetupUI()
    if not setup.result:
        return

    cfg = setup.result
    if cfg["mode"] == "多波次来袭":
        MultiWaveAnim(cfg["sys_a"], cfg["per"], cfg["waves"]).run()
    else:
        DualCompareAnim(cfg["sys_a"], cfg["sys_b"], cfg["per"]).run()


if __name__ == "__main__":
    main()
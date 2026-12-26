# Offline inference scheduling / 离线推理调度

English: This small standard-library sample adapts GY-NAV GN-216's same-input delayed duplicate request. Two independent backends use one worker each; immutable bytes and per-job mailboxes isolate late results. The first successful return before the logical request deadline wins. Physical attempts remain in a ledger; a deadline does not cancel an already running call. ReplayMeter distinguishes source age from ready-to-return latency, marks missing, stale, out-of-order and repeated adjacent inputs. This is an offline research utility, not a hardware driver or control stack. Tested with synthetic inputs only. Backend outputs need to be detached values. Drain the ledger periodically; running backends must finish. Python 3.10+.

中文：这是由 GN-216 同图补算机制改编的独立研究示例，仅依赖 Python 标准库。两个后端各有一条工作线程，输入不可变、任务独立邮箱；超时前首个成功结果获选，迟到结果另行记账，不会污染其他任务。逻辑超时不会取消物理请求。ReplayMeter 分开统计就绪至返回与采集至返回时间，也记录未返回、过期、乱序与相邻重复输入。仅使用合成输入，不包含设备驱动、游戏控制、模型或原始画面。请定期清空账本；后端必须有限时结束。

Run / 运行：

    python -B demo.py
    python -B -m unittest discover -s tests -p 'test_runtime.py'

## Historical project evidence / 历史研发证据

Source: GN-216, 26 Dec 2026, recorded development replays, two rounds (K/L, 4,475 images each). Mean host CPU load 92.66/92.71%; JPEG-ready to consumer return p95 31.41/30.30 ms, maximum 47.61/55.63 ms. All 8,950 logical jobs dispatched, 110 duplicate races, spare won 98. Capture-to-return maxima 120.53/115.81 ms; six losing GPU attempts in L exceeded 80 ms measured from JPEG-ready. This is one machine and known development recordings, not an independent test of general accuracy, real-time acquisition, hardware portability, or the demo above. No hardware or performance claims are made by the synthetic tests.

来源：2026-12-26 GN-216 两轮历史开发回放，CPU 均值 92.66/92.71%，JPEG 就绪至主线程取回 p95 31.41/30.30ms，最大 47.61/55.63ms；累计派发 8950 帧，110 次竞速，备用胜出 98 次。原采集起算最大帧龄 120.53/115.81ms；L 轮 6 个败者 GPU 请求自 JPEG 就绪起超过 80ms。仅单机已见录像，非真实采集/独立验收/跨硬件结果，也不是本示例重现的性能。

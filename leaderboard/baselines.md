## Overall (pass@1)

| model | tasks | pass@1 | easy | medium | hard |
|---|---|---|---|---|---|
| gemini-4-neon_open | 5 | 80.0% | 100.0% | 100.0% | 50.0% |
| gpt-6.2-astra_open | 5 | 80.0% | 100.0% | 100.0% | 50.0% |
| gemma-4-31b_open | 5 | 60.0% | 100.0% | 100.0% | 0.0% |
| gemini-3.6-flash_open4 | 84 | 59.5% | 67.9% | 57.1% | 52.4% |
| gemma-4-31b_open4 | 84 | 56.0% | 71.4% | 54.3% | 38.1% |
| gpt-5.4-mini_open4 | 84 | 46.4% | 60.7% | 42.9% | 33.3% |
| gpt-oss-120b_open | 5 | 40.0% | 50.0% | 100.0% | 0.0% |
| gpt-oss-120b_open4 | 84 | 32.1% | 50.0% | 28.6% | 14.3% |
| gemini-4-neon | 9 | 0.0% | 0.0% | 0.0% | 0.0% |
| gemma-4-31b | 9 | 0.0% | 0.0% | 0.0% | 0.0% |
| gpt-6.2-astra | 9 | 0.0% | 0.0% | 0.0% | 0.0% |
| gpt-oss-120b | 9 | 0.0% | 0.0% | 0.0% | 0.0% |

## By plugin (pass@1)

| plugin | gemini-4-neon_open | gpt-6.2-astra_open | gemma-4-31b_open | gemini-3.6-flash_open4 | gemma-4-31b_open4 | gpt-5.4-mini_open4 | gpt-oss-120b_open | gpt-oss-120b_open4 | gemini-4-neon | gemma-4-31b | gpt-6.2-astra | gpt-oss-120b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llmanim | 100% (1) | 100% (1) | 100% (1) | 80% (5) | 80% (5) | 80% (5) | 100% (1) | 60% (5) | 0% (5) | 0% (5) | 0% (5) | 0% (5) |
| manim-chemistry | - | - | - | 71% (7) | 71% (7) | 43% (7) | - | 43% (7) | - | - | - | - |
| manim-chess | 0% (1) | 0% (1) | 0% (1) | 100% (5) | 60% (5) | 80% (5) | 0% (1) | 40% (5) | 0% (1) | 0% (1) | 0% (1) | 0% (1) |
| manim-code-blocks-redux | - | - | - | 0% (5) | 0% (5) | 20% (5) | - | 0% (5) | - | - | - | - |
| manim-dsa | - | - | - | 43% (7) | 29% (7) | 57% (7) | - | 29% (7) | - | - | - | - |
| manim-ec | 100% (1) | 100% (1) | 100% (1) | 100% (5) | 100% (5) | 100% (5) | 100% (1) | 80% (5) | 0% (1) | 0% (1) | 0% (1) | 0% (1) |
| manim-eng | - | - | - | 14% (7) | 43% (7) | 14% (7) | - | 29% (7) | - | - | - | - |
| manim-extensions | - | - | - | 86% (7) | 86% (7) | 71% (7) | - | 29% (7) | - | - | - | - |
| manim-hardware | 100% (1) | 100% (1) | 100% (1) | 60% (5) | 60% (5) | 60% (5) | 0% (1) | 20% (5) | 0% (1) | 0% (1) | 0% (1) | 0% (1) |
| manim-ml | - | - | - | 40% (5) | 20% (5) | 0% (5) | - | 0% (5) | - | - | - | - |
| manim-pymunk | 100% (1) | 100% (1) | 0% (1) | 71% (7) | 57% (7) | 57% (7) | 0% (1) | 0% (7) | 0% (1) | 0% (1) | 0% (1) | 0% (1) |
| manim-radar | - | - | - | 71% (7) | 71% (7) | 14% (7) | - | 29% (7) | - | - | - | - |
| manim-straightedge-compass | - | - | - | 100% (5) | 80% (5) | 20% (5) | - | 80% (5) | - | - | - | - |
| statanim | - | - | - | 14% (7) | 29% (7) | 43% (7) | - | 29% (7) | - | - | - | - |

## Top failure types

- **gemini-4-neon_open**: ValueError: 1
- **gpt-6.2-astra_open**: TypeError: 1
- **gemma-4-31b_open**: ValueError: 1, OtherCheckFailed: 1
- **gemini-3.6-flash_open4**: AttributeError: 12, TypeError: 7, PluginNotUsed: 6, OtherCheckFailed: 3
- **gemma-4-31b_open4**: AttributeError: 12, TypeError: 10, OtherCheckFailed: 4, PluginNotUsed: 3
- **gpt-5.4-mini_open4**: AttributeError: 13, TypeError: 10, PluginNotUsed: 7, OtherCheckFailed: 6
- **gpt-oss-120b_open**: ValueError: 1, ImportError: 1, AttributeError: 1
- **gpt-oss-120b_open4**: TypeError: 12, ModuleNotFoundError: 10, AttributeError: 9, ValueError: 8
- **gemini-4-neon**: ImportError: 4, TypeError: 2, NameError: 1, PluginNotUsed: 1
- **gemma-4-31b**: ImportError: 7, NameError: 2, TypeError: 2, PluginNotUsed: 1
- **gpt-6.2-astra**: PluginNotUsed: 8, ModuleNotFoundError: 1
- **gpt-oss-120b**: ImportError: 7, AttributeError: 1, PluginNotUsed: 1

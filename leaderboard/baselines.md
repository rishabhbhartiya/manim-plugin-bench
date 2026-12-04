## Overall (pass@1)

| model | tasks | pass@1 | easy | medium | hard |
|---|---|---|---|---|---|
| gemini-4-neon_open | 5 | 80.0% | 100.0% | 100.0% | 50.0% |
| gpt-6.2-astra_open | 5 | 80.0% | 100.0% | 100.0% | 50.0% |
| gemini-3 | 84 | 72.6% | 82.1% | 71.4% | 61.9% |
| gemma-4-31b_open5 | 84 | 61.9% | 78.6% | 60.0% | 42.9% |
| gemma-4-31b_open | 5 | 60.0% | 100.0% | 100.0% | 0.0% |
| gpt-5 | 84 | 58.3% | 71.4% | 51.4% | 52.4% |
| gpt-oss-120b_open | 5 | 40.0% | 50.0% | 100.0% | 0.0% |
| gpt-oss-120b_open5 | 84 | 30.9% | 39.3% | 34.3% | 14.3% |
| gemini-4-neon | 9 | 0.0% | 0.0% | 0.0% | 0.0% |
| gemma-4-31b | 9 | 0.0% | 0.0% | 0.0% | 0.0% |
| gpt-6.2-astra | 9 | 0.0% | 0.0% | 0.0% | 0.0% |
| gpt-oss-120b | 9 | 0.0% | 0.0% | 0.0% | 0.0% |

## By plugin (pass@1)

| plugin | gemini-4-neon_open | gpt-6.2-astra_open | gemini-3 | gemma-4-31b_open5 | gemma-4-31b_open | gpt-5 | gpt-oss-120b_open | gpt-oss-120b_open5 | gemini-4-neon | gemma-4-31b | gpt-6.2-astra | gpt-oss-120b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llmanim | 100% (1) | 100% (1) | 80% (5) | 80% (5) | 100% (1) | 80% (5) | 100% (1) | 60% (5) | 0% (5) | 0% (5) | 0% (5) | 0% (5) |
| manim-chemistry | - | - | 71% (7) | 57% (7) | - | 43% (7) | - | 0% (7) | - | - | - | - |
| manim-chess | 0% (1) | 0% (1) | 20% (5) | 80% (5) | 0% (1) | 80% (5) | 0% (1) | 40% (5) | 0% (1) | 0% (1) | 0% (1) | 0% (1) |
| manim-code-blocks-redux | - | - | 80% (5) | 80% (5) | - | 80% (5) | - | 60% (5) | - | - | - | - |
| manim-dsa | - | - | 86% (7) | 14% (7) | - | 29% (7) | - | 0% (7) | - | - | - | - |
| manim-ec | 100% (1) | 100% (1) | 100% (5) | 100% (5) | 100% (1) | 100% (5) | 100% (1) | 80% (5) | 0% (1) | 0% (1) | 0% (1) | 0% (1) |
| manim-eng | - | - | 29% (7) | 43% (7) | - | 29% (7) | - | 14% (7) | - | - | - | - |
| manim-extensions | - | - | 86% (7) | 71% (7) | - | 86% (7) | - | 14% (7) | - | - | - | - |
| manim-hardware | 100% (1) | 100% (1) | 100% (5) | 100% (5) | 100% (1) | 100% (5) | 0% (1) | 60% (5) | 0% (1) | 0% (1) | 0% (1) | 0% (1) |
| manim-ml | - | - | 60% (5) | 0% (5) | - | 0% (5) | - | 0% (5) | - | - | - | - |
| manim-pymunk | 100% (1) | 100% (1) | 71% (7) | 57% (7) | 0% (1) | 43% (7) | 0% (1) | 29% (7) | 0% (1) | 0% (1) | 0% (1) | 0% (1) |
| manim-radar | - | - | 86% (7) | 71% (7) | - | 71% (7) | - | 14% (7) | - | - | - | - |
| manim-straightedge-compass | - | - | 100% (5) | 80% (5) | - | 80% (5) | - | 80% (5) | - | - | - | - |
| statanim | - | - | 57% (7) | 57% (7) | - | 29% (7) | - | 29% (7) | - | - | - | - |

## Top failure types

- **gemini-4-neon_open**: ValueError: 1
- **gpt-6.2-astra_open**: TypeError: 1
- **gemini-3**: TypeError: 8, PluginNotUsed: 7, AttributeError: 3, ValueError: 2
- **gemma-4-31b_open5**: TypeError: 16, AttributeError: 6, ValueError: 3, PluginNotUsed: 2
- **gemma-4-31b_open**: ValueError: 1, OtherCheckFailed: 1
- **gpt-5**: TypeError: 12, AttributeError: 7, PluginNotUsed: 6, ValueError: 4
- **gpt-oss-120b_open**: ValueError: 1, ImportError: 1, AttributeError: 1
- **gpt-oss-120b_open5**: AttributeError: 14, TypeError: 13, ValueError: 8, ImportError: 8
- **gemini-4-neon**: ImportError: 4, TypeError: 2, NameError: 1, PluginNotUsed: 1
- **gemma-4-31b**: ImportError: 7, NameError: 2, TypeError: 2, PluginNotUsed: 1
- **gpt-6.2-astra**: PluginNotUsed: 8, ModuleNotFoundError: 1
- **gpt-oss-120b**: ImportError: 7, AttributeError: 1, PluginNotUsed: 1

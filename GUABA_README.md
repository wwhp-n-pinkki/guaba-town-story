# 瓜巴镇 · 臭区组合（Town Story Engine 中文改编）

基于 [town-story-engine](https://github.com/CocajolaOffical/town-story-engine) 制作的竖屏中文短剧《瓜巴镇·臭区组合》的全套源码、剧本与制作脚本。

## 本仓库包含什么

- `bounce/`、`audio_tools/`、`tools/`、`examples/` 等引擎源码及中文改造（jieba 分词、edge-tts WordBoundary 时间表、Noto Sans SC 字幕、整头图片替换 + 神态叠层、`maggot` 蛆模型、`skeleton` 骨架光效、`clip_extras` 字卡/混剪等）
- `assets/` 素材（`cache/` 为下载缓存已忽略）
- `my-notes/`：`剧本_瓜巴小镇.md`（完整剧本提示词 v3）、`_build_guaba.py`（生成 5 段 script.txt + plan.json）、`_guaba_voice.py`（旁白=本地 Breeze 音色 dafeiyu，角色台词=edge 云希）、`_make_extras.py`（标题字卡/混剪/彩蛋/连续 BGM）、`cast_custom.json` 与 `custom_faces_src/`（娱乐/牢菜/影融 三个固定角色源图）

## 故意忽略、需要自己补的东西

- `keys.env`、`settings.json`：本机私有配置（见 `keys.example.env`、`settings.example.json`）
- `bounce/clips/*`、`bounce/out/`：所有渲染产物（帧、segments、配音、成片 out.mp4），用 `python make_video.py preview|final <name>` 重新生成
- `assets/generated/heads/`：整头图片头的神态变体，运行 `python tools/cast_custom.py faces` 重新生成
- `assets/generated/bgm/`：BGM 为第三方版权曲目（近藤浩司《Fever～Feverクリア [Dr.MARIO]》），请自备正版音源放到该目录并按 `my-notes/_make_extras.py` 使用
- `assets/cache/`：素材下载缓存，引擎会自动重建

## 复现流程（简）

```bash
python setup_check.py                      # 环境自检
python my-notes/_build_guaba.py            # 写 5 段 script.txt / plan.json / story.py
python tools/cast_custom.py faces          # 生成三张头像与神态变体
python my-notes/_guaba_voice.py bounce/clips/06_guaba_rules   # 混音色配音 + 时间表（需本机 Breeze 服务）
python my-notes/_make_extras.py            # 生成字卡/混剪/彩蛋 extras.json 与 BGM 偏移
python make_video.py check <name>          # 检查镜头
python make_video.py final <name>          # 1080x1920 渲染
```

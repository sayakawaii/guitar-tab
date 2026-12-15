# 吉他谱

根据 YouTube 教学 / 演奏视频整理的吉他谱，每首歌一个文件夹，包含 PDF、预览图和生成脚本。

| 歌曲 | PDF | 来源 |
| --- | --- | --- |
| 平凡之路 | [平凡之路_吉他谱_大树音乐屋.pdf](平凡之路/平凡之路_吉他谱_大树音乐屋.pdf) | [大树音乐屋](https://www.youtube.com/watch?v=VsjkwWKKyxc)（视频截谱） |
| 平凡之路（+间奏 solo） | [平凡之路_吉他谱_大树+间奏solo.pdf](平凡之路_solo/平凡之路_吉他谱_大树+间奏solo.pdf)，试听：[全曲](平凡之路_solo/平凡之路_试听_全曲.mp3) / [主歌二](平凡之路_solo/平凡之路_试听_主歌二.mp3) / [副歌尾+solo](平凡之路_solo/平凡之路_试听_副歌尾+间奏solo.mp3) | 正歌：大树音乐屋（矢量重排）；间奏 solo：按[原曲](https://www.youtube.com/watch?v=NjTT5_RSkw4) rap 段和声新编；试听为钢弦木吉他采样渲染 |
| 一生所爱（卢冠廷现场版） | [一生所爱_吉他弹唱谱_卢冠廷现场版.pdf](一生所爱/一生所爱_吉他弹唱谱_卢冠廷现场版.pdf)，试听：[全曲](一生所爱/一生所爱_试听_全曲.mp3) / [前奏+主歌+副歌](一生所爱/一生所爱_试听_前奏+主歌+副歌.mp3) | [Beyond Imagination Music Live](https://www.youtube.com/watch?v=LYkOG5OmUcA)（2015，编曲 卢家宏）按录音扒写结构；标准调弦、不夹变调夹，指法与节奏型参考[大树音乐屋教学](https://www.youtube.com/watch?v=ZvROXQfZf7c)；试听为钢弦木吉他采样渲染 |
| 安和桥 | [安和桥_吉他弹唱谱_大树编配+伊森间奏.pdf](安和桥/安和桥_吉他弹唱谱_大树编配+伊森间奏.pdf) | 正歌：[大树音乐屋](https://www.youtube.com/watch?v=QsUSoMVoHcQ)；间奏：[Mr.伊森](https://www.youtube.com/shorts/2oKCmPwX558)（音频转写） |

曲谱版权归原编配者所有，仅供个人练习。

## 重新生成

脚本使用 Python 3.11，依赖 `yt-dlp opencv-python pillow reportlab librosa basic-pitch[onnx]`。视频文件不入库，需要时用 `yt-dlp` 重新下载到对应文件夹。

- 平凡之路：`python build_pdf.py`（使用 `lines/` 中的截帧）
- 平凡之路 + solo（`平凡之路_solo/`）：谱面数据在 `data.py`，`python score.py` 生成 PDF，`python synth.py` 生成试听：谱面 → MIDI → [FluidSynth](https://github.com/FluidSynth/fluidsynth/releases) + [GeneralUser GS](https://github.com/mrbumpy409/GeneralUser-GS) 音色库（钢弦木吉他）。默认路径 `~/tools/`，可用环境变量 `FLUIDSYNTH` / `SOUNDFONT` 指定；另需 `mido soundfile imageio-ffmpeg`
- 一生所爱：谱面数据在 `data.py`，`python score.py` 生成 PDF，`python synth.py` 生成试听（依赖同上；`chords.py` / `notes.py` 为扒谱用的和弦、音符分析脚本）
- 安和桥：`python score.py`（谱面数据写在脚本里）

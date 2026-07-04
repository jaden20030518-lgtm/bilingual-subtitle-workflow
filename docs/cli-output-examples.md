# CLI Output Examples

## QC Command - Success

```
$ subtitle-qc qc examples/caa_bilingual.srt
✓ caa_bilingual.srt: OK (4 cues)
```

## QC Command - With Issues

```
$ subtitle-qc qc examples/broken.srt
✗ broken.srt: 3 issue(s) across 5 cues
  • Cue 2: English line is long (48 chars)
  • Cue 3: overlaps previous cue by 500 ms
  • Cue 4: top line does not read like Chinese
```

## Inspect Command

```
$ subtitle-qc inspect examples/caa_bilingual.srt
      Inspection: caa_bilingual.srt       
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┓
┃ Metric            ┃ Value              ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━┩
│ Cue count         │ 4                  │
│ Duration (ms)     │ 8600               │
│ One-line cues     │ 0                  │
│ Two-line cues     │ 4                  │
│ Three+ line cues  │ 0                  │
│ Music cues        │ 1                  │
│ ZH-EN bilingual   │ 4                  │
│ EN-ZH bilingual   │ 0                  │
│ Max English chars │ 40                 │
│ Max Chinese chars │ 16                 │
│ Line scripts      │ {'zh': 4, 'en': 4} │
└───────────────────┴────────────────────┘
```

## Style Command

```
$ subtitle-qc style --width 1920 --height 1080
╭────────────────────────────── ASS Style Guide ───────────────────────────────╮
│ Recommended ASS Defaults                                                     │
│                                                                              │
│ Frame size: 1920x1080                                                        │
│ Layout: bilingual-zh-en                                                      │
│ Chinese font: Noto Sans SC / Source Han Sans SC                              │
│ English font: Arial / Helvetica Neue / similar sans                          │
│ Text color: #F8F6F0                                                          │
│ Chinese font size: 46                                                        │
│ English font size: 38                                                        │
│ Outline: 1.7                                                                 │
│ Shadow: 0.3                                                                  │
│ MarginV: 92                                                                  │
╰──────────────────────────────────────────────────────────────────────────────╯
```

## Compare Command

```
$ subtitle-qc compare examples/caa_zh.srt examples/caa_en.srt
✓ caa_zh.srt vs caa_en.srt: OK (4 cues)
```

## Features

- ✅ **Colorized Output** - Green checkmarks, red errors, yellow warnings
- ✅ **Rich Tables** - Beautiful formatted inspection reports
- ✅ **Clear Messages** - Context-aware error descriptions with line numbers
- ✅ **Professional Look** - Styled panels for recommendations

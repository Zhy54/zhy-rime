# Zhy Rime

用朙月拼音输入简体和台湾正体，在中文句子里按住 Shift 就能补全英文。需要连续写英文时，单按 Shift 切换。两套方案共用英文学习记录。

[下载 0.1.0 Beta 2 完整包](https://github.com/Zhy54/zhy-rime/releases/download/v0.1.0-beta.2/zhy-rime-0.1.0-beta.2.zip) · [发行说明](https://github.com/Zhy54/zhy-rime/releases/tag/v0.1.0-beta.2) · [版本记录](CHANGELOG.md)

| 试打 | 默认结果 |
| --- | --- |
| 中文模式按 Shift + E，松开后接着打 `ngl`，按 Tab | `English`，下一词继续输入中文 |
| 单按 Shift，输入 `know`，按 2 | `known`，继续英文联想 |
| 英文输入 `Windows`，按 2 | `Windows11` |
| 英文输入 `comptuer`，按 2 | `computer`。按回车可保留原拼写 |
| 中文半角输入 `3.`，然后按 2 或 Tab | 按 2 得到 `3.2`，按 Tab 得到 `3。` |
| 按 Ctrl + Shift + 空格切换，再输入 `ruanjian` | 简体为「软件」，台湾正体为「軟體」 |

表中候选按初始顺序列出，个人短语和学习记录会改变部分排序。

## 在 Windows 小狼毫安装

在 Windows 小狼毫 0.18.0 自带的 Rime 1.18.0 引擎上测试。需已安装朙月拼音、笔画反查、OpenCC 台湾词汇转换及 Lua 支持。无需替换小狼毫程序。其他版本及平台尚未验证。

1. 下载上面的完整 ZIP 并解压。GitHub 自动生成的 Source code 压缩包缺少两份英文词表。
2. 从小狼毫菜单打开「用户文件夹」，通常是 `%APPDATA%\Rime`。把现有配置备份到该目录之外。
3. 将解压后 **scheme 文件夹内的文件及 lua 子目录** 复制进用户文件夹。检查 `zhyrime_simp.schema.yaml` 和 `default.custom.yaml` 是否在同一层。已有 lua 文件夹时合并目录，保留其他脚本。若有同名文件，先核对差异。
4. 按下面的方法加入两套方案，再从小狼毫菜单选择「重新部署」。
5. 打开方案选单，选择「Zhy Rime · 简体」或「Zhy Rime · 臺灣正體」。原版常用 F4 或 Ctrl + 反引号，已改快捷键时用自己的设置。

### 在方案列表加入两个条目

**已有 `default.custom.yaml`** 时，在原 `patch` 下面的 `schema_list` 末尾加入以下两行。缩进与已有条目对齐。若已有 `"schema_list/+"`，追加到该列表即可。

```yaml
    - {schema: zhyrime_simp}
    - {schema: zhyrime_tw}
```

已有 `patch` 但没有方案列表时，在 `patch` 下添加下面的内容，沿用默认列表。

```yaml
  "schema_list/+":
    - {schema: zhyrime_simp}
    - {schema: zhyrime_tw}
```

**没有 `default.custom.yaml`** 时，可把 [示例](examples/default.custom.yaml.example) 复制到用户文件夹并改名为 `default.custom.yaml`。示例启用两个新方案与原版朙月拼音，需要其他方案时一并加入列表。

## 选词和切换

- 英文第一项保留原文。主键盘 1 至 9 选择当页对应项，没有对应项时输入数字。0 和小键盘数字直接输入。要在单词后输入任意数字，也可先按回车确认原文。
- Tab 选当前页第二项，不加空格。空格确认高亮项，持续英文会附加一个空格，临时英文不加。用方向键移动高亮。多页候选用 `=` 向后翻，第二页起用 `-` 往前翻。英文第一页的 `-` 可输入连字符。
- 中文已有拼音时，左 Shift 把拼写转为临时英文，右 Shift 确认中文并进入持续英文。持续英文再按一次 Shift 回中文。系统托盘图标可能不随这个开关变化。
- 中文半角输入数字再按句号，空格确认小数点，Tab 或再次按句号确认中文句号。反斜杠打开标点列表，反引号打开符号列表，接笔画可反查汉字。支持平翘舌和 n、l 后 u/v 模糊音。

## 英文学习与隐私

默认在本机学习。英文词频按确认次数调整，输入至少两个字符开始匹配。新词在同一次引擎运行中按相同拼写确认三次后收录。支持 3–32 个英文字母，也支持至少两个字母、可选连字符和 1–4 位尾随数字，总长最多 32。疑似误拼暂不自动收录。纠错会列出常见误拼和部分相差一个字母或相邻字母颠倒的候选，保留原文供选择。

学习库 `zhyrime_learn_v1.userdb` 保存英文词和计数，可能包含人名、术语等私人信息。脚本不联网。自行配置的同步或备份工具可能复制这些文件。已有 `custom_phrase.txt` 会参与候选，安装包不会覆盖它。

如不希望学习，在首次部署前把 [可选设置](examples/zhyrime.custom.yaml.example) 复制为用户目录下的 `zhyrime.custom.yaml`。示例关闭英文学习，保留纠错。也可以单独关闭纠错或调整每页候选数。关闭学习不会清除原记录。

## 停用与排查

切回其他方案，从方案列表移除新增的两项或恢复备份，再重新部署。按压缩包中的清单移出本次新增的同名文件，保留其他 Lua 脚本和个人词库。需要保留英文学习结果时请一并备份学习库。

看不到方案时先检查是否多套了一层 scheme 文件夹，以及 YAML 中是否重复写了 patch 或 schema_list。缺少英文候选时检查 `zhyrime_en.dict.yaml`、`lua/zhyrime_words.txt` 和三个 Lua 文件。自定义过的朙月拼音配置可能影响继承结果。

## 从源码构建和验证

在 Windows 的项目根目录使用 Python 3.10 以上版本。下列命令从 wordfreq 3.1.1 的发行文件提取英文数据，构建后用独立目录测试。若小狼毫不在默认安装位置，先将环境变量 `WEASEL_DIR` 设为含 rime.dll 和 data 目录的小狼毫安装目录。

```powershell
python -m pip install msgpack
python -m pip download wordfreq==3.1.1 --only-binary=:all: --no-deps -d local
python tools/build_words.py (Get-ChildItem local/wordfreq-3.1.1-*.whl).FullName
python tests/test_scheme.py
python tools/package.py
```

## 许可

原创代码和配置采用 [The Unlicense](LICENSE)。英文派生词表按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 分发，来源与改动见 [DATA.md](DATA.md)。

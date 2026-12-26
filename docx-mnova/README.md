# 从 Word 提取 Mnova 谱图

在本地读取 DOCX 里的嵌入对象，将每个 `MNOVA-CONTENTS` 数据流原样写入独立的 `.mnova` 文件。只需 Python 3.10 或更高版本，使用标准库。

在脚本所在目录运行以下命令。将 `sample.docx` 换成自己的文档路径，`spectra` 指定一个尚未创建的目录。

```sh
python extract.py sample.docx spectra
```

输出文件名沿用 Word 内部对象编号，例如 `object-001.mnova`。请在 Mnova 中查看实验类型。编号顺序可能与正文顺序不同。

工具只处理可信文档中按 `word/embeddings/oleObject数字.bin` 命名的复合文件。截图、外部链接和其他封装格式无法从中提取。遇到损坏的对象时，输出目录可能保留此前已提取的文件。

原始谱图可能包含样品信息、实验人员或仪器记录。公开数据前请单独检查这些字段。

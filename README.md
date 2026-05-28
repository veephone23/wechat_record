# WeChat Media Export Helper

批量导出微信聊天记录中的照片、视频，并根据发送人重命名分类。

## 功能

- 扫描媒体目录中的照片/视频文件。
- 通过映射文件（CSV/JSON）读取“文件名 -> 发送人”。
- 按发送人创建子目录。
- 重命名格式：`发送人_YYYYMMDD_HHMMSS_序号.扩展名`。

## 安装

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 映射文件格式

### CSV

包含以下列：

- `file_name`：原始文件名（带扩展名）
- `sender`：发送人
- `sent_at`：发送时间（可选，ISO 格式，如 `2026-05-28T10:11:12`）

示例：

```csv
file_name,sender,sent_at
IMG_0001.jpg,张三,2026-05-20T08:00:00
VID_0001.mp4,李四,2026-05-20T09:30:00
```

### JSON

```json
[
  {"file_name": "IMG_0001.jpg", "sender": "张三", "sent_at": "2026-05-20T08:00:00"}
]
```

## 使用

```bash
python export_wechat_media.py \
  --media-dir /path/to/wechat_media \
  --mapping /path/to/mapping.csv \
  --output-dir /path/to/output \
  --mode copy
```

参数：

- `--mode copy|move`：复制或移动文件（默认 `copy`）。
- `--include-unknown`：没有映射的文件也导出到 `未知发送人` 目录。


# 公网IP记录器

定时检查并记录主机公网IP变化的Python脚本。

## 功能特性

- 从整点/半点开始检查（每30分钟）
- IP变化时才记录，避免冗余日志
- 记录内容包含：主机名、公网IP、局域网IP、记录时间
- 低资源消耗，适合长期运行
- 多个公网IP API自动切换，提高可靠性

## 文件说明

```
iprecorder/
├── config.py          # 配置文件
├── ip_recorder.py     # 主程序脚本
└── README.md          # 使用说明
```

## 配置说明

编辑 `config.py` 修改配置：

```python
# 日志文件存放路径
LOG_DIR = "./logs"

# 日志文件名
LOG_FILENAME = "ip_record.log"

# 记录间隔（分钟）
RECORD_INTERVAL_MINUTES = 30
```

## 运行方式

### 直接运行
```bash
python ip_recorder.py
```

### 后台运行（Windows）
使用 `pythonw.exe` 或任务计划程序

### 后台运行（Linux/Mac）
```bash
nohup python ip_recorder.py > /dev/null 2>&1 &
```

### 使用 systemd 服务（Linux）
创建 `/etc/systemd/system/iprecorder.service`：

```ini
[Unit]
Description=IP Recorder Service
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/iprecorder
ExecStart=/usr/bin/python3 /path/to/iprecorder/ip_recorder.py
Restart=always

[Install]
WantedBy=multi-user.target
```

然后执行：
```bash
sudo systemctl daemon-reload
sudo systemctl enable iprecorder
sudo systemctl start iprecorder
```

## 日志示例

```
2024-03-06 12:00:00 | 主机名: my-pc | 公网IP: 123.45.67.89 | 局域网IP: 192.168.1.100
2024-03-06 18:00:00 | 主机名: my-pc | 公网IP: 98.76.54.32 | 局域网IP: 192.168.1.100
```

## 资源消耗

- CPU: 接近0%（大部分时间在sleep）
- 内存: 约5-10MB
- 网络请求: 每30分钟一次

## 停止运行

按 `Ctrl+C` 即可停止

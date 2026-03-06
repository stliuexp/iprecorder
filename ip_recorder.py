#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
公网IP记录器
功能：定时检查公网IP变化并记录到日志文件
"""

import os
import socket
import time
import logging
from datetime import datetime
import config


class IPRecorder:
    """IP记录器类"""

    # 获取公网IP的API服务列表（按优先级排序）
    PUBLIC_IP_APIS = [
        "https://api.ipify.org",
        "https://icanhazip.com",
        "https://ifconfig.me/ip",
    ]

    def __init__(self):
        """初始化记录器"""
        self.hostname = socket.gethostname()
        self.last_public_ip = None
        self._setup_logging()

    def _setup_logging(self):
        """设置日志记录"""
        # 确保日志目录存在
        os.makedirs(config.LOG_DIR, exist_ok=True)

        log_path = os.path.join(config.LOG_DIR, config.LOG_FILENAME)

        # 配置日志格式
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S',
            handlers=[
                logging.FileHandler(log_path, encoding='utf-8'),
            ]
        )

        self.logger = logging.getLogger(__name__)

    def get_public_ip(self):
        """获取公网IP地址"""
        import urllib.request
        import urllib.error

        for api_url in self.PUBLIC_IP_APIS:
            try:
                with urllib.request.urlopen(api_url, timeout=10) as response:
                    ip = response.read().decode('utf-8').strip()
                    if ip and self._is_valid_ip(ip):
                        return ip
            except (urllib.error.URLError, socket.timeout, Exception):
                continue

        self.logger.error(f"无法获取公网IP，所有API均失败")
        return None

    @staticmethod
    def _is_valid_ip(ip):
        """验证IP地址格式"""
        parts = ip.split('.')
        if len(parts) != 4:
            return False
        try:
            return all(0 <= int(part) <= 255 for part in parts)
        except ValueError:
            return False

    def get_local_ip(self):
        """获取局域网IP地址"""
        try:
            # 创建UDP套接字连接到外部地址，获取本机IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(2)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except Exception:
            # 回退方案：通过主机名获取
            try:
                return socket.gethostbyname(self.hostname)
            except Exception:
                return "未知"

    def record_ip_change(self, public_ip, local_ip):
        """记录IP变化"""
        record_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        timezone_info = time.tzname[time.daylight] if time.daylight >= 0 else time.tzname[0]
        log_message = f"主机名: {self.hostname} | 公网IP: {public_ip} | 局域网IP: {local_ip} | 时区: {timezone_info}"
        self.logger.info(log_message)
        print(f"[{record_time}] {log_message}")

    def wait_for_next_interval(self, interval_minutes):
        """等待下一个整点或半点，减少CPU使用"""
        now = datetime.now()
        current_minute = now.minute
        current_second = now.second

        # 计算到下一个30分钟对齐点的时间差（分钟）
        if current_minute < interval_minutes:
            wait_minutes = interval_minutes - current_minute
        else:
            wait_minutes = (interval_minutes * 2) - current_minute

        # 计算精确的等待时间（秒）
        wait_seconds = wait_minutes * 60 - current_second

        # 确保至少等待1秒
        if wait_seconds < 1:
            wait_seconds = 1

        print(f"下次检查将在 {wait_minutes} 分钟 {60 - current_second} 秒后...")
        time.sleep(wait_seconds)

    def run(self):
        """主运行循环"""
        first_run = True

        print(f"IP记录器启动，主机名: {self.hostname}")
        print(f"记录间隔: {config.RECORD_INTERVAL_MINUTES} 分钟")
        print(f"日志文件: {os.path.join(config.LOG_DIR, config.LOG_FILENAME)}")
        print("-" * 50)

        try:
            while True:
                # 第一次运行立即检查，后续等待到下一个时间间隔
                if not first_run:
                    self.wait_for_next_interval(config.RECORD_INTERVAL_MINUTES)

                # 获取IP地址
                public_ip = self.get_public_ip()
                local_ip = self.get_local_ip()

                if public_ip is None:
                    first_run = False
                    continue

                # 检查IP是否有变化
                if self.last_public_ip != public_ip:
                    self.record_ip_change(public_ip, local_ip)
                    self.last_public_ip = public_ip
                else:
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] IP未变化，跳过记录")

                first_run = False

        except KeyboardInterrupt:
            print("\nIP记录器已停止")
        except Exception as e:
            self.logger.error(f"运行出错: {e}")
            raise


def main():
    """入口函数"""
    recorder = IPRecorder()
    recorder.run()


if __name__ == "__main__":
    main()

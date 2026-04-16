"""Monitored cities: display metadata + coordinates for Open-Meteo."""

from typing import Any

# time_zone is passed to Open-Meteo for correct local calendar days in history charts
CITIES: list[dict[str, Any]] = [
    {"name": "北京", "en": "Beijing", "country": "中国", "lat": 39.9042, "lon": 116.4074, "time_zone": "Asia/Shanghai"},
    {"name": "上海", "en": "Shanghai", "country": "中国", "lat": 31.2304, "lon": 121.4737, "time_zone": "Asia/Shanghai"},
    {"name": "广州", "en": "Guangzhou", "country": "中国", "lat": 23.1291, "lon": 113.2644, "time_zone": "Asia/Shanghai"},
    {"name": "深圳", "en": "Shenzhen", "country": "中国", "lat": 22.5431, "lon": 114.0579, "time_zone": "Asia/Shanghai"},
    {"name": "成都", "en": "Chengdu", "country": "中国", "lat": 30.5728, "lon": 104.0668, "time_zone": "Asia/Shanghai"},
    {"name": "杭州", "en": "Hangzhou", "country": "中国", "lat": 30.2741, "lon": 120.1551, "time_zone": "Asia/Shanghai"},
    {"name": "武汉", "en": "Wuhan", "country": "中国", "lat": 30.5928, "lon": 114.3055, "time_zone": "Asia/Shanghai"},
    {"name": "南京", "en": "Nanjing", "country": "中国", "lat": 32.0603, "lon": 118.7969, "time_zone": "Asia/Shanghai"},
    {"name": "重庆", "en": "Chongqing", "country": "中国", "lat": 29.4316, "lon": 106.9123, "time_zone": "Asia/Shanghai"},
    {"name": "西安", "en": "Xi'an", "country": "中国", "lat": 34.3416, "lon": 108.9398, "time_zone": "Asia/Shanghai"},
    {"name": "天津", "en": "Tianjin", "country": "中国", "lat": 39.3434, "lon": 117.3616, "time_zone": "Asia/Shanghai"},
    {"name": "哈尔滨", "en": "Harbin", "country": "中国", "lat": 45.8038, "lon": 126.5350, "time_zone": "Asia/Shanghai"},
    {"name": "昆明", "en": "Kunming", "country": "中国", "lat": 25.0406, "lon": 102.7129, "time_zone": "Asia/Shanghai"},
    {"name": "拉萨", "en": "Lhasa", "country": "中国", "lat": 29.6500, "lon": 91.1000, "time_zone": "Asia/Shanghai"},
    {"name": "东京", "en": "Tokyo", "country": "日本", "lat": 35.6762, "lon": 139.6503, "time_zone": "Asia/Tokyo"},
    {"name": "首尔", "en": "Seoul", "country": "韩国", "lat": 37.5665, "lon": 126.9780, "time_zone": "Asia/Seoul"},
    {"name": "新德里", "en": "New Delhi", "country": "印度", "lat": 28.6139, "lon": 77.2090, "time_zone": "Asia/Kolkata"},
    {"name": "伦敦", "en": "London", "country": "英国", "lat": 51.5074, "lon": -0.1278, "time_zone": "Europe/London"},
    {"name": "纽约", "en": "New York", "country": "美国", "lat": 40.7128, "lon": -74.0060, "time_zone": "America/New_York"},
    {"name": "悉尼", "en": "Sydney", "country": "澳大利亚", "lat": -33.8688, "lon": 151.2093, "time_zone": "Australia/Sydney"},
]

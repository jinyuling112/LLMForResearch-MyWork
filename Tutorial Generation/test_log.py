import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("test_log.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("TestLogger")
logger.info("测试日志记录")
logger.error("测试错误日志")
print("测试日志已生成")
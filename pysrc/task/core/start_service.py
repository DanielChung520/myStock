#!/usr/bin/env python3
"""
純粹的任務管理服務啟動腳本
"""

import os
import sys
import argparse
import logging
from .api_server import app
from .celery_app_simple import celery_app

# 配置日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def start_api_server(host='0.0.0.0', port=5001, debug=False):
    """啟動API服務器"""
    logger.info(f"啟動任務管理API服務器: {host}:{port}")
    app.run(host=host, port=port, debug=debug)

def start_celery_worker(queue='default', concurrency=1):
    """啟動Celery Worker"""
    logger.info(f"啟動Celery Worker: 隊列={queue}, 並發數={concurrency}")
    
    # 設置環境變量
    os.environ['CELERY_WORKER_QUEUE'] = queue
    os.environ['CELERY_WORKER_CONCURRENCY'] = str(concurrency)
    
    # 啟動worker
    celery_app.worker_main([
        'worker',
        '--loglevel=info',
        f'--queues={queue}',
        f'--concurrency={concurrency}',
        '--hostname=worker@%h'
    ])

def start_celery_beat():
    """啟動Celery Beat調度器"""
    logger.info("啟動Celery Beat調度器")
    celery_app.start(['beat', '--loglevel=info'])

def start_flower(port=5555):
    """啟動Flower監控"""
    logger.info(f"啟動Flower監控: http://localhost:{port}")
    
    # 啟動Flower
    os.system(f'celery -A task.celery_app flower --port={port}')

def main():
    """主函數"""
    parser = argparse.ArgumentParser(description='任務管理服務啟動腳本')
    parser.add_argument('--mode', choices=['api', 'worker', 'beat', 'flower', 'all'], 
                       default='api', help='啟動模式')
    parser.add_argument('--host', default='0.0.0.0', help='API服務器主機')
    parser.add_argument('--port', type=int, default=5001, help='API服務器端口')
    parser.add_argument('--queue', default='default', help='Worker隊列')
    parser.add_argument('--concurrency', type=int, default=1, help='Worker並發數')
    parser.add_argument('--flower-port', type=int, default=5555, help='Flower端口')
    parser.add_argument('--debug', action='store_true', help='調試模式')
    
    args = parser.parse_args()
    
    try:
        if args.mode == 'api':
            start_api_server(args.host, args.port, args.debug)
        elif args.mode == 'worker':
            start_celery_worker(args.queue, args.concurrency)
        elif args.mode == 'beat':
            start_celery_beat()
        elif args.mode == 'flower':
            start_flower(args.flower_port)
        elif args.mode == 'all':
            logger.info("啟動所有服務...")
            # 這裡可以實現並行啟動所有服務
            # 目前先啟動API服務器
            start_api_server(args.host, args.port, args.debug)
            
    except KeyboardInterrupt:
        logger.info("服務被用戶中斷")
    except Exception as e:
        logger.error(f"啟動服務失敗: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main() 
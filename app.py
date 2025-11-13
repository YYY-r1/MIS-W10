#!/usr/bin/env python3
"""
Flask应用程序 - 数据展示前端
功能：
1. 连接SQLite数据库
2. 显示合并订单表
3. 显示地区汇总表
4. 支持自动更新
"""

from flask import Flask, render_template, jsonify
import sqlite3
import os
import time
from datetime import datetime

app = Flask(__name__)

# 数据库配置
DB_PATH = 'my_data.db'

class DatabaseManager:
    """数据库管理类"""
    
    def __init__(self, db_path):
        self.db_path = db_path
    
    def get_connection(self):
        """获取数据库连接"""
        return sqlite3.connect(self.db_path)
    
    def get_merged_orders(self):
        """获取合并订单数据"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM merged_orders")
            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchall()
            
            # 转换为字典列表
            orders = []
            for row in rows:
                order_dict = dict(zip(columns, row))
                orders.append(order_dict)
            
            return orders
        finally:
            conn.close()
    
    def get_summary_by_region(self):
        """获取地区汇总数据"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM summary_by_region")
            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchall()
            
            # 转换为字典列表
            summary = []
            for row in rows:
                summary_dict = dict(zip(columns, row))
                summary.append(summary_dict)
            
            return summary
        finally:
            conn.close()
    
    def get_database_info(self):
        """获取数据库信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 获取表信息
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [table[0] for table in cursor.fetchall()]
            
            # 获取记录数量
            orders_count = 0
            summary_count = 0
            
            if 'merged_orders' in tables:
                cursor.execute("SELECT COUNT(*) FROM merged_orders")
                orders_count = cursor.fetchone()[0]
            
            if 'summary_by_region' in tables:
                cursor.execute("SELECT COUNT(*) FROM summary_by_region")
                summary_count = cursor.fetchone()[0]
            
            return {
                'tables': tables,
                'orders_count': orders_count,
                'summary_count': summary_count,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        finally:
            conn.close()

# 创建数据库管理器实例
db_manager = DatabaseManager(DB_PATH)

@app.route('/')
def index():
    """主页面"""
    try:
        orders = db_manager.get_merged_orders()
        summary = db_manager.get_summary_by_region()
        db_info = db_manager.get_database_info()
        
        return render_template('index.html', 
                             orders=orders, 
                             summary=summary,
                             db_info=db_info)
    except Exception as e:
        return f"错误: {str(e)}", 500

@app.route('/api/orders')
def api_orders():
    """API接口 - 获取订单数据"""
    try:
        orders = db_manager.get_merged_orders()
        return jsonify({
            'success': True,
            'data': orders,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/summary')
def api_summary():
    """API接口 - 获取汇总数据"""
    try:
        summary = db_manager.get_summary_by_region()
        return jsonify({
            'success': True,
            'data': summary,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/db_info')
def api_db_info():
    """API接口 - 获取数据库信息"""
    try:
        db_info = db_manager.get_database_info()
        return jsonify({
            'success': True,
            'data': db_info,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/health')
def health_check():
    """健康检查接口"""
    try:
        # 测试数据库连接
        db_manager.get_database_info()
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'database': 'disconnected',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

if __name__ == '__main__':
    # 检查数据库文件是否存在
    if not os.path.exists(DB_PATH):
        print(f"警告: 数据库文件 {DB_PATH} 不存在")
        print("请先运行 clean_and_merge.py 生成数据库文件")
    
    print("启动Flask应用程序...")
    print("访问地址: http://localhost:5000")
    
    # 启动Flask应用
    app.run(debug=True, host='0.0.0.0', port=5000)
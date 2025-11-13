#!/usr/bin/env python3
"""
数据清理和合并脚本
功能：
1. 读取订单数据和客户数据
2. 清理重复数据
3. 转换金额为CNY
4. 合并数据
5. 写入SQLite数据库
6. 创建地区平均金额汇总表
"""

import pandas as pd
import sqlite3
from pathlib import Path
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 汇率转换率
EXCHANGE_RATES = {
    'USD': 6.9,
    'EUR': 7.5,
    'CNY': 1.0,
    'JPY': 0.05
}

class DataCleanerMerger:
    """数据清理和合并类"""
    
    def __init__(self, order_file=None, customer_file=None, db_path='merged_data.db'):
        """
        初始化
        
        Args:
            order_file: 订单数据文件路径
            customer_file: 客户数据文件路径
            db_path: 数据库文件路径
        """
        self.order_file = order_file
        self.customer_file = customer_file
        self.db_path = db_path
        self.orders_df = None
        self.customers_df = None
        self.merged_df = None
        
    def read_data_files(self):
        """读取数据文件"""
        logger.info("开始读取数据文件...")
        
        # 如果文件路径未提供，使用示例数据
        if self.order_file is None:
            logger.info("未提供订单文件，使用示例数据")
            self.orders_df = self._create_sample_orders()
        else:
            try:
                # 根据文件扩展名选择读取方式
                if self.order_file.endswith('.csv') or self.order_file.endswith('.txt'):
                    self.orders_df = pd.read_csv(self.order_file)
                elif self.order_file.endswith('.xlsx') or self.order_file.endswith('.xls'):
                    self.orders_df = pd.read_excel(self.order_file)
                else:
                    raise ValueError(f"不支持的文件格式: {self.order_file}")
                logger.info(f"成功读取订单数据，共 {len(self.orders_df)} 条记录")
            except Exception as e:
                logger.error(f"读取订单文件失败: {e}")
                raise
        
        if self.customer_file is None:
            logger.info("未提供客户文件，使用示例数据")
            self.customers_df = self._create_sample_customers()
        else:
            try:
                if self.customer_file.endswith('.csv') or self.customer_file.endswith('.txt'):
                    self.customers_df = pd.read_csv(self.customer_file)
                elif self.customer_file.endswith('.xlsx') or self.customer_file.endswith('.xls'):
                    self.customers_df = pd.read_excel(self.customer_file)
                else:
                    raise ValueError(f"不支持的文件格式: {self.customer_file}")
                logger.info(f"成功读取客户数据，共 {len(self.customers_df)} 条记录")
            except Exception as e:
                logger.error(f"读取客户文件失败: {e}")
                raise
    
    def clean_duplicates(self):
        """清理重复数据"""
        logger.info("开始清理重复数据...")
        
        # 清理订单数据重复
        if self.orders_df is not None:
            initial_count = len(self.orders_df)
            self.orders_df = self.orders_df.drop_duplicates()
            final_count = len(self.orders_df)
            logger.info(f"订单数据: 清理了 {initial_count - final_count} 条重复记录")
        
        # 清理客户数据重复
        if self.customers_df is not None:
            initial_count = len(self.customers_df)
            self.customers_df = self.customers_df.drop_duplicates()
            final_count = len(self.customers_df)
            logger.info(f"客户数据: 清理了 {initial_count - final_count} 条重复记录")
    
    def convert_amount_to_cny(self):
        """转换金额为CNY"""
        logger.info("开始转换金额为CNY...")
        
        if self.orders_df is None:
            logger.error("订单数据为空，无法转换金额")
            return
        
        # 检查必要的列是否存在
        required_columns = ['amount', 'currency']
        missing_columns = [col for col in required_columns if col not in self.orders_df.columns]
        
        if missing_columns:
            logger.error(f"缺少必要的列: {missing_columns}")
            return
        
        # 转换金额
        def convert_amount(row):
            amount = row['amount']
            currency = row['currency'].upper()
            
            if currency in EXCHANGE_RATES:
                return amount * EXCHANGE_RATES[currency]
            else:
                logger.warning(f"未知货币类型: {currency}")
                return amount  # 如果货币未知，返回原金额
        
        self.orders_df['amount_cny'] = self.orders_df.apply(convert_amount, axis=1)
        logger.info("金额转换完成")
    
    def merge_data(self):
        """合并订单和客户数据"""
        logger.info("开始合并数据...")
        
        if self.orders_df is None or self.customers_df is None:
            logger.error("订单数据或客户数据为空，无法合并")
            return
        
        # 检查customer_id列是否存在
        if 'customer_id' not in self.orders_df.columns:
            logger.error("订单数据中缺少customer_id列")
            return
        
        if 'customer_id' not in self.customers_df.columns:
            logger.error("客户数据中缺少customer_id列")
            return
        
        # 合并数据
        self.merged_df = pd.merge(
            self.orders_df, 
            self.customers_df, 
            on='customer_id', 
            how='inner'
        )
        
        logger.info(f"数据合并完成，共 {len(self.merged_df)} 条记录")
    
    def write_to_database(self):
        """写入SQLite数据库"""
        logger.info("开始写入数据库...")
        
        if self.merged_df is None:
            logger.error("合并数据为空，无法写入数据库")
            return
        
        try:
            # 连接数据库
            conn = sqlite3.connect(self.db_path)
            
            # 写入合并数据
            self.merged_df.to_sql('merged_orders', conn, if_exists='replace', index=False)
            logger.info(f"合并数据已写入表 'merged_orders'")
            
            # 创建汇总表：按地区计算平均CNY金额
            if 'region' in self.merged_df.columns and 'amount_cny' in self.merged_df.columns:
                summary_df = self.merged_df.groupby('region')['amount_cny'].agg(['mean', 'count']).reset_index()
                summary_df.columns = ['region', 'avg_amount_cny', 'order_count']
                summary_df.to_sql('summary_by_region', conn, if_exists='replace', index=False)
                logger.info("汇总表 'summary_by_region' 已创建")
            else:
                logger.warning("缺少region或amount_cny列，无法创建汇总表")
            
            conn.close()
            logger.info(f"数据已成功写入数据库: {self.db_path}")
            
        except Exception as e:
            logger.error(f"写入数据库失败: {e}")
            raise
    
    def create_summary_report(self):
        """创建汇总报告"""
        logger.info("创建汇总报告...")
        
        if self.merged_df is None:
            logger.error("合并数据为空，无法创建汇总报告")
            return
        
        print("\n=== 数据汇总报告 ===")
        print(f"总记录数: {len(self.merged_df)}")
        
        if 'amount_cny' in self.merged_df.columns:
            print(f"总CNY金额: {self.merged_df['amount_cny'].sum():.2f}")
            print(f"平均CNY金额: {self.merged_df['amount_cny'].mean():.2f}")
        
        if 'region' in self.merged_df.columns:
            print("\n按地区统计:")
            region_summary = self.merged_df.groupby('region').agg({
                'amount_cny': ['count', 'mean', 'sum']
            }).round(2)
            print(region_summary)
    
    def run_pipeline(self):
        """运行完整的数据处理流程"""
        logger.info("开始数据处理流程...")
        
        try:
            self.read_data_files()
            self.clean_duplicates()
            self.convert_amount_to_cny()
            self.merge_data()
            self.write_to_database()
            self.create_summary_report()
            
            logger.info("数据处理流程完成")
            
        except Exception as e:
            logger.error(f"数据处理流程失败: {e}")
            raise
    
    def _create_sample_orders(self):
        """创建示例订单数据"""
        sample_data = {
            'order_id': [1, 2, 3, 4, 5, 6],
            'customer_id': [101, 102, 101, 103, 104, 102],
            'amount': [100.0, 200.0, 150.0, 300.0, 250.0, 180.0],
            'currency': ['USD', 'EUR', 'CNY', 'JPY', 'USD', 'EUR'],
            'order_date': ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04', '2024-01-05', '2024-01-06']
        }
        return pd.DataFrame(sample_data)
    
    def _create_sample_customers(self):
        """创建示例客户数据"""
        sample_data = {
            'customer_id': [101, 102, 103, 104, 105],
            'customer_name': ['张三', '李四', '王五', '赵六', '钱七'],
            'region': ['华东', '华北', '华南', '华东', '西南'],
            'email': ['zhang@example.com', 'li@example.com', 'wang@example.com', 'zhao@example.com', 'qian@example.com']
        }
        return pd.DataFrame(sample_data)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='数据清理和合并脚本')
    parser.add_argument('--order-file', '-o', help='订单数据文件路径')
    parser.add_argument('--customer-file', '-c', help='客户数据文件路径')
    parser.add_argument('--db-path', '-d', default='merged_data.db', help='数据库文件路径')
    parser.add_argument('--log-level', '-l', default='INFO', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'], 
                       help='日志级别')
    
    args = parser.parse_args()
    
    # 设置日志级别
    logging.getLogger().setLevel(getattr(logging, args.log_level))
    
    # 创建并运行数据处理器
    cleaner = DataCleanerMerger(
        order_file=args.order_file,
        customer_file=args.customer_file,
        db_path=args.db_path
    )
    
    cleaner.run_pipeline()


if __name__ == "__main__":
    main()
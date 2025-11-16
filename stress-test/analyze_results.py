#!/usr/bin/env python3
"""
压力测试结果分析脚本
分析JMeter生成的结果文件，生成图表和报告
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 非GUI后端
import sys
import os
from datetime import datetime

def analyze_jmeter_results(jtl_file, output_dir='report'):
    """分析JMeter结果文件"""
    
    # 创建输出目录
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 读取JTL文件
    print(f"正在读取结果文件: {jtl_file}")
    df = pd.read_csv(jtl_file)
    
    # 基本统计信息
    print("\n=== 基本统计信息 ===")
    total_requests = len(df)
    success_requests = df['success'].sum()
    failed_requests = total_requests - success_requests
    success_rate = (success_requests / total_requests) * 100
    
    print(f"总请求数: {total_requests}")
    print(f"成功请求: {success_requests}")
    print(f"失败请求: {failed_requests}")
    print(f"成功率: {success_rate:.2f}%")
    
    # 响应时间统计
    print("\n=== 响应时间统计 (ms) ===")
    print(f"平均响应时间: {df['elapsed'].mean():.2f}")
    print(f"最小响应时间: {df['elapsed'].min():.2f}")
    print(f"最大响应时间: {df['elapsed'].max():.2f}")
    print(f"中位数响应时间: {df['elapsed'].median():.2f}")
    print(f"90百分位: {df['elapsed'].quantile(0.90):.2f}")
    print(f"95百分位: {df['elapsed'].quantile(0.95):.2f}")
    print(f"99百分位: {df['elapsed'].quantile(0.99):.2f}")
    
    # 按线程组分组统计
    print("\n=== 按负载级别统计 ===")
    grouped = df.groupby('label').agg({
        'elapsed': ['mean', 'min', 'max', 'median'],
        'success': 'sum'
    })
    print(grouped)
    
    # 生成图表
    print(f"\n正在生成图表到 {output_dir} 目录...")
    
    # 1. 响应时间分布直方图
    plt.figure(figsize=(10, 6))
    plt.hist(df['elapsed'], bins=50, edgecolor='black', alpha=0.7)
    plt.xlabel('响应时间 (ms)')
    plt.ylabel('请求数量')
    plt.title('响应时间分布')
    plt.grid(True, alpha=0.3)
    plt.savefig(f'{output_dir}/response_time_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 生成响应时间分布图")
    
    # 2. 随时间变化的响应时间
    df['timestamp'] = pd.to_datetime(df['timeStamp'], unit='ms')
    df_sorted = df.sort_values('timestamp')
    
    plt.figure(figsize=(12, 6))
    plt.plot(df_sorted['timestamp'], df_sorted['elapsed'], alpha=0.5, linewidth=0.5)
    plt.xlabel('时间')
    plt.ylabel('响应时间 (ms)')
    plt.title('响应时间时序图')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    plt.savefig(f'{output_dir}/response_time_over_time.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 生成响应时间时序图")
    
    # 3. 吞吐量分析
    df['minute'] = df['timestamp'].dt.floor('1min')
    throughput = df.groupby('minute').size()
    
    plt.figure(figsize=(12, 6))
    plt.plot(throughput.index, throughput.values, marker='o', linewidth=2)
    plt.xlabel('时间')
    plt.ylabel('每分钟请求数')
    plt.title('系统吞吐量')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    plt.savefig(f'{output_dir}/throughput.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 生成吞吐量图")
    
    # 4. 各类请求的平均响应时间对比
    label_stats = df.groupby('label')['elapsed'].mean().sort_values(ascending=False)
    
    plt.figure(figsize=(10, 6))
    label_stats.plot(kind='bar', color='skyblue', edgecolor='black')
    plt.xlabel('请求类型')
    plt.ylabel('平均响应时间 (ms)')
    plt.title('各类请求平均响应时间对比')
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')
    plt.savefig(f'{output_dir}/request_type_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 生成请求类型对比图")
    
    # 5. 成功率图表
    label_success = df.groupby('label')['success'].agg(['sum', 'count'])
    label_success['success_rate'] = (label_success['sum'] / label_success['count']) * 100
    
    plt.figure(figsize=(10, 6))
    label_success['success_rate'].plot(kind='bar', color='green', edgecolor='black')
    plt.xlabel('请求类型')
    plt.ylabel('成功率 (%)')
    plt.title('各类请求成功率')
    plt.xticks(rotation=45, ha='right')
    plt.ylim([0, 105])
    plt.grid(True, alpha=0.3, axis='y')
    plt.savefig(f'{output_dir}/success_rate.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 生成成功率图")
    
    # 6. 百分位响应时间对比
    percentiles = [50, 75, 90, 95, 99]
    percentile_values = [df['elapsed'].quantile(p/100) for p in percentiles]
    
    plt.figure(figsize=(10, 6))
    plt.bar(range(len(percentiles)), percentile_values, color='coral', edgecolor='black')
    plt.xlabel('百分位')
    plt.ylabel('响应时间 (ms)')
    plt.title('响应时间百分位分布')
    plt.xticks(range(len(percentiles)), [f'P{p}' for p in percentiles])
    plt.grid(True, alpha=0.3, axis='y')
    for i, v in enumerate(percentile_values):
        plt.text(i, v + max(percentile_values) * 0.02, f'{v:.0f}ms', ha='center')
    plt.savefig(f'{output_dir}/percentile_response_times.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 生成百分位响应时间图")
    
    # 生成HTML报告
    generate_html_report(df, output_dir, total_requests, success_rate, label_stats)
    
    print(f"\n✅ 分析完成！报告已生成到 {output_dir} 目录")
    print(f"   打开 {output_dir}/index.html 查看完整报告")

def generate_html_report(df, output_dir, total_requests, success_rate, label_stats):
    """生成HTML报告"""
    
    html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>知识卡片系统压力测试报告</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            background-color: #f5f7fa;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            margin-bottom: 10px;
            padding-bottom: 15px;
            border-bottom: 3px solid #409eff;
        }}
        .meta {{
            color: #666;
            margin-bottom: 30px;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .stat-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .stat-card.success {{
            background: linear-gradient(135deg, #667eea 0%, #409eff 100%);
        }}
        .stat-card.warning {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }}
        .stat-card h3 {{
            font-size: 14px;
            opacity: 0.9;
            margin-bottom: 10px;
        }}
        .stat-card .value {{
            font-size: 32px;
            font-weight: bold;
        }}
        .section {{
            margin-bottom: 40px;
        }}
        .section h2 {{
            color: #333;
            margin-bottom: 20px;
            padding-left: 10px;
            border-left: 4px solid #409eff;
        }}
        .chart {{
            margin-bottom: 30px;
            text-align: center;
        }}
        .chart img {{
            max-width: 100%;
            border: 1px solid #ddd;
            border-radius: 4px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .chart-title {{
            font-weight: bold;
            margin-bottom: 10px;
            color: #555;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #409eff;
            color: white;
            font-weight: 600;
        }}
        tr:hover {{
            background-color: #f5f7fa;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            color: #666;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 知识卡片系统压力测试报告</h1>
        <div class="meta">
            <p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p>测试场景: 低负载(10用户) + 中等负载(50用户) + 高负载(100用户)</p>
        </div>

        <div class="stats-grid">
            <div class="stat-card success">
                <h3>总请求数</h3>
                <div class="value">{total_requests:,}</div>
            </div>
            <div class="stat-card success">
                <h3>成功率</h3>
                <div class="value">{success_rate:.2f}%</div>
            </div>
            <div class="stat-card">
                <h3>平均响应时间</h3>
                <div class="value">{df['elapsed'].mean():.0f}ms</div>
            </div>
            <div class="stat-card warning">
                <h3>P95响应时间</h3>
                <div class="value">{df['elapsed'].quantile(0.95):.0f}ms</div>
            </div>
        </div>

        <div class="section">
            <h2>📈 性能分析图表</h2>
            
            <div class="chart">
                <div class="chart-title">响应时间分布</div>
                <img src="response_time_distribution.png" alt="响应时间分布">
            </div>

            <div class="chart">
                <div class="chart-title">响应时间时序图</div>
                <img src="response_time_over_time.png" alt="响应时间时序图">
            </div>

            <div class="chart">
                <div class="chart-title">系统吞吐量</div>
                <img src="throughput.png" alt="系统吞吐量">
            </div>

            <div class="chart">
                <div class="chart-title">各类请求响应时间对比</div>
                <img src="request_type_comparison.png" alt="请求类型对比">
            </div>

            <div class="chart">
                <div class="chart-title">各类请求成功率</div>
                <img src="success_rate.png" alt="成功率">
            </div>

            <div class="chart">
                <div class="chart-title">响应时间百分位分布</div>
                <img src="percentile_response_times.png" alt="百分位响应时间">
            </div>
        </div>

        <div class="section">
            <h2>📋 详细统计数据</h2>
            <table>
                <thead>
                    <tr>
                        <th>指标</th>
                        <th>数值</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>总请求数</td>
                        <td>{total_requests:,}</td>
                    </tr>
                    <tr>
                        <td>成功率</td>
                        <td>{success_rate:.2f}%</td>
                    </tr>
                    <tr>
                        <td>平均响应时间</td>
                        <td>{df['elapsed'].mean():.2f} ms</td>
                    </tr>
                    <tr>
                        <td>最小响应时间</td>
                        <td>{df['elapsed'].min():.2f} ms</td>
                    </tr>
                    <tr>
                        <td>最大响应时间</td>
                        <td>{df['elapsed'].max():.2f} ms</td>
                    </tr>
                    <tr>
                        <td>中位数(P50)</td>
                        <td>{df['elapsed'].quantile(0.50):.2f} ms</td>
                    </tr>
                    <tr>
                        <td>P90响应时间</td>
                        <td>{df['elapsed'].quantile(0.90):.2f} ms</td>
                    </tr>
                    <tr>
                        <td>P95响应时间</td>
                        <td>{df['elapsed'].quantile(0.95):.2f} ms</td>
                    </tr>
                    <tr>
                        <td>P99响应时间</td>
                        <td>{df['elapsed'].quantile(0.99):.2f} ms</td>
                    </tr>
                </tbody>
            </table>
        </div>

        <div class="footer">
            <p>知识卡片管理系统 v1.0 | 压力测试报告</p>
        </div>
    </div>
</body>
</html>
    """
    
    with open(f'{output_dir}/index.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print("✓ 生成HTML报告")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("使用方法: python analyze_results.py <jtl文件路径> [输出目录]")
        print("示例: python analyze_results.py results.jtl report")
        sys.exit(1)
    
    jtl_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else 'report'
    
    if not os.path.exists(jtl_file):
        print(f"错误: 找不到文件 {jtl_file}")
        sys.exit(1)
    
    analyze_jmeter_results(jtl_file, output_dir)

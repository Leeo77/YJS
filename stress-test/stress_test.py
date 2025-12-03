#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Knowledge Cards System Stress Test Script

Features:
- Comprehensive API stress testing
- Real-time performance monitoring
- Detailed test reports
- Visualization analysis

Author: Knowledge Cards Team
"""

import asyncio
import aiohttp
import time
import json
import statistics
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import argparse
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class TestResult:
    """Test result for a single request"""
    endpoint: str
    method: str
    status_code: int
    response_time: float
    success: bool
    error_message: Optional[str] = None
    timestamp: float = field(default_factory=time.time)

@dataclass
class TestConfig:
    """Test configuration"""
    base_url: str = "http://localhost:3000"  # Default localhost, can be changed via --url
    concurrent_users: int = 50
    test_duration: int = 60  # seconds
    ramp_up_time: int = 10   # seconds
    endpoints: List[Dict[str, Any]] = field(default_factory=list)

class StressTest:
    """Main stress test class"""
    
    def __init__(self, config: TestConfig):
        self.config = config
        self.results: List[TestResult] = []
        self.start_time = None
        self.auth_token = None
        
    async def authenticate(self, session: aiohttp.ClientSession) -> Optional[str]:
        """Get authentication token"""
        try:
            async with session.post(
                f"{self.config.base_url}/api/auth/login",
                json={"username": "demo", "password": "123456"},
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("token")
                else:
                    logger.error(f"Login failed: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Login error: {e}")
            return None
    
    async def make_request(self, session: aiohttp.ClientSession, endpoint: Dict[str, Any]) -> TestResult:
        """Execute a single request"""
        start_time = time.time()
        method = endpoint.get("method", "GET")
        url = f"{self.config.base_url}{endpoint['path']}"
        headers = endpoint.get("headers", {})
        
        # Add token if authentication is required
        if endpoint.get("auth_required", False) and self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        
        try:
            async with session.request(
                method,
                url,
                headers=headers,
                json=endpoint.get("data"),
                params=endpoint.get("params")
            ) as response:
                response_time = (time.time() - start_time) * 1000  # ms
                
                return TestResult(
                    endpoint=endpoint['name'],
                    method=method,
                    status_code=response.status,
                    response_time=response_time,
                    success=200 <= response.status < 300
                )
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            return TestResult(
                endpoint=endpoint['name'],
                method=method,
                status_code=0,
                response_time=response_time,
                success=False,
                error_message=str(e)
            )
    
    async def user_session(self, session: aiohttp.ClientSession, user_id: int):
        """Simulate a single user session"""
        # Get authentication token
        if not self.auth_token:
            self.auth_token = await self.authenticate(session)
        
        end_time = self.start_time + self.config.test_duration
        
        while time.time() < end_time:
            for endpoint in self.config.endpoints:
                if time.time() >= end_time:
                    break
                    
                result = await self.make_request(session, endpoint)
                self.results.append(result)
                
                # Random wait 1-3 seconds to simulate real user behavior
                await asyncio.sleep(np.random.uniform(1, 3))
    
    async def run_test(self):
        """Run stress test"""
        logger.info(f"Starting stress test - Concurrent users: {self.config.concurrent_users}, Duration: {self.config.test_duration}s")
        
        self.start_time = time.time()
        
        # Create session connector with optimized connection pool
        connector = aiohttp.TCPConnector(
            limit=self.config.concurrent_users * 2,
            limit_per_host=self.config.concurrent_users
        )
        
        async with aiohttp.ClientSession(
            connector=connector,
            timeout=aiohttp.ClientTimeout(total=30)
        ) as session:
            # First get global authentication token
            self.auth_token = await self.authenticate(session)
            if not self.auth_token:
                logger.error("Cannot get authentication token, test terminated")
                return
            
            logger.info(f"Authentication successful, creating {self.config.concurrent_users} concurrent users")
            
            # Create concurrent user tasks with gradual startup
            tasks = []
            for i in range(self.config.concurrent_users):
                # Gradual user startup
                await asyncio.sleep(self.config.ramp_up_time / self.config.concurrent_users)
                task = asyncio.create_task(self.user_session(session, i))
                tasks.append(task)
            
            # Wait for all tasks to complete
            await asyncio.gather(*tasks, return_exceptions=True)
        
        logger.info(f"Stress test completed, executed {len(self.results)} requests")
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate test report"""
        if not self.results:
            return {"error": "No test results"}
        
        # Statistics grouped by endpoint
        endpoint_stats = {}
        total_requests = len(self.results)
        successful_requests = sum(1 for r in self.results if r.success)
        failed_requests = total_requests - successful_requests
        
        response_times = [r.response_time for r in self.results]
        
        # Statistics by endpoint
        for result in self.results:
            endpoint = result.endpoint
            if endpoint not in endpoint_stats:
                endpoint_stats[endpoint] = {
                    'total': 0,
                    'success': 0,
                    'failed': 0,
                    'response_times': [],
                    'status_codes': {}
                }
            
            stats = endpoint_stats[endpoint]
            stats['total'] += 1
            if result.success:
                stats['success'] += 1
            else:
                stats['failed'] += 1
            stats['response_times'].append(result.response_time)
            
            code = str(result.status_code)
            stats['status_codes'][code] = stats['status_codes'].get(code, 0) + 1
        
        # Calculate statistical metrics
        for endpoint, stats in endpoint_stats.items():
            times = stats['response_times']
            if times:
                stats['avg_response_time'] = statistics.mean(times)
                stats['min_response_time'] = min(times)
                stats['max_response_time'] = max(times)
                stats['p95_response_time'] = np.percentile(times, 95)
                stats['p99_response_time'] = np.percentile(times, 99)
                stats['success_rate'] = (stats['success'] / stats['total']) * 100
        
        # 准备原始数据用于趋势分析
        raw_data = []
        for result in self.results:
            raw_data.append({
                'timestamp': result.timestamp,
                'relative_time': result.timestamp - self.start_time,
                'endpoint': result.endpoint,
                'method': result.method,
                'status_code': result.status_code,
                'response_time': result.response_time,
                'success': result.success,
                'error_message': result.error_message
            })
        
        return {
            'summary': {
                'total_requests': total_requests,
                'successful_requests': successful_requests,
                'failed_requests': failed_requests,
                'success_rate': (successful_requests / total_requests) * 100 if total_requests > 0 else 0,
                'avg_response_time': statistics.mean(response_times) if response_times else 0,
                'min_response_time': min(response_times) if response_times else 0,
                'max_response_time': max(response_times) if response_times else 0,
                'p95_response_time': np.percentile(response_times, 95) if response_times else 0,
                'p99_response_time': np.percentile(response_times, 99) if response_times else 0,
                'requests_per_second': total_requests / self.config.test_duration if self.config.test_duration > 0 else 0
            },
            'endpoints': endpoint_stats,
            'test_duration': self.config.test_duration,
            'concurrent_users': self.config.concurrent_users,
            'raw_data': raw_data,
            'test_config': {
                'base_url': self.config.base_url,
                'start_time': self.start_time,
                'ramp_up_time': self.config.ramp_up_time
            }
        }
    
    def create_visualizations(self, report: Dict[str, Any]):
        """Create visualization charts"""
        # Set font and style to avoid Chinese character display issues
        import matplotlib
        import warnings
        warnings.filterwarnings('ignore', category=UserWarning, module='matplotlib')
        
        # Use default font to avoid Chinese characters
        matplotlib.rcParams['font.family'] = 'DejaVu Sans'
        matplotlib.rcParams['axes.unicode_minus'] = False
        
        # Set modern style
        plt.style.use('default')
        sns.set_palette("husl")
        
        # Create main figure with improved layout
        fig, axes = plt.subplots(2, 3, figsize=(24, 14))
        fig.suptitle('Knowledge Cards System Stress Test Report', fontsize=20, fontweight='bold', y=0.98)
        
        # Color schemes
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
        
        # 1. Response time distribution with improved styling
        response_times = [r.response_time for r in self.results]
        axes[0, 0].hist(response_times, bins=min(50, len(response_times)//10), alpha=0.8, 
                       color='#3498db', edgecolor='white', linewidth=0.5)
        axes[0, 0].set_title('Response Time Distribution', fontsize=14, fontweight='bold', pad=15)
        axes[0, 0].set_xlabel('Response Time (ms)', fontsize=12)
        axes[0, 0].set_ylabel('Request Count', fontsize=12)
        
        mean_time = np.mean(response_times)
        p95_time = np.percentile(response_times, 95)
        axes[0, 0].axvline(mean_time, color='#e74c3c', linestyle='--', linewidth=2, 
                          label=f'Mean: {mean_time:.1f}ms')
        axes[0, 0].axvline(p95_time, color='#f39c12', linestyle='--', linewidth=2, 
                          label=f'P95: {p95_time:.1f}ms')
        axes[0, 0].legend(frameon=True, fancybox=True, shadow=True)
        axes[0, 0].grid(True, alpha=0.3)
        
        # 2. Success rate comparison with gradient colors
        endpoints = list(report['endpoints'].keys())
        success_rates = [report['endpoints'][ep]['success_rate'] for ep in endpoints]
        
        # Create gradient colors based on success rate
        bar_colors = [plt.cm.RdYlGn(rate/100) for rate in success_rates]
        
        bars = axes[0, 1].bar(range(len(endpoints)), success_rates, color=bar_colors, 
                             edgecolor='white', linewidth=1)
        axes[0, 1].set_title('Success Rate by Endpoint', fontsize=14, fontweight='bold', pad=15)
        axes[0, 1].set_xlabel('Endpoint', fontsize=12)
        axes[0, 1].set_ylabel('Success Rate (%)', fontsize=12)
        axes[0, 1].set_xticks(range(len(endpoints)))
        axes[0, 1].set_xticklabels(endpoints, rotation=45, ha='right', fontsize=10)
        axes[0, 1].set_ylim(0, 105)
        axes[0, 1].grid(True, alpha=0.3, axis='y')
        
        # Add values on bars with better positioning
        for i, bar in enumerate(bars):
            height = bar.get_height()
            axes[0, 1].text(bar.get_x() + bar.get_width()/2., height + 1,
                           f'{height:.1f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        # 3. Average response time comparison with color coding
        avg_times = [report['endpoints'][ep]['avg_response_time'] for ep in endpoints]
        max_time = max(avg_times) if avg_times else 1
        bar_colors = [plt.cm.YlOrRd(time/max_time) for time in avg_times]
        
        bars = axes[0, 2].bar(range(len(endpoints)), avg_times, color=bar_colors, 
                             edgecolor='white', linewidth=1)
        axes[0, 2].set_title('Average Response Time by Endpoint', fontsize=14, fontweight='bold', pad=15)
        axes[0, 2].set_xlabel('Endpoint', fontsize=12)
        axes[0, 2].set_ylabel('Average Response Time (ms)', fontsize=12)
        axes[0, 2].set_xticks(range(len(endpoints)))
        axes[0, 2].set_xticklabels(endpoints, rotation=45, ha='right', fontsize=10)
        axes[0, 2].grid(True, alpha=0.3, axis='y')
        
        # Add values on bars
        for i, bar in enumerate(bars):
            height = bar.get_height()
            axes[0, 2].text(bar.get_x() + bar.get_width()/2., height + height*0.02,
                           f'{height:.1f}ms', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        # 4. Simplified overview trend (aggregated by time windows)
        df = pd.DataFrame([(r.timestamp - self.start_time, r.response_time, r.endpoint) 
                          for r in self.results], 
                         columns=['time', 'response_time', 'endpoint'])
        
        # Create time windows for aggregation
        window_size = max(1, self.config.test_duration // 20)  # 20 time windows
        time_windows = np.arange(0, self.config.test_duration + window_size, window_size)
        
        # Aggregate response times by time windows
        window_avg_times = []
        window_centers = []
        
        for i in range(len(time_windows) - 1):
            window_start = time_windows[i]
            window_end = time_windows[i + 1]
            window_data = df[(df['time'] >= window_start) & (df['time'] < window_end)]
            
            if not window_data.empty:
                window_avg_times.append(window_data['response_time'].mean())
                window_centers.append((window_start + window_end) / 2)
        
        if window_avg_times:
            axes[1, 0].plot(window_centers, window_avg_times, marker='o', linewidth=3, 
                           markersize=6, color='#e74c3c', markerfacecolor='white', 
                           markeredgewidth=2, label='Average Response Time')
            
            # Add smooth trend line
            if len(window_centers) > 3:
                z = np.polyfit(window_centers, window_avg_times, 2)
                p = np.poly1d(z)
                trend_x = np.linspace(min(window_centers), max(window_centers), 100)
                axes[1, 0].plot(trend_x, p(trend_x), '--', alpha=0.7, color='#3498db', 
                               linewidth=2, label='Trend Line')
        
        axes[1, 0].set_title('Response Time Trend (Aggregated)', fontsize=14, fontweight='bold', pad=15)
        axes[1, 0].set_xlabel('Time (seconds)', fontsize=12)
        axes[1, 0].set_ylabel('Response Time (ms)', fontsize=12)
        axes[1, 0].legend(frameon=True, fancybox=True, shadow=True)
        axes[1, 0].grid(True, alpha=0.3)
        
        # 5. Status code distribution with better styling
        status_codes = {}
        for result in self.results:
            code = str(result.status_code)
            status_codes[code] = status_codes.get(code, 0) + 1
        
        codes = list(status_codes.keys())
        counts = list(status_codes.values())
        
        # Define colors for different status code ranges
        color_map = {
            '2': '#2ecc71',  # Success - Green
            '4': '#f39c12',  # Client Error - Orange
            '5': '#e74c3c',  # Server Error - Red
            '0': '#95a5a6'   # Network Error - Gray
        }
        pie_colors = [color_map.get(code[0], '#34495e') for code in codes]
        
        wedges, texts, autotexts = axes[1, 1].pie(counts, labels=codes, autopct='%1.1f%%', 
                                                 colors=pie_colors, startangle=90,
                                                 textprops={'fontsize': 11, 'fontweight': 'bold'})
        axes[1, 1].set_title('HTTP Status Code Distribution', fontsize=14, fontweight='bold', pad=15)
        
        # 6. Enhanced performance metrics summary
        axes[1, 2].axis('off')
        summary = report['summary']
        
        # Create a more detailed and formatted summary
        summary_text = f"""Performance Summary

📊 Request Statistics:
   • Total Requests: {summary['total_requests']:,}
   • Successful: {summary['successful_requests']:,} ({summary['success_rate']:.1f}%)
   • Failed: {summary['failed_requests']:,}

⏱️ Response Time Metrics:
   • Average: {summary['avg_response_time']:.1f} ms
   • P95: {summary['p95_response_time']:.1f} ms
   • P99: {summary['p99_response_time']:.1f} ms
   • Min: {summary['min_response_time']:.1f} ms
   • Max: {summary['max_response_time']:.1f} ms

🚀 Performance:
   • Requests/sec: {summary['requests_per_second']:.1f}
   • Concurrent Users: {report['concurrent_users']}
   • Test Duration: {report['test_duration']}s"""
        
        axes[1, 2].text(0.05, 0.95, summary_text, transform=axes[1, 2].transAxes, 
                        fontsize=11, verticalalignment='top', fontfamily='monospace',
                        bbox=dict(boxstyle='round,pad=1', facecolor='#ecf0f1', alpha=0.9, 
                                 edgecolor='#bdc3c7', linewidth=1))
        
        plt.tight_layout(rect=[0, 0.02, 1, 0.96])
        
        # Save main chart
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plt.savefig(f'test_report_{timestamp}.png', dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        logger.info(f"Main visualization report saved: test_report_{timestamp}.png")
        
        plt.show()
        
        # Create separate detailed response time trend chart
        self.create_detailed_trend_chart(report, timestamp)
    
    def create_detailed_trend_chart(self, report: Dict[str, Any], timestamp: str):
        """Create detailed response time trend chart"""
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 12))
        fig.suptitle('Detailed Response Time Trend Analysis', fontsize=18, fontweight='bold')
        
        # Prepare data
        df = pd.DataFrame([(r.timestamp - self.start_time, r.response_time, r.endpoint, r.success) 
                          for r in self.results], 
                         columns=['time', 'response_time', 'endpoint', 'success'])
        
        endpoints = list(report['endpoints'].keys())
        colors = plt.cm.Set3(np.linspace(0, 1, len(endpoints)))
        
        # 1. Individual endpoint trends with sampling for large datasets
        max_points_per_endpoint = 1000  # Limit points for readability
        
        for i, endpoint in enumerate(endpoints):
            endpoint_data = df[df['endpoint'] == endpoint].copy()
            
            if not endpoint_data.empty:
                # Sample data if too many points
                if len(endpoint_data) > max_points_per_endpoint:
                    endpoint_data = endpoint_data.sample(n=max_points_per_endpoint).sort_values('time')
                
                # Plot successful requests
                success_data = endpoint_data[endpoint_data['success'] == True]
                if not success_data.empty:
                    ax1.scatter(success_data['time'], success_data['response_time'], 
                              label=f'{endpoint} (Success)', alpha=0.6, s=20, c=[colors[i]])
                
                # Plot failed requests with different marker
                failed_data = endpoint_data[endpoint_data['success'] == False]
                if not failed_data.empty:
                    ax1.scatter(failed_data['time'], failed_data['response_time'], 
                              label=f'{endpoint} (Failed)', alpha=0.8, s=30, 
                              marker='x', c='red', linewidths=2)
        
        ax1.set_title('Response Time by Endpoint Over Time', fontsize=14, fontweight='bold', pad=15)
        ax1.set_xlabel('Time (seconds)', fontsize=12)
        ax1.set_ylabel('Response Time (ms)', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=10)
        
        # 2. Statistical trend with confidence intervals
        # Create time windows for statistical analysis
        window_size = max(1, self.config.test_duration // 50)  # 50 time windows for smoother curve
        time_windows = np.arange(0, self.config.test_duration + window_size, window_size)
        
        window_means = []
        window_stds = []
        window_centers = []
        window_p95s = []
        
        for i in range(len(time_windows) - 1):
            window_start = time_windows[i]
            window_end = time_windows[i + 1]
            window_data = df[(df['time'] >= window_start) & (df['time'] < window_end) & (df['success'] == True)]
            
            if len(window_data) >= 3:  # Ensure enough data points for statistics
                window_means.append(window_data['response_time'].mean())
                window_stds.append(window_data['response_time'].std())
                window_p95s.append(window_data['response_time'].quantile(0.95))
                window_centers.append((window_start + window_end) / 2)
        
        if window_means:
            window_means = np.array(window_means)
            window_stds = np.array(window_stds)
            window_centers = np.array(window_centers)
            window_p95s = np.array(window_p95s)
            
            # Plot mean with confidence interval
            ax2.plot(window_centers, window_means, color='#2c3e50', linewidth=3, 
                    label='Mean Response Time', marker='o', markersize=4)
            
            # Add confidence interval (mean ± std)
            ax2.fill_between(window_centers, 
                           np.maximum(0, window_means - window_stds), 
                           window_means + window_stds, 
                           alpha=0.3, color='#3498db', label='±1σ Confidence Interval')
            
            # Plot P95 line
            ax2.plot(window_centers, window_p95s, color='#e74c3c', linewidth=2, 
                    linestyle='--', label='P95 Response Time', marker='^', markersize=4)
            
            # Add trend analysis
            if len(window_centers) > 5:
                # Linear trend for mean
                z_mean = np.polyfit(window_centers, window_means, 1)
                trend_line = np.poly1d(z_mean)
                ax2.plot(window_centers, trend_line(window_centers), 
                        color='#f39c12', linewidth=2, alpha=0.8, 
                        label=f'Trend (slope: {z_mean[0]:.2f} ms/s)')
        
        ax2.set_title('Statistical Response Time Analysis', fontsize=14, fontweight='bold', pad=15)
        ax2.set_xlabel('Time (seconds)', fontsize=12)
        ax2.set_ylabel('Response Time (ms)', fontsize=12)
        ax2.grid(True, alpha=0.3)
        ax2.legend(fontsize=11, frameon=True, fancybox=True, shadow=True)
        
        # Add performance annotations
        if window_means.size > 0:
            max_mean_idx = np.argmax(window_means)
            min_mean_idx = np.argmin(window_means)
            
            # Annotate max response time
            ax2.annotate(f'Peak: {window_means[max_mean_idx]:.1f}ms\nat {window_centers[max_mean_idx]:.1f}s',
                        xy=(window_centers[max_mean_idx], window_means[max_mean_idx]),
                        xytext=(10, 10), textcoords='offset points',
                        bbox=dict(boxstyle='round,pad=0.3', facecolor='#e74c3c', alpha=0.7),
                        arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'),
                        fontsize=10, color='white', fontweight='bold')
            
            # Annotate min response time
            ax2.annotate(f'Best: {window_means[min_mean_idx]:.1f}ms\nat {window_centers[min_mean_idx]:.1f}s',
                        xy=(window_centers[min_mean_idx], window_means[min_mean_idx]),
                        xytext=(10, -20), textcoords='offset points',
                        bbox=dict(boxstyle='round,pad=0.3', facecolor='#2ecc71', alpha=0.7),
                        arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'),
                        fontsize=10, color='white', fontweight='bold')
        
        plt.tight_layout()
        
        # Save detailed trend chart
        plt.savefig(f'detailed_trend_{timestamp}.png', dpi=300, bbox_inches='tight',
                   facecolor='white', edgecolor='none')
        logger.info(f"Detailed trend chart saved: detailed_trend_{timestamp}.png")
        
        plt.show()

def get_test_endpoints() -> List[Dict[str, Any]]:
    """Get test endpoint configuration"""
    return [
        {
            "name": "User Login",
            "path": "/api/auth/login",
            "method": "POST",
            "data": {"username": "demo", "password": "123456"},
            "headers": {"Content-Type": "application/json"}
        },
        {
            "name": "Get User Info",
            "path": "/api/auth/me",
            "method": "GET",
            "auth_required": True
        },
        {
            "name": "Get Cards List",
            "path": "/api/cards",
            "method": "GET",
            "params": {"page": 1, "limit": 8},
            "auth_required": True
        },
        {
            "name": "Get Tags List",
            "path": "/api/tags",
            "method": "GET",
            "auth_required": True
        },
        {
            "name": "Search Cards",
            "path": "/api/search",
            "method": "GET",
            "params": {"q": "test", "type": "cards"},
            "auth_required": True
        },
        {
            "name": "Health Check",
            "path": "/health",
            "method": "GET"
        }
    ]

async def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Knowledge Cards System Stress Test')
    parser.add_argument('--users', '-u', type=int, default=20, help='Concurrent users (default: 20)')
    parser.add_argument('--duration', '-d', type=int, default=60, help='Test duration in seconds (default: 60)')
    parser.add_argument('--url', type=str, default='http://localhost:3000', help='Server URL (e.g.: http://YOUR_PUBLIC_IP:3000)')
    parser.add_argument('--ramp-up', type=int, default=5, help='Ramp-up time in seconds (default: 5)')
    
    args = parser.parse_args()
    
    # Create test configuration
    config = TestConfig(
        base_url='http://localhost:3000',
        concurrent_users=args.users,
        test_duration=args.duration,
        ramp_up_time=args.ramp_up,
        endpoints=get_test_endpoints()
    )
    
    config_ = TestConfig(
        base_url=args.url,
        concurrent_users=args.users,
        test_duration=args.duration,
        ramp_up_time=args.ramp_up,
        endpoints=get_test_endpoints()
    )

    logger.info(f"Test configuration: {config}")
    
    # Create and run stress test
    stress_test = StressTest(config)
    
    try:
        await stress_test.run_test()
        
        # Generate report
        report = stress_test.generate_report()
        
        # Save JSON report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        with open(f'test_report_{timestamp}.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Test report saved: test_report_{timestamp}.json")
        
        # Create visualizations
        stress_test.create_visualizations(report)
        
        # Print summary report
        print("\n" + "="*60)
        print("Stress Test Completed - Summary Report")
        print("="*60)
        summary = report['summary']
        print(f"Total Requests: {summary['total_requests']:,}")
        print(f"Success Rate: {summary['success_rate']:.2f}%")
        print(f"Average Response Time: {summary['avg_response_time']:.2f} ms")
        print(f"P95 Response Time: {summary['p95_response_time']:.2f} ms")
        print(f"Requests/sec: {summary['requests_per_second']:.2f}")
        print("="*60)
        
    except KeyboardInterrupt:
        logger.info("Test interrupted by user")
    except Exception as e:
        logger.error(f"Error occurred during test: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
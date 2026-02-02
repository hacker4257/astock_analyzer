"""
交互层 - Rich美化界面
使用Rich库实现美观的终端界面
"""

from typing import Dict, Any, List, Optional
import pandas as pd
from datetime import datetime
import logging

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.layout import Layout
    from rich.text import Text
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich.prompt import Prompt, Confirm
    from rich.style import Style
    from rich import box
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    print("提示: 安装rich库可获得更好的显示效果: pip install rich")

logger = logging.getLogger(__name__)


class RichUI:
    """Rich美化界面"""

    def __init__(self):
        if RICH_AVAILABLE:
            self.console = Console()
        else:
            self.console = None

        # 颜色配置
        self.colors = {
            'up': 'red',        # 上涨红色
            'down': 'green',    # 下跌绿色
            'neutral': 'white',
            'warning': 'yellow',
            'danger': 'bold red',
            'success': 'bold green',
            'info': 'cyan',
            'header': 'bold magenta'
        }

    def print(self, message: str, style: str = None):
        """打印消息"""
        if self.console:
            self.console.print(message, style=style)
        else:
            print(message)

    def print_title(self, title: str):
        """打印标题"""
        if self.console:
            self.console.print(f"\n[bold cyan]{'='*60}[/bold cyan]")
            self.console.print(f"[bold white]  {title}[/bold white]")
            self.console.print(f"[bold cyan]{'='*60}[/bold cyan]\n")
        else:
            print(f"\n{'='*60}")
            print(f"  {title}")
            print(f"{'='*60}\n")

    def print_subtitle(self, subtitle: str):
        """打印副标题"""
        if self.console:
            self.console.print(f"\n[bold yellow]>>> {subtitle}[/bold yellow]")
        else:
            print(f"\n>>> {subtitle}")

    def print_panel(self, content: str, title: str = None, style: str = "cyan"):
        """打印面板"""
        if self.console:
            panel = Panel(content, title=title, border_style=style)
            self.console.print(panel)
        else:
            if title:
                print(f"\n--- {title} ---")
            print(content)

    def print_stock_table(self, df: pd.DataFrame, title: str = "股票列表"):
        """打印股票表格"""
        if df.empty:
            self.print("[yellow]暂无数据[/yellow]" if self.console else "暂无数据")
            return

        if self.console:
            table = Table(title=title, box=box.ROUNDED, show_header=True, header_style="bold magenta")

            # 添加列
            columns = {
                'symbol': '代码',
                'name': '名称',
                'price': '现价',
                'pct_change': '涨跌幅',
                'volume': '成交量',
                'amount': '成交额',
                'turnover_rate': '换手率',
                'pe_ttm': 'PE',
                'pb': 'PB',
                'total_score': '评分',
                'signal': '信号',
                'total_risk': '风险值',
                'risk_level': '风险等级'
            }

            for col in df.columns:
                if col in columns:
                    table.add_column(columns[col], justify="right" if col in ['price', 'pct_change', 'volume', 'amount', 'turnover_rate', 'pe_ttm', 'pb', 'total_score', 'total_risk'] else "left")

            # 添加行
            for _, row in df.iterrows():
                row_data = []
                for col in df.columns:
                    if col not in columns:
                        continue

                    value = row[col]

                    # 格式化涨跌幅
                    if col == 'pct_change':
                        try:
                            val = float(value)
                            color = self.colors['up'] if val > 0 else (self.colors['down'] if val < 0 else self.colors['neutral'])
                            row_data.append(f"[{color}]{val:+.2f}%[/{color}]")
                        except (ValueError, TypeError):
                            row_data.append(str(value))

                    # 格式化价格
                    elif col == 'price':
                        try:
                            row_data.append(f"{float(value):.2f}")
                        except (ValueError, TypeError):
                            row_data.append(str(value))

                    # 格式化成交额（亿）
                    elif col == 'amount':
                        try:
                            val = float(value) / 100000000
                            row_data.append(f"{val:.2f}亿")
                        except (ValueError, TypeError):
                            row_data.append(str(value))

                    # 格式化评分
                    elif col == 'total_score':
                        try:
                            val = float(value)
                            color = 'green' if val >= 70 else ('yellow' if val >= 50 else 'red')
                            row_data.append(f"[{color}]{val:.1f}[/{color}]")
                        except (ValueError, TypeError):
                            row_data.append(str(value))

                    # 格式化风险值
                    elif col == 'total_risk':
                        try:
                            val = float(value)
                            color = 'red' if val >= 60 else ('yellow' if val >= 40 else 'green')
                            row_data.append(f"[{color}]{val:.1f}[/{color}]")
                        except (ValueError, TypeError):
                            row_data.append(str(value))

                    # 格式化信号
                    elif col == 'signal':
                        signal = str(value)
                        if '买入' in signal or '推荐' in signal:
                            row_data.append(f"[green]{signal}[/green]")
                        elif '卖出' in signal or '不' in signal:
                            row_data.append(f"[red]{signal}[/red]")
                        else:
                            row_data.append(signal)

                    # 格式化风险等级
                    elif col == 'risk_level':
                        level = str(value)
                        if '高' in level:
                            row_data.append(f"[red]{level}[/red]")
                        elif '中' in level:
                            row_data.append(f"[yellow]{level}[/yellow]")
                        else:
                            row_data.append(f"[green]{level}[/green]")

                    else:
                        row_data.append(str(value) if pd.notna(value) else '-')

                table.add_row(*row_data)

            self.console.print(table)
        else:
            # 简单打印
            print(f"\n{title}")
            print("-" * 80)
            print(df.to_string(index=False))

    def print_analysis_result(self, result: Dict[str, Any], title: str = "分析结果"):
        """打印分析结果"""
        if self.console:
            # 创建面板内容
            content = []

            if 'symbol' in result:
                content.append(f"[bold]股票代码:[/bold] {result['symbol']}")
            if 'name' in result:
                content.append(f"[bold]股票名称:[/bold] {result['name']}")
            if 'price' in result:
                content.append(f"[bold]当前价格:[/bold] {result['price']:.2f}")

            if 'total_score' in result:
                score = result['total_score']
                color = 'green' if score >= 70 else ('yellow' if score >= 50 else 'red')
                content.append(f"[bold]综合评分:[/bold] [{color}]{score:.1f}[/{color}]")

            if 'total_risk' in result:
                risk = result['total_risk']
                color = 'red' if risk >= 60 else ('yellow' if risk >= 40 else 'green')
                content.append(f"[bold]风险评分:[/bold] [{color}]{risk:.1f}[/{color}]")

            if 'signal' in result:
                signal = result['signal']
                if '买入' in signal or '推荐' in signal:
                    content.append(f"[bold]交易信号:[/bold] [green]{signal}[/green]")
                elif '卖出' in signal or '不' in signal:
                    content.append(f"[bold]交易信号:[/bold] [red]{signal}[/red]")
                else:
                    content.append(f"[bold]交易信号:[/bold] {signal}")

            if 'risk_level' in result:
                level = result['risk_level']
                if '高' in level:
                    content.append(f"[bold]风险等级:[/bold] [red]{level}[/red]")
                elif '中' in level:
                    content.append(f"[bold]风险等级:[/bold] [yellow]{level}[/yellow]")
                else:
                    content.append(f"[bold]风险等级:[/bold] [green]{level}[/green]")

            # 评分详情
            if 'scores' in result:
                content.append("\n[bold cyan]评分详情:[/bold cyan]")
                for key, value in result['scores'].items():
                    content.append(f"  - {key}: {value:.1f}")

            if 'risk_scores' in result:
                content.append("\n[bold cyan]风险详情:[/bold cyan]")
                for key, value in result['risk_scores'].items():
                    content.append(f"  - {key}: {value:.1f}")

            # 原因/警告
            if 'reasons' in result and result['reasons']:
                content.append("\n[bold cyan]分析原因:[/bold cyan]")
                for reason in result['reasons'][:5]:
                    content.append(f"  [green]✓[/green] {reason}")

            if 'warnings' in result and result['warnings']:
                content.append("\n[bold yellow]风险警告:[/bold yellow]")
                for warning in result['warnings'][:5]:
                    content.append(f"  [red]![/red] {warning}")

            if 'suggestions' in result and result['suggestions']:
                content.append("\n[bold cyan]操作建议:[/bold cyan]")
                for suggestion in result['suggestions']:
                    content.append(f"  [blue]→[/blue] {suggestion}")

            panel = Panel("\n".join(content), title=title, border_style="cyan")
            self.console.print(panel)
        else:
            print(f"\n{title}")
            print("-" * 40)
            for key, value in result.items():
                print(f"{key}: {value}")

    def print_summary(self, summary: Dict[str, Any], title: str = "摘要"):
        """打印摘要信息"""
        if self.console:
            content = []
            for key, value in summary.items():
                if isinstance(value, dict):
                    content.append(f"[bold]{key}:[/bold]")
                    for k, v in value.items():
                        content.append(f"  - {k}: {v}")
                elif isinstance(value, list):
                    content.append(f"[bold]{key}:[/bold] {len(value)}项")
                else:
                    content.append(f"[bold]{key}:[/bold] {value}")

            panel = Panel("\n".join(content), title=title, border_style="blue")
            self.console.print(panel)
        else:
            print(f"\n{title}")
            print("-" * 40)
            for key, value in summary.items():
                print(f"{key}: {value}")

    def print_menu(self, options: List[Dict[str, str]], title: str = "功能菜单"):
        """打印菜单"""
        if self.console:
            table = Table(title=title, box=box.ROUNDED, show_header=True, header_style="bold magenta")
            table.add_column("序号", justify="center", style="cyan")
            table.add_column("功能", style="white")
            table.add_column("说明", style="dim")

            for i, opt in enumerate(options, 1):
                table.add_row(str(i), opt.get('name', ''), opt.get('description', ''))

            self.console.print(table)
        else:
            print(f"\n{title}")
            print("-" * 40)
            for i, opt in enumerate(options, 1):
                print(f"{i}. {opt.get('name', '')} - {opt.get('description', '')}")

    def get_input(self, prompt: str, default: str = None) -> str:
        """获取用户输入"""
        if self.console:
            return Prompt.ask(prompt, default=default)
        else:
            if default:
                result = input(f"{prompt} [{default}]: ")
                return result if result else default
            return input(f"{prompt}: ")

    def confirm(self, message: str, default: bool = True) -> bool:
        """确认对话框"""
        if self.console:
            return Confirm.ask(message, default=default)
        else:
            result = input(f"{message} [{'Y/n' if default else 'y/N'}]: ").lower()
            if not result:
                return default
            return result in ['y', 'yes']

    def show_progress(self, description: str = "处理中"):
        """显示进度条"""
        if self.console:
            return Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=self.console
            )
        return None

    def print_error(self, message: str):
        """打印错误信息"""
        if self.console:
            self.console.print(f"[bold red]错误:[/bold red] {message}")
        else:
            print(f"错误: {message}")

    def print_success(self, message: str):
        """打印成功信息"""
        if self.console:
            self.console.print(f"[bold green]成功:[/bold green] {message}")
        else:
            print(f"成功: {message}")

    def print_warning(self, message: str):
        """打印警告信息"""
        if self.console:
            self.console.print(f"[bold yellow]警告:[/bold yellow] {message}")
        else:
            print(f"警告: {message}")

    def print_info(self, message: str):
        """打印提示信息"""
        if self.console:
            self.console.print(f"[cyan]提示:[/cyan] {message}")
        else:
            print(f"提示: {message}")

    def clear(self):
        """清屏"""
        if self.console:
            self.console.clear()
        else:
            import os
            os.system('cls' if os.name == 'nt' else 'clear')

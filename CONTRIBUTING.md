# 贡献指南

感谢你对 A股智能分析系统的关注！我们欢迎任何形式的贡献。

## 🤝 如何贡献

### 报告问题

如果你发现了 bug 或有功能建议：

1. 在 [Issues](https://github.com/hacker4257/astock_analyzer/issues) 中搜索，确保问题未被报告
2. 创建新的 Issue，清晰描述问题或建议
3. 提供必要的信息：
   - 问题描述
   - 复现步骤
   - 预期行为
   - 实际行为
   - 系统环境（Python 版本、操作系统等）
   - 错误日志或截图

### 提交代码

#### 1. Fork 项目

点击 GitHub 页面右上角的 "Fork" 按钮，将项目 fork 到你的账号下。

#### 2. 克隆仓库

```bash
git clone https://github.com/your-username/astock_analyzer.git
cd astock_analyzer
```

#### 3. 创建分支

```bash
# 创建并切换到新分支
git checkout -b feature/your-feature-name

# 或修复 bug
git checkout -b fix/your-bug-fix
```

分支命名规范：
- `feature/xxx` - 新功能
- `fix/xxx` - Bug 修复
- `docs/xxx` - 文档更新
- `refactor/xxx` - 代码重构
- `test/xxx` - 测试相关

#### 4. 安装开发依赖

```bash
pip install -r requirements.txt
```

#### 5. 进行修改

- 遵循项目的代码风格
- 添加必要的注释
- 更新相关文档
- 添加或更新测试用例

#### 6. 测试你的修改

```bash
# 运行测试脚本
python test_run.py

# 测试命令行功能
python main.py --help

# 测试 Web 界面
streamlit run web_app.py
```

#### 7. 提交更改

```bash
# 添加修改的文件
git add .

# 提交更改（使用清晰的提交信息）
git commit -m "feat: 添加新的选股策略"

# 或
git commit -m "fix: 修复涨停预测的计算错误"
```

提交信息规范：
- `feat:` - 新功能
- `fix:` - Bug 修复
- `docs:` - 文档更新
- `style:` - 代码格式调整（不影响功能）
- `refactor:` - 代码重构
- `test:` - 测试相关
- `chore:` - 构建过程或辅助工具的变动

#### 8. 推送到 GitHub

```bash
git push origin feature/your-feature-name
```

#### 9. 创建 Pull Request

1. 访问你 fork 的仓库页面
2. 点击 "New Pull Request"
3. 选择你的分支
4. 填写 PR 描述：
   - 修改内容概述
   - 相关 Issue 编号（如果有）
   - 测试情况
   - 截图（如果适用）
5. 提交 Pull Request

## 📝 代码规范

### Python 代码风格

遵循 [PEP 8](https://www.python.org/dev/peps/pep-0008/) 规范：

```python
# 好的示例
def calculate_score(data: pd.DataFrame, weight: float = 1.0) -> float:
    """
    计算评分

    Args:
        data: 输入数据
        weight: 权重系数

    Returns:
        评分结果
    """
    score = data['value'].mean() * weight
    return score


# 避免的写法
def calc(d,w=1.0):
    s=d['value'].mean()*w
    return s
```

### 文档字符串

使用 Google 风格的文档字符串：

```python
def predict_limit_up(self, date: str = None, top_n: int = 20) -> pd.DataFrame:
    """
    预测涨停股票

    Args:
        date: 预测日期，格式 YYYY-MM-DD，默认为今天
        top_n: 返回前 N 只股票

    Returns:
        包含预测结果的 DataFrame，列包括：
        - code: 股票代码
        - name: 股票名称
        - score: 综合评分
        - probability: 涨停概率

    Raises:
        ValueError: 日期格式错误
        DataError: 数据获取失败

    Example:
        >>> analyzer = AStockAnalyzer()
        >>> result = analyzer.predict_limit_up(top_n=10)
        >>> print(result)
    """
    pass
```

### 命名规范

- **类名**: 使用 PascalCase（大驼峰）
  ```python
  class LimitUpPredictor:
      pass
  ```

- **函数/方法名**: 使用 snake_case（下划线）
  ```python
  def get_limit_up_list():
      pass
  ```

- **常量**: 使用 UPPER_CASE（全大写）
  ```python
  MAX_RETRY_TIMES = 3
  DEFAULT_TIMEOUT = 30
  ```

- **私有方法**: 使用单下划线前缀
  ```python
  def _internal_method(self):
      pass
  ```

### 类型注解

尽可能使用类型注解：

```python
from typing import List, Dict, Optional, Union

def analyze_stocks(
    codes: List[str],
    date: Optional[str] = None,
    filters: Optional[Dict[str, float]] = None
) -> pd.DataFrame:
    pass
```

## 🧪 测试

### 添加测试

如果你添加了新功能，请添加相应的测试：

```python
def test_limit_up_predictor():
    """测试涨停预测功能"""
    analyzer = AStockAnalyzer()
    result = analyzer.predict_limit_up(top_n=5)

    assert len(result) <= 5
    assert 'code' in result.columns
    assert 'score' in result.columns

    analyzer.close()
```

### 运行测试

```bash
# 运行所有测试
python test_run.py

# 运行特定功能测试
python main.py --limit-up --top 5
```

## 📚 文档

### 更新文档

如果你的修改影响了用户使用方式，请更新相关文档：

- `README.md` - 主要文档
- `examples/demo.py` - 示例代码
- 代码注释和文档字符串

### 文档风格

- 使用清晰、简洁的语言
- 提供代码示例
- 包含必要的截图
- 保持中英文一致性

## 🎯 开发建议

### 项目架构

项目采用三层架构：

```
数据层 (data_layer)
    ↓
业务层 (business_layer)
    ↓
展示层 (ui_layer / web_app / api)
```

- **数据层**: 负责数据获取和缓存，不包含业务逻辑
- **业务层**: 实现核心分析算法，不依赖具体的展示方式
- **展示层**: 负责用户交互，调用业务层接口

### 添加新功能

1. **数据层**: 如需新数据源，在 `data_layer/adapters.py` 中添加适配器
2. **业务层**: 在 `business_layer/` 中创建新的分析模块
3. **展示层**: 在 `main.py`、`web_app.py` 中添加入口

### 代码审查清单

提交 PR 前，请检查：

- [ ] 代码遵循 PEP 8 规范
- [ ] 添加了必要的注释和文档字符串
- [ ] 更新了相关文档
- [ ] 添加了测试用例
- [ ] 测试通过
- [ ] 没有引入新的依赖（如有，请在 PR 中说明）
- [ ] 提交信息清晰明确

## 🐛 调试技巧

### 启用调试日志

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 使用测试脚本

```bash
# 测试数据源连接
python test_run.py

# 测试特定功能
python main.py --analyze 600000
```

### 常见问题

1. **数据获取失败**
   - 检查网络连接
   - 尝试切换数据源
   - 查看错误日志

2. **依赖安装失败**
   - 升级 pip: `pip install --upgrade pip`
   - 使用国内镜像: `pip install -i https://pypi.tuna.tsinghua.edu.cn/simple`

3. **性能问题**
   - 启用缓存
   - 减少数据量
   - 使用异步处理

## 💬 交流讨论

- GitHub Issues: 报告问题和建议
- GitHub Discussions: 技术讨论和问答
- Email: wuzhifeng@email.com

## 📜 行为准则

- 尊重他人，友善交流
- 欢迎新手，耐心解答
- 专注技术，避免争论
- 保护隐私，不泄露敏感信息

## 🎉 贡献者

感谢所有贡献者的付出！

<!-- 贡献者列表将自动生成 -->

---

再次感谢你的贡献！如有任何问题，欢迎随时联系我们。

# 网页抓取工具故障排除指南

## 常见错误及解决方案

### 1. Edge浏览器权限错误

**错误信息**: `This operation requires admin. Please run as admin.`

**原因**: Windows系统需要管理员权限来读取Edge浏览器的Cookies

**解决方案**:

#### 方案1: 以管理员身份运行（推荐）
1. 右键点击命令提示符或PowerShell
2. 选择"以管理员身份运行"
3. 在管理员权限的命令行中运行工具

#### 方案2: 使用Chrome浏览器
将配置文件中的浏览器类型改为Chrome：
```json
{
  "browser_type": "chrome"
}
```

#### 方案3: 使用Firefox浏览器
将配置文件中的浏览器类型改为Firefox：
```json
{
  "browser_type": "firefox"
}
```

### 2. 依赖库缺失错误

**错误信息**: `ModuleNotFoundError: No module named 'xxx'`

**解决方案**:
```bash
pip install -r requirements.txt
```

### 3. 网络连接错误

**错误信息**: `网络请求失败` 或 `ConnectionError`

**解决方案**:
1. 检查网络连接
2. 确认目标网站可以正常访问
3. 检查是否需要代理设置

### 4. 登录状态过期

**错误信息**: `无法获取页面内容` 或 `HTTP 401/403`

**解决方案**:
1. 在浏览器中重新登录目标网站
2. 确认登录状态正常
3. 检查网站是否有反爬虫机制

### 5. 配置文件错误

**错误信息**: `配置文件格式错误` 或 `缺少必要字段`

**解决方案**:
1. 检查config.json文件格式是否正确
2. 确认所有必要字段都已填写
3. 使用JSON验证工具检查格式

## 快速诊断步骤

1. **检查Python环境**:
   ```bash
   python --version
   ```

2. **检查依赖库**:
   ```bash
   pip list | findstr browser-cookie3
   ```

3. **测试网络连接**:
   ```bash
   ping www.douban.com
   ```

4. **检查浏览器登录状态**:
   - 在浏览器中访问目标网站
   - 确认可以正常访问需要抓取的页面

## 联系支持

如果以上方案都无法解决问题，请提供：
1. 完整的错误信息
2. 操作系统版本
3. Python版本
4. 浏览器版本
5. 配置文件内容（隐藏敏感信息）




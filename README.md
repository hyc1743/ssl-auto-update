# 腾讯云 SSL 证书自动同步到宝塔面板

这个工具可以自动将腾讯云申请的 SSL 证书同步到宝塔面板，包括网站证书和面板登录证书。

## 功能特性

- 自动从腾讯云获取 SSL 证书
- 同步证书到宝塔面板中的指定网站
- 同步证书到宝塔面板登录页面
- 支持多个域名和证书的批量同步
- 简单的配置文件管理

## 安装步骤

### 1. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 文件为 `.env`：

```bash
cp .env.example .env
```

然后编辑 `.env` 文件，填入你的配置信息。

### 3. 获取腾讯云 API 密钥

1. 登录腾讯云控制台
2. 访问 [API密钥管理](https://console.cloud.tencent.com/cam/capi)
3. 创建或查看你的 SecretId 和 SecretKey
4. 将它们填入 `.env` 文件的 `TENCENT_SECRET_ID` 和 `TENCENT_SECRET_KEY`

### 4. 获取宝塔面板 API 密钥

1. 登录宝塔面板
2. 进入 "面板设置" -> "API接口"
3. 开启 API 接口，并复制接口密钥
4. 将面板地址和密钥填入 `.env` 文件的 `BT_PANEL_URL` 和 `BT_API_KEY`

### 5. 获取腾讯云证书 ID

1. 登录腾讯云控制台
2. 访问 [SSL证书管理](https://console.cloud.tencent.com/ssl)
3. 找到你要同步的证书，点击查看详情
4. 在 URL 中可以看到证书 ID（格式如：cert-xxxxxxxx）

## 配置说明

`.env` 文件配置项说明：

```bash
# 腾讯云配置
TENCENT_SECRET_ID=your_secret_id          # 腾讯云 SecretId
TENCENT_SECRET_KEY=your_secret_key        # 腾讯云 SecretKey
TENCENT_REGION=ap-guangzhou               # 地域（可选）

# 宝塔面板配置
BT_PANEL_URL=https://your-server-ip:8888  # 宝塔面板地址
BT_API_KEY=your_bt_api_key                # 宝塔 API 密钥

# 证书域名映射
# 格式：域名=证书ID，多个用逗号分隔
CERT_DOMAIN_MAPPING=example.com=cert-xxxxx,www.example.com=cert-yyyyy

# 面板证书同步
SYNC_PANEL_CERT=true                      # 是否同步面板登录证书
PANEL_CERT_ID=cert-zzzzz                  # 面板证书ID
```

## 使用方法

运行同步脚本：

```bash
python sync_ssl.py
```

## 自动化运行

### Linux/macOS (使用 crontab)

编辑 crontab：

```bash
crontab -e
```

添加定时任务（每天凌晨 2 点执行）：

```bash
0 2 * * * cd /path/to/ssl-auto_update && /usr/bin/python3 sync_ssl.py >> /var/log/ssl_sync.log 2>&1
```

### Windows (使用任务计划程序)

1. 打开"任务计划程序"
2. 创建基本任务
3. 设置触发器（如每天凌晨 2 点）
4. 操作选择"启动程序"
5. 程序/脚本填写：`python`
6. 添加参数填写：`C:\projects\ssl-auto_update\sync_ssl.py`
7. 起始于填写：`C:\projects\ssl-auto_update`

## 注意事项

1. 确保服务器能够访问腾讯云 API 和宝塔面板
2. 宝塔面板需要开启 API 接口功能
3. 建议先手动运行一次，确认配置正确后再设置自动化
4. 证书同步后，网站会自动重载配置
5. 请妥善保管 `.env` 文件，不要泄露 API 密钥

## 故障排查

### 1. 腾讯云 API 调用失败

- 检查 SecretId 和 SecretKey 是否正确
- 确认账号有 SSL 证书的访问权限
- 检查证书 ID 是否正确

### 2. 宝塔面板 API 调用失败

- 确认宝塔面板 API 接口已开启
- 检查 API 密钥是否正确
- 确认服务器防火墙允许访问宝塔面板端口
- 检查面板地址是否正确（包括 https:// 和端口号）

### 3. 域名未找到

- 确认域名在宝塔面板中已创建
- 检查域名拼写是否正确（区分大小写）
- 确认域名是网站的主域名，不是别名

## 许可证

MIT License

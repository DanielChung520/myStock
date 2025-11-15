# AI API 配置指南

## API 密钥管理方式

本系统支持两种 API 密钥管理方式：

1. **服务器管理的 API**
   - DeepSeek
   - 通义千问（Qwen）
   - 这些 API 由服务器统一管理，用户无需配置

2. **用户管理的 API**
   - OpenAI (GPT-4, GPT-3.5)
   - Claude
   - Gemini
   - Grok
   - 这些 API 需要用户自行配置

## 配置用户管理的 API

您有两种方式配置用户管理的 API：

### 1. 环境变量方式（推荐）

设置以下环境变量：

```bash
# OpenAI
export OPENAI_API_KEY=your_api_key_here

# Claude
export CLAUDE_API_KEY=your_api_key_here

# Gemini
export GEMINI_API_KEY=your_api_key_here

# Grok
export GROK_API_KEY=your_api_key_here
```

### 2. 配置文件方式

创建配置文件：`~/.ai_config/api_keys.ini`

```ini
[openai]
api_key = your_api_key_here

[claude]
api_key = your_api_key_here

[gemini]
api_key = your_api_key_here

[grok]
api_key = your_api_key_here
```

## 注意事项

1. 环境变量的优先级高于配置文件
2. API 密钥请妥善保管，不要泄露给他人
3. 如果使用配置文件方式，请确保文件权限设置正确（建议设置为 600）
4. 服务器管理的 API 无需在本地配置 
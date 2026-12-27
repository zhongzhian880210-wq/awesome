# 骨科智能语音病历系统 V2.1（演示原型）

面向中医骨伤科、关节骨科和创伤骨科的安卓手机适配 Web 原型：查房录音/音频上传 → 语音转写 → 医生核对 → AI 生成结构化病历草稿 → 缺项提示 → Word 导出。

## 当前版本范围
- 五类病种模板：膝关节退行性病变、股骨颈骨折、股骨粗隆间骨折、股骨头坏死、肋骨骨折。
- 入院记录、首次病程、日常病程、出院记录草稿。
- 音频转写使用 OpenAI Audio Transcriptions API（默认模型 gpt-transcribe）；病历整理使用 OpenAI Responses API（默认模型 gpt-6.3-astra）。
- 不保存患者资料到数据库；演示服务仅在请求处理中暂存上传文件。
- 导出 DOCX。

## 本地运行
需要 Python 3.11+。

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env，填入服务端 API Key
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

浏览器打开 http://127.0.0.1:8000 。手机访问部署地址时必须使用 HTTPS 才能可靠启用浏览器录音。

## 环境变量
- OPENAI_API_KEY：服务端密钥，严禁写入前端或 APK。
- OPENAI_MODEL：Responses API 模型，默认 gpt-6.3-astra；按项目账号实际可用模型调整。
- OPENAI_TRANSCRIBE_MODEL：文件语音转写模型，默认 gpt-transcribe。

## API
- GET /api/health
- POST /api/transcribe （multipart/form-data，字段 audio）
- POST /api/generate （JSON：disease、note_type、patient、transcript、exam、tests、treatment）
- POST /api/export （JSON：title、content）

## 安全与临床使用边界
这是开发验证用原型，不是获准用于临床诊疗或正式电子病历的医疗软件。严禁上传未获授权的可识别患者信息。真实部署前必须完成医院信息部门/伦理与合规审查、个人信息保护影响评估、访问控制、身份认证、传输与静态加密、审计日志、备份与灾备、数据留存策略、渗透测试和临床验证。当前版本没有用户登录、权限分级、院内系统对接或正式病历签名能力。

AI 输出仅为草稿。医生必须逐项核对转写、事实、诊断、医嘱和病历内容后，才能按医院制度录入正式系统。模型不得替代医生判断；缺失信息必须标记“待补充”，不得编造体征、影像、检验、病史或治疗。

## APK
本仓库当前提供可部署的手机网页原型源码，不代表 APK 已构建。待服务端部署并完成 HTTPS、安全评估和验收后，再通过 Capacitor / Android Studio 封装、签名和安装测试。

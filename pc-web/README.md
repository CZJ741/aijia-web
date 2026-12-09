# 爱家婚恋 · PC Web 前台

基于接口文档实现的婚恋交友 Web 应用（PC 优先，向下自适应）。项目独立于 `h5-web` 与 `admin-web`，不改动任何既有代码。

## 技术栈

Vue 3 · Vite 6 · TypeScript · Pinia · Vue Router 4 · Tailwind CSS 3 · @vueuse/core · lucide-vue-next

## 启动

```bash
cd pc-web
npm install
cp .env.example .env.local   # 可选
npm run dev                  # http://localhost:5174
```

开发代理默认指向 `http://127.0.0.1:5000`，可通过 `VITE_DEV_PROXY_TARGET` 修改。

```bash
npm run typecheck   # 类型检查
npm run build       # 生产构建（含类型检查）
npm run preview     # 预览构建产物
```

生产部署注入环境变量：

```bash
VITE_API_BASE_URL=https://your-domain.com/api npm run build
```

## 目录结构

```
src/
├── api/            请求封装 + 四大接口模块（auth/notice/user/membership）
├── components/
│   ├── base/       原子组件
│   ├── business/   业务组件
│   └── layout/     导航、页脚、命令面板
├── composables/    useAuthGuard
├── directives/     v-reveal（视口入场）
├── router/         路由与登录守卫
├── stores/         auth / notice / user / membership / ui
├── styles/         tokens.css + tokens.ts + global.css
├── types/          接口类型定义
├── utils/          图片、格式化、事件总线
└── views/          9 个页面
```

## 接口覆盖

| 模块 | 已接入接口 |
|---|---|
| 认证 | send-sms / verify-register / password-login / reset-password / logout |
| 启事 | list / view / viewPhone / publish / update / delete / upload / report |
| 用户 | profile / notices / wishes / wish/toggle / wish/ids / block / deleteAccount / verify / verify/status |
| 会员 | config / h5-purchase / order/status / mock-pay-success |

PC 端不发送 `X-Client: h5` 请求头（该标识仅 H5 端强制工作城市校验）。

## 页面

`/` 发现 · `/notice/:id` 详情 · `/publish` 发布向导 · `/me` 个人中心 · `/wishes` 心动 · `/verify` 实名认证 · `/membership` 会员 · `/privacy` 隐私与安全

设计规范见 [DESIGN.md](./DESIGN.md)。

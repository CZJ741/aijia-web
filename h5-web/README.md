# 红娘相亲 H5 移动端前端 (h5-web)

基于 Vue 3 + Vite + Vant 4 构建的红娘相亲移动端 Web 应用，重构并对齐原有微信小程序的完整业务闭环。

---

## 🛠️ 技术栈
- **框架**: Vue 3.5 (`<script setup>`, Composition API)
- **UI 组件库**: [Vant 4](https://vant-ui.github.io/vant/#/zh-CN)
- **路由**: Vue Router 4 (Hash 模式)
- **状态管理**: Pinia 2 (集成 LocalStorage 用户态与配额持久化)
- **网络请求**: Axios (全局拦截注入 `X-User-Id` 请求头，统一错误 Toast 提示)
- **设备模拟与适配**: `@vant/touch-emulator`，在 PC 端自适应居中外框（最大宽度 480px 模拟移动屏）

---

## 📱 核心功能模块与页面
1. **婚恋信息广场 (`/notice`)**:
   - 今日推荐与历史匹配双 Tab 切换
   - 双列自适应高度平衡瀑布流排版
   - 多维精准筛选抽屉（性别、体制内、年龄、身高、月薪）
   - 查看联系方式扣减配额弹窗（复制号码、直接拨打）
   - 卡片多图查看大图预览（基于 Vant ImagePreview）
   - 不良信息举报与屏蔽拉黑 ActionSheet
2. **我的发布与启事管理 (`/publish`)**:
   - 用户已发布相亲启事列表与状态展示（展示中 / 已下架）
   - 启事删除与确认二次弹窗
3. **启事发布与编辑 (`/publish/edit`)**:
   - 完整相亲资料录入表单（基本信息、工作生活、择偶要求）
   - 相亲照片上传（基于 `van-uploader`，限制最多 9 张，对接 `/api/notice/upload-image`）
   - 本地草稿自动保存与恢复能力
4. **会员中心与支付 (`/my`)**:
   - 用户脱敏信息与会员身份标识
   - 今日剩余配额、本月已消耗、月上限配额仪表盘
   - 年度会员与至尊大会员卡片选择
   - H5 微信下单（对接 `/api/membership/h5-purchase`）与开发/测试模式 Mock 支付确认
   - 订单状态自动轮询同步
   - 退出登录与账号注销
5. **用户认证弹窗 (`AuthModal`)**:
   - 已登记老用户手机号免密快速识别登录
   - 未登记新用户 60 秒倒计时短信验证码注册登录
6. **用户隐私协议 (`/privacy`)**:
   - 个人信息收集与脱敏保护指引

---

## 🚀 启动与构建

### 1. 安装依赖
```bash
cd h5-web
npm install
```

### 2. 本地开发
```bash
npm run dev
```
访问本地开发服务（默认端口 `http://localhost:3001`）。开发服务器已预设代理：
- `/api` -> `http://localhost:5000`
- `/uploads` -> `http://localhost:5000`

### 3. 打包构建
```bash
npm run build
```
编译产物将输出至 `h5-web/dist` 目录。

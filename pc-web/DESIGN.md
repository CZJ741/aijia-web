# 爱家婚恋 PC Web · 设计规范

> 面向 PC 优先、向下自适应至平板与窄屏的婚恋交友前台。
> 整体调性：高级、克制、有呼吸感。拒绝高饱和粉红与拥挤信息流。

---

## 1. 设计原则

- **信任先于热闹**：绯红承担温度与真诚，砂金只用于稀缺感与关键操作，不做大面积铺陈。
- **呼吸感**：留白是主要的设计手段；信息分层展示，不把所有字段平铺。
- **统一 token**：颜色、间距、字号、圆角、阴影、动效全部来自 `src/styles/tokens.css` 与 `src/styles/tokens.ts`，组件不写魔法数值。
- **渐进增强**：动效服务于反馈，不阻碍功能；`prefers-reduced-motion` 下完整关闭动画。

## 2. 色彩体系

### 双主色 · 9 级色阶（呼应品牌 Logo，降饱和保持克制）

| 色阶 | 绯红 Rouge | 暖砂金 Gold | 中性暖灰 Neutral |
|---|---|---|---|
| 50 | `#FEF3F4` | `#FDF9F0` | `#FBFAF8` |
| 100 | `#FCE3E6` | `#FAF0D9` | `#F5F3F0` |
| 200 | `#F8C7CE` | `#F4E1B4` | `#EAE6E0` |
| 300 | `#F2A0AC` | `#EBCC89` | `#D6D0C7` |
| 400 | `#E86E80` | `#E0B45C` | `#B1A99D` |
| 500 | `#D9263D` | `#D19C3E` | `#877F73` |
| 600 | `#B81E33` | `#B4802D` | `#655F56` |
| 700 | `#8E1B2E` | `#8F6327` | `#4B4640` |
| 800 | `#6A1524` | `#6C4B21` | `#322F2C` |
| 900 | `#450E18` | `#473217` | `#1F1D1B` |

> 完整精确值以 `tokens.css` 为准（表中部分十六进制为便于阅读的近似排版）。

### 语义变量（换肤只覆盖这一层）

`--bg` / `--surface` / `--surface-2` / `--surface-3` / `--surface-sunken` /
`--text` / `--text-2` / `--text-3` / `--text-inverse` /
`--border` / `--border-strong` / `--brand` / `--accent` /
`--success` / `--warning` / `--danger`

- 所有颜色以 **RGB 通道**输出，Tailwind 通过 `rgb(var(--x) / <alpha-value>)` 消费，可自由叠加透明度。
- `html[data-theme="dark"]` 覆盖语义变量，色阶不变 → 一套 token 两套主题。
- 背景：极浅暖灰渐变 + SVG `feTurbulence` 噪点纹理，营造纸张质感。

## 3. 字体与排版

- **正文**：`Inter / PingFang SC / Microsoft YaHei / Noto Sans SC` 系统字体栈。
- **标题**：`Noto Serif SC` 衬线展示字体，制造杂志感；大标题允许 700 与 300 字重并置。
- **字号阶梯**：1.25 倍递进 — 12 / 13 / 16 / 18 / 20 / 24 / 30 / 38 / `clamp(40px, 5.2vw, 68px)`。
- **字间距**：品牌与标签使用 `0.08em` / `0.18em` 追踪。

## 4. 间距 · 圆角 · 阴影

- **间距标尺**：4px 基准 — 4 / 8 / 12 / 16 / 20 / 24 / 32 / 40 / 48 / 64 / 80。
- **圆角**：6 / 10 / 14 / 20 / 28 / 999（胶囊）。
- **多层柔和阴影**（非单一 box-shadow）：
  - `near`：近距细阴影，静态卡片
  - `far`：远距离大扩散，浮层
  - `lift`：三层叠加，hover 上浮
  - `glow`：砂金描边 + 柔光，推荐档位

## 5. 动效规范

| 类型 | 时长 | 曲线 |
|---|---|---|
| 微交互（hover / 焦点） | 180ms | `cubic-bezier(0.22, 1, 0.36, 1)` |
| 过渡（弹窗 / Tab） | 300ms | 同上 |
| 页面级（路由 / 入场） | 450ms | 同上 |

- 路由切换：淡入 + 12px 位移，`mode="out-in"`。
- 列表入场：`v-reveal` 指令 + IntersectionObserver，一次性触发，支持交错延迟。
- 卡片 hover：图片 `scale(1.04)` / 700ms，卡片上浮 6px，遮罩渐变加深。
- 光泽扫过：`.sheen`，620ms 单次划过。
- 成功态：对勾 `stroke-dashoffset` 绘制 + 彩带粒子。
- 空状态 / 加载态：统一线性几何插画语言，不使用 emoji。

## 6. 断点与自适应

| 宽度 | 布局 |
|---|---|
| ≥1440px | 1280px 内容居中，主内容 + 右侧信息栏 / 三列卡片 |
| 1024–1440px | 两栏收缩，侧栏保留 |
| 768–1024px | 单栏 + 顶部导航，筛选收进浮层 |
| <768px | 单栏 + 底部 Tab，触控目标 ≥44px，弹窗转底部抽屉 |

字号与间距用 `clamp()` 连续缩放，不在断点处硬跳。

## 7. 组件清单

**基础原子层** `src/components/base/`

`BaseButton`（5 变体 / 3 尺寸 / 光泽扫过）、`BaseInput`（浮动标签 / 边框流光 / 行内抖动）、`BaseTag`、`BaseAvatar`（确定性几何渐变 + 首字）、`BaseSkeleton`、`BaseToastHost`（顶部滑入 / 可堆叠）、`BaseModal`（焦点陷阱 / Esc / 窄屏抽屉）、`QuotaRing`（环形进度 + 数字滚动）、`EmptyState`（线性插画）

**业务组件层** `src/components/business/`

`NoticeCard`（图片放大 / 心动粒子）、`FilterPanel`（基础 + 会员高级筛选 / 吸底操作条）、`ImageGallery`（主图缩略图联动 / 键盘 / 手势 / 全屏）、`AuthModal`（登录 / 注册 / 找回密码）、`ReportModal`

**布局层** `src/components/layout/`

`AppHeader`（滚动收缩 / 下划线生长 / 砂金指示条）、`MobileTabBar`、`AppFooter`、`CommandPalette`（Ctrl/Cmd + K）

## 8. 工程约定

- 状态按域拆分：`auth` / `notice` / `user` / `membership` / `ui`。
- 网络层统一拆包、统一文案、401 自动清理登录态；通过事件总线通知 UI，避免 store 循环依赖。
- 收藏等高频操作采用**乐观更新**，失败回滚。
- 列表本地缓存 5 分钟；图片懒加载 + 路径归一化。
- 无 `any` 泛滥，关键交互处注释说明动效意图。

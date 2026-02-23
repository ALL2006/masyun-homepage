# 码上云开工 - 个人技术工作台

> 郝彬珺的个人技术工作台，展示项目、博客、简历等内容。

## 项目结构

```
masyun-homepage/
├── src/                    # Astro 源码
│   ├── pages/              # 页面
│   │   ├── index.astro     # 首页
│   │   ├── about.astro     # 关于我
│   │   ├── resume.astro    # 在线简历
│   │   ├── blog.astro      # 博客导航
│   │   └── projects/       # 项目详情
│   ├── layouts/            # 布局模板
│   └── styles/             # 全局样式
├── public/                 # 静态资源
├── tools/                  # 工具子站
├── server/                 # 服务器配置
│   ├── nginx/              # Nginx 配置
│   └── scripts/            # 部署脚本
└── package.json
```

## 本地开发

```bash
# 安装依赖
pnpm install

# 启动开发服务器
pnpm dev

# 构建生产版本
pnpm build

# 预览构建结果
pnpm preview
```

## 部署到服务器

### 方式一：手动部署

1. **初始化服务器**（首次）
   ```bash
   sudo bash server/scripts/init-server.sh
   ```

2. **构建项目**
   ```bash
   pnpm build
   ```

3. **上传文件到服务器**
   ```bash
   # 上传主站
   scp -r dist/* user@your-server:/opt/masyun/www/dist/

   # 上传工具站
   scp -r tools/* user@your-server:/opt/masyun/tools/
   ```

4. **配置 Nginx**
   ```bash
   # 复制配置文件
   scp server/nginx/masyun.conf user@your-server:/tmp/
   ssh user@your-server "sudo cp /tmp/masyun.conf /etc/nginx/conf.d/"
   ssh user@your-server "sudo nginx -t && sudo nginx -s reload"
   ```

5. **申请 SSL 证书**
   ```bash
   ssh user@your-server "sudo certbot certonly --nginx -d www.masyun.site -d masyun.site -d tools.masyun.site -d api.masyun.site"
   ```

### 方式二：自动化部署

```bash
# 在服务器上运行
bash /opt/masyun/scripts/deploy.sh
```

## 域名配置

| 子域名 | 用途 | 说明 |
|--------|------|------|
| `www.masyun.site` | 主站 | 个人门户、项目展示 |
| `tools.masyun.site` | 工具站 | 番茄钟、吉他调音器等 |
| `api.masyun.site` | API服务 | 山西文旅助手等 |

## 服务器要求

- **系统**: Ubuntu 20.04+ / Debian 11+
- **CPU**: 2核
- **内存**: 2GB
- **存储**: 40GB
- **带宽**: 200GB/月

## 技术栈

- **框架**: [Astro](https://astro.build/) - 静态站点生成
- **样式**: [Tailwind CSS](https://tailwindcss.com/) - 原子化 CSS
- **部署**: Nginx + Let's Encrypt SSL
- **CI/CD**: GitHub Actions（可选）

## License

MIT License - 郝彬珺 2024-2026

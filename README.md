# 图片批量压缩工具

这是一个基于Docker的图片批量压缩服务，支持上传多个图片文件并压缩到指定大小。

## 功能特性

- 批量压缩图片（支持JPG、PNG、WebP格式）
- 自定义目标文件大小（KB为单位）
- 拖拽上传或点击选择文件
- 自动打包下载压缩后的图片
- 显示压缩前后大小对比和节省比例

## 快速开始

### 使用Docker Compose（推荐）

1. 构建并启动服务：
```bash
docker-compose up -d
```

2. 访问服务：
打开浏览器访问 http://localhost:3457

### 使用Docker

1. 构建镜像：
```bash
docker build -t image-compressor .
```

2. 运行容器：
```bash
docker run -d -p 3457:3457 -v $(pwd)/uploads:/app/uploads -v $(pwd)/downloads:/app/downloads image-compressor
```

## 使用说明

1. 打开网页后，点击上传区域或拖拽图片文件到页面
2. 设置目标文件大小（KB）
3. 点击"开始压缩"按钮
4. 等待压缩完成后，会自动下载包含所有压缩图片的ZIP文件

## 技术栈

- 后端：FastAPI + Python
- 前端：HTML + JavaScript + CSS
- 图片处理：Pillow
- 容器化：Docker + Docker Compose

## 注意事项

- 支持的图片格式：JPG、JPEG、PNG、WebP
- 压缩算法会自动调整质量和尺寸以达到目标大小
- 上传的文件会在处理后自动删除

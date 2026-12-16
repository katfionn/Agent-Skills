# -*- coding: utf-8 -*-
"""
Axure 原型截图脚本（Playwright headless）
用本地浏览器对 Axure 导出的 HTML 页面截图，无需任何图像生成服务。

前置安装（一次性）：
  pip install playwright
  playwright install chromium

用法:
  python generate_screenshot.py --dir <prototype-dir> --page <pageName>
  python generate_screenshot.py --dir <prototype-dir> --all [--output-dir <outdir>]
  python generate_screenshot.py --dir <prototype-dir> --page <pageName> --width 1440

输出: <pageName>.png（像素级还原，可直接喂给多模态 AI）

视觉能力路由：
  本脚本对应 AXURE_AGENT_HAS_VISION=1 或 AXURE_OUTPUT_MODE=vision 的场景。
"""

import os
import sys
import re
import argparse


def check_playwright():
    """检查 Playwright 是否已安装"""
    try:
        import playwright  # noqa
        return True
    except ImportError:
        return False


def screenshot_page(html_path, output_path, width=1440, height=900, wait_ms=500):
    """
    用 Playwright 对单个 HTML 页面截图。
    返回 (success, message)。
    """
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={'width': width, 'height': height},
            device_scale_factor=1,
        )
        page = context.new_page()

        # 使用 file:// 协议打开本地文件
        file_url = 'file:///' + html_path.replace('\\', '/').lstrip('/')
        try:
            page.goto(file_url, timeout=15000, wait_until='networkidle')
        except Exception:
            # networkidle 超时是正常的（Axure 有长轮询），继续截图
            pass

        # 等待 Axure 渲染完成
        if wait_ms > 0:
            page.wait_for_timeout(wait_ms)

        # 获取实际页面高度
        try:
            actual_height = page.evaluate(
                'Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)'
            )
            if actual_height > height:
                context.close()
                context = browser.new_context(
                    viewport={'width': width, 'height': min(actual_height, 8000)},
                    device_scale_factor=1,
                )
                page = context.new_page()
                page.goto(file_url, timeout=15000, wait_until='domcontentloaded')
                page.wait_for_timeout(wait_ms)
        except Exception:
            pass

        page.screenshot(path=output_path, full_page=False)
        browser.close()

    return True, output_path


def process_page(prototype_dir, page_name, output_dir, width=1440, height=900, wait_ms=500):
    html_path = os.path.join(prototype_dir, page_name + '.html')
    if not os.path.isfile(html_path):
        print(f'  SKIP {page_name}: HTML not found')
        return

    os.makedirs(output_dir, exist_ok=True)
    safe_name = re.sub(r'[^\w\u4e00-\u9fff\-]', '_', page_name)
    output_path = os.path.join(output_dir, safe_name + '.png')

    print(f'  Screenshotting {page_name}...', end=' ', flush=True)
    try:
        ok, result = screenshot_page(html_path, output_path, width, height, wait_ms)
        size_kb = os.path.getsize(output_path) // 1024
        print(f'OK ({size_kb} KB) → {output_path}')
    except Exception as e:
        print(f'FAILED: {e}')


def main():
    parser = argparse.ArgumentParser(
        description='Screenshot Axure HTML pages using headless Playwright'
    )
    parser.add_argument('--dir', required=True, help='Axure export directory')
    parser.add_argument('--page', default=None, help='Single page name (without .html)')
    parser.add_argument('--all', action='store_true', help='Screenshot all pages')
    parser.add_argument('--output-dir', default=None, help='Output directory (default: <dir>/screenshots)')
    parser.add_argument('--width', type=int, default=1440, help='Viewport width (default: 1440)')
    parser.add_argument('--height', type=int, default=900, help='Viewport height (default: 900)')
    parser.add_argument('--wait', type=int, default=500,
                        help='Extra wait ms after page load (default: 500)')
    args = parser.parse_args()

    # 检查 Playwright
    if not check_playwright():
        print('Error: Playwright not installed.')
        print('Run: pip install playwright && playwright install chromium')
        sys.exit(1)

    if not os.path.isdir(args.dir):
        print(f'Error: directory not found: {args.dir}')
        sys.exit(1)

    out_dir = args.output_dir or os.path.join(args.dir, 'screenshots')

    SKIP = {'index.html', 'start.html', 'start_with_pages.html', 'start_c_1.html', '_blank.html'}

    if args.page:
        process_page(args.dir, args.page, out_dir, args.width, args.height, args.wait)
    elif args.all:
        pages = sorted([
            f[:-5] for f in os.listdir(args.dir)
            if f.endswith('.html') and f.lower() not in SKIP
            and os.path.isfile(os.path.join(args.dir, f))
        ])
        print(f'Screenshotting {len(pages)} pages → {out_dir}')
        for page in pages:
            process_page(args.dir, page, out_dir, args.width, args.height, args.wait)
        print(f'\nDone. {len(pages)} pages → {out_dir}')
    else:
        parser.print_help()


if __name__ == '__main__':
    main()

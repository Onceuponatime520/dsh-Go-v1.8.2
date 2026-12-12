#!/usr/bin/env python3
# 在 dsh-Go 源码里加一个「策略交换」WebView 页面与设置入口。幂等，可重复运行。
# 用法（仓库根目录）：python3 .github/patch-dshgo.py
import os, sys

ROOT = os.getcwd()
APP = os.path.join(ROOT, 'app')
if not os.path.isdir(APP):
    sys.exit('找不到 app/ 目录，请在 dsh-Go 仓库根目录运行')

PAGE_DIR = os.path.join(APP, 'lib', 'ui', 'se')
PAGE = os.path.join(PAGE_DIR, 'strategy_exchange_page.dart')
SCREEN = os.path.join(APP, 'lib', 'ui', 'settings', 'settings_screen.dart')

PAGE_SRC = """import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';

/// 策略交换：本机 Python 服务提供的完整网页（行情 / 蜡烛图 / 指标 / 策略库 / 预警）。
/// 启动服务：python3 sandbox_server.py --lan   然后本页访问 http://127.0.0.1:8731/se/
class StrategyExchangePage extends StatefulWidget {
  const StrategyExchangePage({super.key});

  @override
  State<StrategyExchangePage> createState() => _StrategyExchangePageState();
}

class _StrategyExchangePageState extends State<StrategyExchangePage> {
  static const String _url = 'http://127.0.0.1:8731/se/index.html';

  late final WebViewController _controller;
  bool _failed = false;
  String _reason = '';

  @override
  void initState() {
    super.initState();
    _controller = WebViewController()
      ..setJavaScriptMode(JavaScriptMode.unrestricted)
      ..setBackgroundColor(const Color(0xFFF4F6F9));
    _controller.setNavigationDelegate(NavigationDelegate(
      onWebResourceError: (WebResourceError e) {
        if (!mounted) return;
        setState(() {
          _failed = true;
          _reason = e.errorCode.toString() + ': ' + (e.description ?? '');
        });
      },
    ));
    _controller.loadRequest(Uri.parse(_url));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('策略交换'),
        actions: [
          IconButton(
            tooltip: '重新加载',
            icon: const Icon(Icons.refresh),
            onPressed: () {
              setState(() {
                _failed = false;
                _reason = '';
              });
              _controller.loadRequest(Uri.parse(_url));
            },
          ),
        ],
      ),
      body: _failed ? _error() : WebViewWidget(controller: _controller),
    );
  }

  Widget _error() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.cloud_off, size: 48),
            const SizedBox(height: 12),
            const Text('没有连上本机服务', style: TextStyle(fontWeight: FontWeight.bold)),
            const SizedBox(height: 8),
            const Text('在 dsh-Go 终端执行 python3 sandbox_server.py --lan，然后点右上角刷新',
                textAlign: TextAlign.center),
            const SizedBox(height: 12),
            Text(_reason, style: const TextStyle(fontSize: 11, color: Colors.grey)),
          ],
        ),
      ),
    );
  }
}
"""

IMPORT_LINE = "import 'about_page.dart';"
NEW_IMPORT = "import 'about_page.dart';\nimport '../se/strategy_exchange_page.dart';"

ANCHOR = "              onTap: () => _push(context, const AboutPage()),\n            ),"
NEW_TILE = ANCHOR + """
            SettingsTile(
              icon: Icons.candlestick_chart,
              tint: SettingsHues.help,
              title: '策略交换',
              subtitle: '行情 · 蜡烛图 · 指标 · 策略库 · 预警',
              onTap: () => _push(context, const StrategyExchangePage()),
            ),"""


def patch():
    os.makedirs(PAGE_DIR, exist_ok=True)
    if not os.path.exists(PAGE):
        open(PAGE, 'w', encoding='utf-8').write(PAGE_SRC)
        print('已新建', os.path.relpath(PAGE, ROOT))
    else:
        print('已存在', os.path.relpath(PAGE, ROOT))

    src = open(SCREEN, encoding='utf-8').read()
    if 'strategy_exchange_page.dart' not in src:
        if IMPORT_LINE not in src:
            sys.exit('settings_screen.dart 结构变化：找不到 about_page 的 import')
        src = src.replace(IMPORT_LINE, NEW_IMPORT, 1)
        print('已插入 import')
    if 'StrategyExchangePage()' not in src:
        if ANCHOR not in src:
            sys.exit('settings_screen.dart 结构变化：找不到 About 入口锚点')
        src = src.replace(ANCHOR, NEW_TILE, 1)
        print('已插入设置入口')
    open(SCREEN, 'w', encoding='utf-8').write(src)
    print('完成：设置页会出现「策略交换」一行')


patch()

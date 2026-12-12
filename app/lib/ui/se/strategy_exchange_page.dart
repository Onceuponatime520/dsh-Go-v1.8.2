import 'package:flutter/material.dart';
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

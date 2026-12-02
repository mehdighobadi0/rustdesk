import os
import re
import shutil

# 1. کپی بنر لوگو مستقیماً به flutter/assets/viana_banner.png
assert os.path.exists("res/viana_banner.png"), "Missing res/viana_banner.png"
shutil.copyfile("res/viana_banner.png", "flutter/assets/viana_banner.png")

icon_targets = [
    ("res/icon.ico", "flutter/windows/runner/resources/app_icon.ico"),
    ("res/icon.png", "flutter/assets/icon.png"),
    ("res/logo.png", "flutter/assets/logo.png"),
    ("res/logo.png", "flutter/assets/logo_light.png"),
    ("res/logo.png", "flutter/assets/logo_dark.png"),
]
for src, dst in icon_targets:
    if os.path.exists(src):
        shutil.copyfile(src, dst)

# 2. تنظیمات شبکه، ثبت خودکار کلاینت در API و نام برنامه در config.rs
config_path = "libs/hbb_common/src/config.rs"
with open(config_path, "r", encoding="utf-8") as f:
    content = f.read()

old_defaults = "pub static ref DEFAULT_SETTINGS: RwLock<HashMap<String, String>> = Default::default();"
new_defaults = (
    'pub static ref DEFAULT_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(HashMap::from([\n'
    '        ("custom-rendezvous-server".to_owned(), "remote.vianadigital.com".to_owned()),\n'
    '        ("relay-server".to_owned(), "remote.vianadigital.com".to_owned()),\n'
    '        ("api-server".to_owned(), "http://remote.vianadigital.com:21114".to_owned()),\n'
    '        ("key".to_owned(), "s9oOoqampY+CnWS8YHKdwBEw3f9dDiiThrBr4qHzxMs=".to_owned()),\n'
    '        ("enable-abr".to_owned(), "Y".to_owned()),\n'
    '        ("allow-auto-disconnect".to_owned(), "N".to_owned()),\n'
    '    ]));'
)

replacements = [
    ('pub static ref APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());', 'pub static ref APP_NAME: RwLock<String> = RwLock::new("VianaRemote".to_owned());'),
    ('pub const RENDEZVOUS_SERVERS: &[&str] = &["rs-ny.rustdesk.com"];', 'pub const RENDEZVOUS_SERVERS: &[&str] = &["remote.vianadigital.com"];'),
    ('pub const RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=";', 'pub const RS_PUB_KEY: &str = "s9oOoqampY+CnWS8YHKdwBEw3f9dDiiThrBr4qHzxMs=";' ),
    (old_defaults, new_defaults),
]
for old, new in replacements:
    assert old in content, f"Missing target in config.rs: {old}"
    content = content.replace(old, new, 1)

with open(config_path, "w", encoding="utf-8") as f:
    f.write(content)

# 3. پچ tabbar_widget.dart (نوار آبی + لوگوی بدون کادر سفید + اصلاح رنگ آیکون Settings)
tabbar_path = "flutter/lib/desktop/widgets/tabbar_widget.dart"
with open(tabbar_path, "r", encoding="utf-8") as f:
    ttxt = f.read()

old_bar = """  Widget _buildBar() {
    final isIncomingHomePage = bind.isIncomingOnly() && isInHomePage();
    return Row("""
new_bar = """  Widget _buildBar() {
    final isIncomingHomePage = bind.isIncomingOnly() && isInHomePage();
    return Container(
      color: Theme.of(context).brightness == Brightness.dark ? const Color(0xFF0A4D7A) : const Color(0xFF006BB6),
      child: Row("""
assert old_bar in ttxt, "Missing _buildBar"
ttxt = ttxt.replace(old_bar, new_bar, 1)

old_bar_end = """        ).paddingOnly(left: 10)
      ],
    );
  }"""
new_bar_end = """        ).paddingOnly(left: 10)
      ],
    ),
    );
  }"""
assert old_bar_end in ttxt, "Missing _buildBar end"
ttxt = ttxt.replace(old_bar_end, new_bar_end, 1)

old_logo = """                        Offstage(
                          offstage: !showLogo,
                          child: loadIcon(16),
                        ),"""
new_logo = """                        Image.asset('assets/viana_banner.png', height: 22, fit: BoxFit.contain),
                        const Text(
                          'VianaRemote',
                          style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600, color: Colors.white),
                        ).marginOnly(left: 8),"""
assert old_logo in ttxt, "Missing logo block"
ttxt = ttxt.replace(old_logo, new_logo, 1)

old_light_tab = """      selectedTabIconColor: MyTheme.accent,
      unSelectedTabIconColor: Color.fromARGB(255, 162, 203, 241),
      selectedTextColor: Colors.black,
      unSelectedTextColor: Color.fromARGB(255, 112, 112, 112),
      selectedIconColor: Color.fromARGB(255, 26, 26, 26),
      unSelectedIconColor: Color.fromARGB(255, 96, 96, 96),
      dividerColor: Color.fromARGB(255, 238, 238, 238),
      hoverColor: Colors.white54,
      closeHoverColor: Colors.white,
      selectedTabBackgroundColor: Colors.white54);"""
new_light_tab = """      selectedTabIconColor: Color(0xFF006BB6),
      unSelectedTabIconColor: Colors.white,
      selectedTextColor: Color(0xFF093D6B),
      unSelectedTextColor: Colors.white,
      selectedIconColor: Color(0xFF093D6B),
      unSelectedIconColor: Colors.white,
      dividerColor: Colors.white24,
      hoverColor: Colors.white24,
      closeHoverColor: Colors.white,
      selectedTabBackgroundColor: Color(0xFFF8FAFC));"""
assert old_light_tab in ttxt, "Missing light tab colors"
ttxt = ttxt.replace(old_light_tab, new_light_tab, 1)

old_dark_tab = """      selectedTabIconColor: MyTheme.accent,
      unSelectedTabIconColor: Color.fromARGB(255, 30, 65, 98),
      selectedTextColor: Colors.white,
      unSelectedTextColor: Color.fromARGB(255, 192, 192, 192),
      selectedIconColor: Color.fromARGB(255, 192, 192, 192),
      unSelectedIconColor: Color.fromARGB(255, 255, 255, 255),
      dividerColor: Color.fromARGB(255, 64, 64, 64),
      hoverColor: Colors.black26,
      closeHoverColor: Colors.black,
      selectedTabBackgroundColor: Colors.black26);"""
new_dark_tab = """      selectedTabIconColor: Color(0xFFF7A800),
      unSelectedTabIconColor: Colors.white70,
      selectedTextColor: Colors.white,
      unSelectedTextColor: Colors.white70,
      selectedIconColor: Colors.white,
      unSelectedIconColor: Colors.white,
      dividerColor: Colors.white24,
      hoverColor: Colors.white12,
      closeHoverColor: Colors.black,
      selectedTabBackgroundColor: Color(0xFF0A1B2E));"""
assert old_dark_tab in ttxt, "Missing dark tab colors"
ttxt = ttxt.replace(old_dark_tab, new_dark_tab, 1)

with open(tabbar_path, "w", encoding="utf-8") as f:
    f.write(ttxt)

# 4. پچ peer_tab_page.dart (رنگ آیکون‌های تب‌های زیر خط)
peer_tab_path = "flutter/lib/common/widgets/peer_tab_page.dart"
with open(peer_tab_path, "r", encoding="utf-8") as f:
    ptxt = f.read()

old_peer_color = """          final color = selected
              ? MyTheme.tabbar(context).selectedTextColor
              : MyTheme.tabbar(context).unSelectedTextColor
            ?..withOpacity(0.5);"""
new_peer_color = """          final isDark = Theme.of(context).brightness == Brightness.dark;
          final color = selected
              ? (isDark ? const Color(0xFFF7A800) : const Color(0xFF006BB6))
              : (isDark ? Colors.white60 : const Color(0xFF006BB6).withOpacity(0.55));"""
assert old_peer_color in ptxt, "Missing peer tab icon color"
ptxt = ptxt.replace(old_peer_color, new_peer_color, 1)

with open(peer_tab_path, "w", encoding="utf-8") as f:
    f.write(ptxt)

# 5. پچ desktop_home_page.dart (حذف لوگوی تکراری + دکمه کپی کنار ID + دکمه پشتیبانی سریع)
home_path = "flutter/lib/desktop/pages/desktop_home_page.dart"
with open(home_path, "r", encoding="utf-8") as f:
    htxt = f.read()

# حذف لوگوی تکراری بالای سایدبار
old_sidebar_logo = """      Align(
        alignment: Alignment.center,
        child: loadLogo(),
      ),"""
assert old_sidebar_logo in htxt, "Missing sidebar logo"
htxt = htxt.replace(old_sidebar_logo, "", 1)

old_bg = """        width: isIncomingOnly ? 280.0 : 200.0,
        color: Theme.of(context).colorScheme.background,"""
new_bg = """        width: isIncomingOnly ? 280.0 : 225.0,
        color: Theme.of(context).brightness == Brightness.dark ? const Color(0xFF072844) : const Color(0xFF093D6B),"""
assert old_bg in htxt, "Missing left pane bg"
htxt = htxt.replace(old_bg, new_bg, 1)

old_id_label = """                        Text(
                          translate("ID"),
                          style: TextStyle(
                              fontSize: 14,
                              color: Theme.of(context)
                                  .textTheme
                                  .titleLarge
                                  ?.color
                                  ?.withOpacity(0.5)),
                        ).marginOnly(top: 5),"""
new_id_label = """                        Text(
                          translate("ID"),
                          style: const TextStyle(
                              fontSize: 13,
                              color: Colors.white70),
                        ).marginOnly(top: 5),"""
assert old_id_label in htxt, "Missing ID label"
htxt = htxt.replace(old_id_label, new_id_label, 1)

# اضافه کردن دکمه کپی سریع کنار شماره ID
old_id_tf = """                  Flexible(
                    child: GestureDetector(
                      onDoubleTap: () {
                        Clipboard.setData(
                            ClipboardData(text: model.serverId.text));
                        showToast(translate("Copied"));
                      },
                      child: TextFormField(
                        controller: model.serverId,
                        readOnly: true,
                        decoration: InputDecoration(
                          border: InputBorder.none,
                          contentPadding: EdgeInsets.only(top: 10, bottom: 10),
                        ),
                        style: TextStyle(
                          fontSize: 22,
                        ),
                      ).workaroundFreezeLinuxMint(),
                    ),
                  )"""

new_id_tf = """                  Flexible(
                    child: Row(
                      children: [
                        Expanded(
                          child: GestureDetector(
                            onDoubleTap: () {
                              Clipboard.setData(
                                  ClipboardData(text: model.serverId.text));
                              showToast(translate("Copied"));
                            },
                            child: TextFormField(
                              controller: model.serverId,
                              readOnly: true,
                              decoration: const InputDecoration(
                                filled: false,
                                border: InputBorder.none,
                                enabledBorder: InputBorder.none,
                                focusedBorder: InputBorder.none,
                                contentPadding: EdgeInsets.only(top: 8, bottom: 8),
                              ),
                              style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold, color: Color(0xFFF7A800)),
                            ).workaroundFreezeLinuxMint(),
                          ),
                        ),
                        Tooltip(
                          message: translate("Copy"),
                          child: InkWell(
                            borderRadius: BorderRadius.circular(6),
                            onTap: () {
                              Clipboard.setData(ClipboardData(text: model.serverId.text));
                              showToast(translate("Copied"));
                            },
                            child: const Padding(
                              padding: EdgeInsets.all(6.0),
                              child: Icon(Icons.copy_rounded, size: 18, color: Color(0xFFF7A800)),
                            ),
                          ),
                        ),
                      ],
                    ),
                  )"""
assert old_id_tf in htxt, "Missing ID field"
htxt = htxt.replace(old_id_tf, new_id_tf, 1)

old_pw_label = """                  AutoSizeText(
                    translate("One-time Password"),
                    style: TextStyle(
                        fontSize: 14, color: textColor?.withOpacity(0.5)),
                    maxLines: 1,
                  ),"""
new_pw_label = """                  AutoSizeText(
                    translate("One-time Password"),
                    style: const TextStyle(
                        fontSize: 13, color: Colors.white70),
                    maxLines: 1,
                  ),"""
assert old_pw_label in htxt, "Missing Password label"
htxt = htxt.replace(old_pw_label, new_pw_label, 1)

old_pw_tf = """                          child: TextFormField(
                            controller: model.serverPasswd,
                            readOnly: true,
                            decoration: InputDecoration(
                              border: InputBorder.none,
                              contentPadding:
                                  EdgeInsets.only(top: 14, bottom: 10),
                            ),
                            style: TextStyle(fontSize: 15),
                          )"""
new_pw_tf = """                          child: TextFormField(
                            controller: model.serverPasswd,
                            readOnly: true,
                            decoration: const InputDecoration(
                              filled: false,
                              border: InputBorder.none,
                              enabledBorder: InputBorder.none,
                              focusedBorder: InputBorder.none,
                              contentPadding: EdgeInsets.only(top: 12, bottom: 8),
                            ),
                            style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600, color: Colors.white),
                          )"""
assert old_pw_tf in htxt, "Missing Password field"
htxt = htxt.replace(old_pw_tf, new_pw_tf, 1)

old_tip = """                    translate("Your Desktop"),
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                ),
            ],
          ),
          SizedBox(
            height: 10.0,
          ),
          if (!isOutgoingOnly)
            Text(
              translate("desk_tip"),
              overflow: TextOverflow.clip,
              style: Theme.of(context).textTheme.bodySmall,"""
new_tip = """                    translate("Your Desktop"),
                    style: const TextStyle(fontSize: 19, fontWeight: FontWeight.bold, color: Colors.white),
                  ),
                ),
            ],
          ),
          const SizedBox(
            height: 10.0,
          ),
          if (!isOutgoingOnly)
            Text(
              translate("desk_tip"),
              overflow: TextOverflow.clip,
              style: const TextStyle(fontSize: 12, color: Colors.white70, height: 1.25),"""
assert old_tip in htxt, "Missing Your Desktop tip"
htxt = htxt.replace(old_tip, new_tip, 1)

# اضافه کردن دکمه پشتیبانی سریع و کپی مشخصات سیستم در پایین سایدبار
old_spacer = "                Expanded(child: Container())"
new_spacer = """                Expanded(child: Container()),
                Padding(
                  padding: const EdgeInsets.fromLTRB(16, 8, 16, 14),
                  child: SizedBox(
                    width: double.infinity,
                    child: OutlinedButton.icon(
                      style: OutlinedButton.styleFrom(
                        foregroundColor: Colors.white,
                        backgroundColor: Colors.white10,
                        side: const BorderSide(color: Colors.white24),
                        padding: const EdgeInsets.symmetric(vertical: 10, horizontal: 10),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                      ),
                      icon: const Icon(Icons.support_agent_rounded, size: 18, color: Color(0xFFF7A800)),
                      label: const Text("IT Support Info", style: TextStyle(fontSize: 12)),
                      onPressed: () {
                        final host = Platform.localHostname;
                        final user = Platform.environment['USERNAME'] ?? '';
                        final id = gFFI.serverModel.serverId.text;
                        final info = "VianaRemote Support | Host: $host | User: $user | ID: $id";
                        Clipboard.setData(ClipboardData(text: info));
                        showToast("System info copied for IT Support");
                      },
                    ),
                  ),
                )"""
assert old_spacer in htxt, "Missing sidebar spacer"
htxt = htxt.replace(old_spacer, new_spacer, 1)

with open(home_path, "w", encoding="utf-8") as f:
    f.write(htxt)

# 6. پچ connection_page.dart (چینش تمام‌عرض کادر Enter remote ID + نوار وضعیت سرور متصل)
conn_path = "flutter/lib/desktop/pages/connection_page.dart"
with open(conn_path, "r", encoding="utf-8") as f:
    ctxt = f.read()

old_ready = "                  : translate('Ready'),"
new_ready = "                  : 'Ready  •  Viana Server (remote.vianadigital.com)',"
assert old_ready in ctxt, "Missing Ready status text"
ctxt = ctxt.replace(old_ready, new_ready, 1)

old_conn_box = """    var w = Container(
      width: 320 + 20 * 2,
      padding: const EdgeInsets.fromLTRB(20, 24, 20, 22),"""
new_conn_box = """    var w = Container(
      width: double.infinity,
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 14),"""
assert old_conn_box in ctxt, "Missing conn box width"
ctxt = ctxt.replace(old_conn_box, new_conn_box, 1)

old_conn_end = """                )),
              ],
            ),
            Padding(
              padding: const EdgeInsets.only(top: 13.0),
              child: Row(mainAxisAlignment: MainAxisAlignment.end, children: [
                SizedBox(
                  height: 28.0,
                  child: ElevatedButton(
                    onPressed: () {
                      onConnect();
                    },
                    child: Text(translate("Connect")),
                  ),
                ),
                const SizedBox(width: 8),"""

new_conn_end = """                )),
                const SizedBox(width: 10),
                SizedBox(
                  height: 44.0,
                  child: ElevatedButton(
                    style: ElevatedButton.styleFrom(
                      backgroundColor: const Color(0xFFF7A800),
                      foregroundColor: const Color(0xFF111827),
                      padding: const EdgeInsets.symmetric(horizontal: 22),
                      textStyle: const TextStyle(fontWeight: FontWeight.bold, fontSize: 15),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
                    ),
                    onPressed: () {
                      onConnect();
                    },
                    child: Text(translate("Connect")),
                  ),
                ),
                const SizedBox(width: 6),"""

assert old_conn_end in ctxt, "Missing Connect button layout"
ctxt = ctxt.replace(old_conn_end, new_conn_end, 1)

old_conn_tail = """                    ),
                  ),
                ),
              ]),
            ),
          ],
        ),
      ),
    );
    return Container(
        constraints: const BoxConstraints(maxWidth: 600), child: w);"""

new_conn_tail = """                    ),
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    ).marginOnly(right: 12);
    return w;"""

assert old_conn_tail in ctxt, "Missing Connect box tail"
ctxt = ctxt.replace(old_conn_tail, new_conn_tail, 1)

with open(conn_path, "w", encoding="utf-8") as f:
    f.write(ctxt)

# 7. یکدست کردن رنگ کارت‌های کلاینت با تم آبی-طلایی در common.dart
common_path = "flutter/lib/common.dart"
with open(common_path, "r", encoding="utf-8") as f:
    cmtxt = f.read()

if "Widget loadPowered(BuildContext context) {" in cmtxt:
    cmtxt = cmtxt.replace("Widget loadPowered(BuildContext context) {", "Widget loadPowered(BuildContext context) {\n  return const SizedBox.shrink();", 1)

old_str2color = """Color str2color(String str, [alpha = 0xFF]) {
  var hash = 160 << 16 + 114 << 8 + 91;
  for (var i = 0; i < str.length; i += 1) {
    hash = str.codeUnitAt(i) + ((hash << 5) - hash);
  }
  hash = hash % 16777216;
  return Color((hash & 0xFF7FFF) | (alpha << 24));
}"""

new_str2color = """Color str2color(String str, [alpha = 0xFF]) {
  const palette = [
    Color(0xFF006BB6),
    Color(0xFF093D6B),
    Color(0xFF0A4D7A),
    Color(0xFF155E95),
    Color(0xFFD99200),
  ];
  var hash = 0;
  for (var i = 0; i < str.length; i += 1) {
    hash = str.codeUnitAt(i) + ((hash << 5) - hash);
  }
  return palette[hash.abs() % palette.length].withAlpha(alpha);
}"""
assert old_str2color in cmtxt, "Missing str2color in common.dart"
cmtxt = cmtxt.replace(old_str2color, new_str2color, 1)

with open(common_path, "w", encoding="utf-8") as f:
    f.write(cmtxt)

for tf in ["flutter/windows/runner/Runner.rc", "flutter/windows/CMakeLists.txt", "flutter/lib/main.dart"]:
    if os.path.exists(tf):
        with open(tf, "r", encoding="utf-8", errors="ignore") as f:
            txt = f.read()
        txt = txt.replace('"RustDesk"', '"VianaRemote"').replace("'RustDesk'", "'VianaRemote'")
        with open(tf, "w", encoding="utf-8") as f:
            f.write(txt)

print("SUCCESS: All VianaRemote visual and functional upgrades applied.")
# ==============================================================================
# VIANA FINAL ENHANCEMENTS: Live Server Ping Badge & Ticketing Portal Launcher
# ==============================================================================
import os
import re

def _viana_write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"[VIANA-PATCH] Created: {path}")

# 1. ایجاد ویجت ایزوله و سبک پینگ لحظه‌ای سرور (TCP 21116)
_ping_widget_dart = """import 'dart:async';
import 'dart:io';
import 'package:flutter/material.dart';

class VianaServerPingBadge extends StatefulWidget {
  final String host;
  final int port;

  const VianaServerPingBadge({
    Key? key,
    this.host = 'remote.vianadigital.com',
    this.port = 21116,
  }) : super(key: key);

  @override
  State<VianaServerPingBadge> createState() => _VianaServerPingBadgeState();
}

class _VianaServerPingBadgeState extends State<VianaServerPingBadge> {
  int? _pingMs;
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _measurePing();
    _timer = Timer.periodic(const Duration(seconds: 5), (_) => _measurePing());
  }

  Future<void> _measurePing() async {
    final stopwatch = Stopwatch()..start();
    try {
      final socket = await Socket.connect(
        widget.host,
        widget.port,
        timeout: const Duration(seconds: 3),
      );
      stopwatch.stop();
      socket.destroy();
      if (mounted) {
        setState(() {
          _pingMs = stopwatch.elapsedMilliseconds;
        });
      }
    } catch (_) {
      stopwatch.stop();
      if (mounted) {
        setState(() {
          _pingMs = null;
        });
      }
    }
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Color _getPingColor(int ms) {
    if (ms < 60) return const Color(0xFF16A34A); // سبز (عالی)
    if (ms < 150) return const Color(0xFFD97706); // نارنجی (متوسط)
    return const Color(0xFFDC2626); // قرمز (بالا)
  }

  @override
  Widget build(BuildContext context) {
    if (_pingMs == null) {
      return const SizedBox.shrink();
    }
    final color = _getPingColor(_pingMs!);
    return Container(
      margin: const EdgeInsets.only(left: 8),
      padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 1.5),
      decoration: BoxDecoration(
        color: color.withOpacity(0.12),
        borderRadius: BorderRadius.circular(4),
        border: Border.all(color: color.withOpacity(0.4), width: 0.8),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(Icons.speed_rounded, size: 12, color: color),
          const SizedBox(width: 4),
          Text(
            '${_pingMs} ms',
            style: TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w600,
              color: color,
            ),
          ),
        ],
      ),
    );
  }
}
"""

_viana_write_file("flutter/lib/common/widgets/viana_ping_badge.dart", _ping_widget_dart)

# 2. تزریق ایمن نشانگر پینگ به نوار وضعیت پایین برنامه (status_bar.dart)
_status_bar_file = "flutter/lib/desktop/widgets/status_bar.dart"
if os.path.exists(_status_bar_file):
    with open(_status_bar_file, "r", encoding="utf-8") as f:
        _sb = f.read()

    if "viana_ping_badge.dart" not in _sb:
        _sb = "import 'package:flutter_hbb/common/widgets/viana_ping_badge.dart';\n" + _sb

    if "VianaServerPingBadge()" not in _sb:
        # جستجوی دقیق متن Viana Server در نوار وضعیت و افزودن ویجت پینگ بلافاصله بعد از آن
        _new_sb, _cnt = re.subn(
            r"(Text\([^;]*?Viana Server[^;]*?\)\s*,)",
            r"\1\n          const VianaServerPingBadge(),",
            _sb,
            count=1,
            flags=re.DOTALL
        )
        if _cnt > 0:
            with open(_status_bar_file, "w", encoding="utf-8") as f:
                f.write(_new_sb)
            print("[VIANA-PATCH] Ping badge added to status_bar.dart")
        else:
            print("[VIANA-WARN] Could not match Viana Server Text widget in status_bar.dart, skipping safely.")

# 3. افزودن باز شدن خودکار پورتال تیکتینگ (https://support.vianadigital.com) هنگام کلیک روی IT Support Info
for _root, _, _files in os.walk("flutter/lib"):
    for _fname in _files:
        if _fname.endswith(".dart"):
            _fpath = os.path.join(_root, _fname)
            with open(_fpath, "r", encoding="utf-8") as f:
                _code = f.read()

            if "IT Support Info" in _code and "support.vianadigital.com" not in _code:
                if "dart:io" not in _code:
                    _code = "import 'dart:io';\n" + _code

                # استفاده از .then() بدون نیاز به async تا هیچ خطای سینتکسی رخ ندهد
                _pattern = r"Clipboard\.setData\(\s*ClipboardData\(\s*text:\s*([^)]+)\)\s*\)\s*;"
                _replacement = (
                    r"Clipboard.setData(ClipboardData(text: \1)).then((_) {\n"
                    r"              try {\n"
                    r"                if (Platform.isWindows) {\n"
                    r"                  Process.run('cmd', ['/c', 'start', '', 'https://support.vianadigital.com']);\n"
                    r"                } else if (Platform.isMacOS) {\n"
                    r"                  Process.run('open', ['https://support.vianadigital.com']);\n"
                    r"                } else if (Platform.isLinux) {\n"
                    r"                  Process.run('xdg-open', ['https://support.vianadigital.com']);\n"
                    r"                }\n"
                    r"              } catch (_) {}\n"
                    r"            });"
                )
                _updated_code, _rcnt = re.subn(_pattern, _replacement, _code, count=1)
                if _rcnt > 0:
                    with open(_fpath, "w", encoding="utf-8") as f:
                        f.write(_updated_code)
                    print(f"[VIANA-PATCH] Ticketing URL launcher injected into: {_fpath}")

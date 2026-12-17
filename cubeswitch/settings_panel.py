"""Lean CubeSwitch-only preferences panel (system settings live in muOS native config)."""
import os
import re
import time

CONFIG_DIR = '/opt/muos/config'
UI_LOCAL = {
    'home_max_games': 10,
    'lib_zoom': 1,
    'sfx_enabled': 1,
    'sfx_volume': 72,
    'wifi_icon': 1,
    'motion': 1,
    'avatar': 1,
    'badge': 1,
    'accent': 0,
}
CLOCK_FORMATS = ['%I:%M %p', '%H:%M', '%d/%m %I:%M %p', '%d/%m %H:%M', '%m/%d %I:%M %p', '%m/%d %H:%M']


def _ui_text(key, fallback=''):
    try:
        with open(os.path.join(CONFIG_DIR, key), encoding='utf8') as f:
            return f.readline(2048).strip()
    except (OSError, UnicodeError):
        return fallback


def _ui_int(key, fallback):
    raw = _ui_text(key, '')
    return int(raw) if raw.isdigit() else fallback


def _indexed(*labels):
    return [(str(i), label) for i, label in enumerate(labels)]


class SettingsPanel:
    def _init_panel(self):
        self.set_pane = 'cats'
        self.set_cat = 0
        self.set_item = 0
        self.section_names = []
        self.sections = {}
        self.setting_values = {}
        self.editor = None
        self.dialog = None
        self.pending = None
        self.notice = ''
        self.notice_until = 0
        self.busy_start = 0
        self.last_read = 0
        self._last_confirm = -1
        for name, value in UI_LOCAL.items():
            setattr(self, name, value)
        self._sync_ui()

    def _sync_ui(self):
        self.clock_on = _ui_int('visual/clock', 1)
        self.battery_style = _ui_int('visual/battery', 2)
        self.clock_format = _ui_int('clock/notation', 1)
        self.name_style = _ui_int('visual/name', 0)
        self.dash = _ui_int('visual/dash', 0)
        self.key_delay = max(0.04, min(0.8, _ui_int('settings/advanced/repeat_delay', 240) / 1000))
        self.key_repeat = max(0.025, min(0.5, _ui_int('settings/advanced/accelerate', 96) / 1000))
        self.clock_custom = _ui_text('clock/custom')[:48]

    def _title(self, game):
        name = game['name']
        if self.name_style in (1, 3):
            name = re.sub(r'\[[^\]]*\]', '', name)
        if self.name_style in (2, 3):
            name = re.sub(r'\([^)]*\)', '', name)
        if self.dash:
            name = name.replace(' - ', ': ')
        return name.strip() or game['name']

    def _clock(self):
        if not self.clock_on:
            return ''
        fmt = CLOCK_FORMATS[self.clock_format] if 0 <= self.clock_format < len(CLOCK_FORMATS) else self.clock_custom
        if not fmt or not re.fullmatch(r'[a-zA-Z0-9 %/:.年月日时分秒_-]+', fmt) or re.search(r'%[0-9]', fmt):
            fmt = '%H:%M'
        try:
            return time.strftime(fmt)[:22]
        except (ValueError, OverflowError):
            return time.strftime('%H:%M')

    def _open_settings(self):
        self._stop_hold()
        self.set_pane = 'cats'
        self.set_item = 0
        self.editor = None
        self.dialog = None
        self.notice = ''
        self._reload_sections()
        self.view = 'settings'

    def _build_sections(self):
        on_off = _indexed('关闭', '开启')
        show_hide = _indexed('隐藏', '显示')
        _, total, free, _ = self.storage_info
        return {
            '外观与音效': [
                ('cs:sfx_enabled', '界面音效', on_off, 'local'),
                ('cs:sfx_volume', '音效音量', [(str(i), f'{i}%') for i in range(0, 101, 10)], 'local'),
                ('cs:accent', '焦点颜色', _indexed('青蓝渐变', '青绿', '天空蓝', '琥珀', '白色'), 'local'),
                ('cs:motion', '过渡动画', on_off, 'local'),
                ('cs:badge', '封面收藏标记', show_hide, 'local'),
                ('cs:wifi_icon', '顶部无线图标', show_hide, 'local'),
            ],
            '游戏库': [
                ('cs:home_max_games', '首页游戏数', [(str(n), f'{n} 款') for n in (8, 10, 12)], 'local'),
                ('cs:lib_zoom', '游戏库布局', _indexed('列表', '最小', '3 排', '最大'), 'local'),
                ('rescan', '重新扫描游戏与封面', [], 'action', '保留收藏、最近游玩和现有存档'),
            ],
            '关于与切换': [
                ('model', '主机型号', [], 'info', '由系统自动适配'),
                ('version', '前端版本', [], 'info', 'CubeSwitch / muOS 2606.0+'),
                ('library', '游戏库', [], 'info', f'{len(self.games)} 款 · {len(self.systems)} 平台'),
                ('favs', '已收藏', [], 'info', f'{len(self.favorites)} 款'),
                ('free', 'TF1 可用空间', [], 'info', f'{free:.1f} / {total:.1f} GB'),
                ('compat:config', '打开原生系统设置', [], 'action', '进入 muOS 设置，按 B 返回 CubeSwitch'),
                ('compat:fallback', '切回原版桌面', [], 'action', '停用 CubeSwitch，需在应用中重新启用'),
            ],
        }

    def _reload_sections(self):
        self._read_status()
        self._sync_ui()
        previous = self.section_names[self.set_cat] if self.section_names else ''
        self.sections = self._build_sections()
        self.section_names = list(self.sections)
        self.set_cat = self.section_names.index(previous) if previous in self.sections else 0
        rows = self._rows()
        self.set_item = self._selectable(min(self.set_item, max(0, len(rows) - 1)))
        self._read_section()

    def _rows(self):
        return self.sections[self.section_names[self.set_cat]] if self.section_names else []

    def _selectable(self, index):
        rows = self._rows()
        if not rows:
            return 0
        index = max(0, min(index, len(rows) - 1))
        if rows[index][3] != 'header':
            return index
        for i in list(range(index + 1, len(rows))) + list(range(index - 1, -1, -1)):
            if rows[i][3] != 'header':
                return i
        return index

    def _step_item(self, index, delta):
        rows = self._rows()
        direction = 1 if delta > 0 else -1
        for _ in range(abs(delta)):
            j = index + direction
            while 0 <= j < len(rows) and rows[j][3] == 'header':
                j += direction
            if not 0 <= j < len(rows):
                break
            index = j
        return index

    def _read_section(self):
        vals = {}
        for row in self._rows():
            key, _, _, effect = row[:4]
            if effect == 'header':
                continue
            if effect in ('info', 'action'):
                vals[key] = row[4]
            elif effect == 'local':
                vals[key] = str(int(getattr(self, key[3:])))
        self.setting_values = vals
        self.last_read = time.monotonic()

    def _message(self, msg):
        self.notice = msg
        self.notice_until = time.monotonic() + 3.0

    def _note(self, row):
        if row[3] == 'action':
            return row[4]
        return ''

    def _edit(self, row):
        self._stop_hold()
        self._read_section()
        raw = self.setting_values[row[0]]
        options = list(row[2])
        keys = [k for k, _ in options]
        if raw not in keys:
            label = self._format(row, raw)
            at = 0
            try:
                at = next((i for i, k in enumerate(keys) if float(k) > float(raw)), len(keys))
            except ValueError:
                pass
            options.insert(at, (raw, label))
        self.editor = {
            'row': row,
            'raw': raw,
            'options': options,
            'index': next(i for i, v in enumerate(options) if v[0] == raw),
        }
        self.play_sfx('confirm')

    def _format(self, row, raw):
        _, _, options, effect = row[:4]
        if effect == 'action':
            return '›'
        if effect == 'info':
            return raw
        return next((v for k, v in options if k == raw), raw)

    def _confirm(self, title, detail, callback):
        self._stop_hold()
        self.dialog = (title, detail, callback)
        self.play_sfx('filter_open')

    def _edit_input(self, act):
        ed = self.editor
        options = ed['options']
        if act == 'B':
            self.editor = None
            self._stop_hold()
            self.play_sfx('back')
            return
        if act in ('LEFT', 'RIGHT', 'UP', 'DOWN', 'L1', 'R1'):
            step = 10 if act in ('L1', 'R1') or (act in ('UP', 'DOWN') and len(options) > 40) else 1
            delta = step if act in ('RIGHT', 'UP', 'R1') else -step
            idx = max(0, min(len(options) - 1, ed['index'] + delta))
            if idx == ed['index'] and len(options) == 2 and self.held_act is None:
                idx = 1 - idx
            if idx != ed['index']:
                ed['index'] = idx
                self.play_sfx('nav_action')
            return
        if act != 'A':
            return
        self._stop_hold()
        raw = ed['raw']
        value, _ = options[ed['index']]
        if value == raw:
            self.editor = None
            self.play_sfx('back')
            return
        self._commit(ed['row'], raw, value)

    def _commit(self, row, old, value):
        key, _, options, _ = row[:4]
        self.editor = None
        attr = key[3:]
        before = getattr(self, attr)
        try:
            if value not in dict(options) or attr not in UI_LOCAL:
                raise ValueError
            setattr(self, attr, int(value))
            self._save_state()
        except (OSError, ValueError):
            setattr(self, attr, before)
            self._message('保存失败，已保留原设置')
            return
        if attr == 'home_max_games':
            self._rebuild_home()
        if attr == 'lib_zoom':
            self._rebuild_library()
        self._apply_style()
        self._read_section()
        self.play_sfx('confirm')

    def _start_job(self, key, func):
        if self.pending:
            return
        self._stop_hold()
        self.busy_start = time.monotonic()
        result = {'key': key, 'error': False, 'msg': ''}

        def work():
            try:
                result['msg'] = func() or '已完成'
            except Exception:
                result['error'] = True
                result['msg'] = '操作失败，请检查设备及可用空间'

        import threading
        thread = threading.Thread(target=work, name='settings-apply')
        self.pending = (thread, result)
        thread.start()

    def _tick_settings(self):
        if self.view != 'settings':
            return False
        if self.pending:
            thread, result = self.pending
            if thread.is_alive():
                return False
            self.pending = None
            self._stop_hold()
            if not result['error'] and result['key'] == 'rescan':
                self._load_library()
                self._rebuild_home()
                self._rebuild_library()
            self._reload_sections()
            self._apply_style()
            self._message(result['msg'])
            self.play_sfx('bump' if result['error'] else 'confirm')
            return True
        return False

    def _action(self, key):
        if key.startswith('compat:'):
            self.play_sfx('confirm')
            self.exit_cmd = {'compat:config': 'ACTION|config', 'compat:fallback': 'POWER|fallback'}[key]
            self.running = False
            return
        if key == 'rescan':
            self._start_job(key, self._scan_library)
            return

    def _input_settings(self, act):
        if self.pending:
            return
        self.notice = ''
        if self.dialog:
            if act == 'B':
                self.dialog = None
                self._stop_hold()
                self.play_sfx('back')
            elif act == 'A':
                callback = self.dialog[2]
                self.dialog = None
                self._stop_hold()
                callback()
            return
        if self.editor:
            self._edit_input(act)
            return
        step = {'UP': -1, 'DOWN': 1, 'L1': -6, 'R1': 6}.get(act, 0)
        if self.set_pane == 'cats':
            if act == 'B':
                self.view = 'home'
                self.home_zone = 'profile'
                self._stop_hold()
                self.play_sfx('back')
            elif act in ('A', 'RIGHT'):
                self.set_pane = 'items'
                self._stop_hold()
                self.play_sfx('nav_action')
            elif step:
                self.set_cat = max(0, min(len(self.section_names) - 1, self.set_cat + step))
                self.set_item = self._selectable(0)
                self._read_section()
                self.play_sfx('nav_action')
        elif act == 'B':
            self.set_pane = 'cats'
            self._stop_hold()
            self.play_sfx('back')
        elif step:
            rows = self._rows()
            if not rows:
                return
            target = self._step_item(self.set_item, step)
            if target != self.set_item:
                self.set_item = target
                self.play_sfx('nav_action')
            else:
                self.play_sfx('bump')
        elif act == 'A':
            rows = self._rows()
            if not rows:
                return
            row = rows[self.set_item]
            if row[3] == 'header':
                return
            if row[3] == 'action':
                if row[0] == 'compat:config':
                    self._action(row[0])
                else:
                    self._confirm(row[1], row[4] or '确认执行此操作？', lambda: self._action(row[0]))
            elif row[3] != 'info':
                self._edit(row)

    def _setting_hints(self):
        if self.pending:
            return []
        if self.dialog:
            return [('b', '取消'), ('a', '确认')]
        if self.editor:
            return [('directions', '调整'), ('b', '取消'), ('a', '确认')]
        if self.set_pane == 'cats':
            return [('b', '返回'), ('a', '选择')]
        rows = self._rows()
        if not rows or rows[self.set_item][3] in ('info', 'header'):
            return [('b', '返回')]
        return [('b', '返回'), ('a', '选择' if rows[self.set_item][3] == 'action' else '编辑')]

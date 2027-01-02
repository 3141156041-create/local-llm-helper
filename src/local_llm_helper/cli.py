# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-078f4c32-14504308
"""向导 CLI：无参数进入交互式一键部署。支持 10 大语言（--lang，默认 zh-CN）。"""
import argparse
import subprocess
import sys

from . import installer, updates
from .catalog import CATALOG, USE_CASES
from .hardware import Hardware, detect
from .i18n import DEFAULT_LANG, detect_lang, model_note, normalize_lang, t, tier_label, use_case_label
from .recommend import recommend, tier

_SUBCOMMANDS = ("detect", "recommend", "list", "deploy")


def show_hardware(hw: Hardware, lang: str = DEFAULT_LANG):
    # hardware.py 无独显时返回中文哨兵字符串，显示层按语言翻译
    gpu = t("gpu_none", lang) if hw.gpu == "未检测到独显" else hw.gpu
    print(t("hw_system", lang, os_name=hw.os_name, cpu=hw.cpu, cores=hw.cpu_cores))
    print(t("hw_memory", lang, ram=hw.ram_gb, gpu=gpu)
          + (t("hw_vram", lang, vram=hw.vram_gb) if hw.vram_gb else "")
          + (t("hw_unified", lang) if hw.apple_silicon else ""))
    if hw.disk_free_gb:
        print(f"disk free: {hw.disk_free_gb} GB")


def show_recommend(hw: Hardware, use_case: str, lang: str = DEFAULT_LANG):
    print(t("recommend_title", lang, use_case=use_case_label(use_case, lang)))
    picks = recommend(hw, use_case)
    for i, (m, tr) in enumerate(picks, 1):
        print(f"  {i}. {m.name} [{m.platform}] {m.size_gb}GB {tier_label(tr, lang)}")
        how = (f"ollama pull {m.tag}" if getattr(m, "engine", "ollama") == "ollama"
               else "ComfyUI")
        print(f"     {model_note(m.tag, lang, m.note)}  →  {how}")
    return picks


def ensure_ollama(yes: bool, lang: str = DEFAULT_LANG) -> bool:
    if installer.ollama_installed():
        print(t("ollama_installed", lang))
        return True
    desc, cmd = installer.install_command(lang)
    print(t("ollama_missing", lang, desc=desc))
    if not yes:
        print(t("need_yes_install", lang))
        return False
    ok, message = installer.install_ollama(lang)
    if not ok and message:
        print(message)
    return ok


def deploy(tag: str, yes: bool, do_chat: bool = True, lang: str = DEFAULT_LANG) -> int:
    model = next((m for m in CATALOG if m.tag == tag), None)
    if model is not None and getattr(model, "engine", "ollama") != "ollama":
        print(model.note)
        print("ComfyUI: https://github.com/comfyanonymous/ComfyUI")
        return 0
    if not ensure_ollama(yes, lang):
        return 1
    if tag in installer.installed_models():
        print(t("model_downloaded", lang, tag=tag))
    elif not yes:
        print(t("will_download", lang, tag=tag))
        return 0
    elif installer.pull(tag, lang) != 0:
        print(t("download_failed", lang))
        return 1
    print(t("deploy_done", lang))
    print(t("chat_cmd", lang, tag=tag))
    print(t("webui_hint", lang, cmd=installer.webui_command(lang)))
    if do_chat and yes:
        return installer.chat(tag, lang)
    return 0


def wizard(lang: str = DEFAULT_LANG) -> int:
    print(t("wizard_title", lang))
    hw = detect()
    show_hardware(hw, lang)
    print(t("wizard_use_q", lang))
    keys = list(USE_CASES)
    for i, k in enumerate(keys, 1):
        print(f"  {i}. {use_case_label(k, lang)}")
    choice = input(t("wizard_use_prompt", lang)).strip()
    use_case = keys[int(choice) - 1] if choice.isdigit() and 1 <= int(choice) <= len(keys) else "general"
    picks = show_recommend(hw, use_case, lang)
    if not picks:
        print(t("wizard_no_picks", lang))
        return 1
    choice = input(t("wizard_pick_prompt", lang)).strip()
    idx = int(choice) - 1 if choice.isdigit() and 1 <= int(choice) <= len(picks) else 0
    model = picks[idx][0]
    confirm = input(t("wizard_confirm", lang, name=model.name, size=model.size_gb))
    if confirm.lower() != "y":
        print(t("wizard_cancelled", lang))
        return 0
    return deploy(model.tag, yes=True, lang=lang)


def _extract_lang(argv):
    """在子命令之前找 --lang 的值（help 文案需要先定语言）。"""
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in _SUBCOMMANDS:
            break
        if arg == "--lang" and i + 1 < len(argv):
            return argv[i + 1]
        if arg.startswith("--lang="):
            return arg.split("=", 1)[1]
        i += 1
    return None


def _formatter_class(lang: str):
    """把 argparse 自带的 usage: 前缀也换成当前语言。"""
    class _Formatter(argparse.HelpFormatter):
        def _format_usage(self, usage, actions, groups, prefix):
            if prefix is None:
                prefix = t("usage_label", lang) + " "
            return super()._format_usage(usage, actions, groups, prefix)
    return _Formatter


def _make_parser(lang: str, **kwargs):
    p = argparse.ArgumentParser(add_help=False,
                                formatter_class=_formatter_class(lang), **kwargs)
    p.add_argument("-h", "--help", action="help", help=t("help_help", lang))
    # argparse 分组标题（options / positional arguments）本地化
    if getattr(p, "_optionals", None) is not None:
        p._optionals.title = t("options_label", lang)
    if getattr(p, "_positionals", None) is not None:
        p._positionals.title = t("positional_label", lang)
    return p


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    raw_lang = _extract_lang(argv)
    lang = normalize_lang(raw_lang) if raw_lang is not None else detect_lang()

    p = _make_parser(lang, prog="local-llm-helper", description=t("app_description", lang))
    p.add_argument("--lang", metavar="LANG", default=None, help=t("help_lang", lang))
    sub = p.add_subparsers(dest="cmd", parser_class=lambda **kw: _make_parser(lang, **kw))
    sub.add_parser("detect", help=t("help_detect", lang))
    sub.add_parser("update", help="online update: model list + software check")
    r = sub.add_parser("recommend", help=t("help_recommend", lang))
    r.add_argument("--use", choices=list(USE_CASES), default="general", help=t("help_use", lang))
    r.add_argument("--ram", type=float, help=t("help_ram", lang))
    r.add_argument("--vram", type=float, help=t("help_vram", lang))
    sub.add_parser("list", help=t("help_list", lang))
    d = sub.add_parser("deploy", help=t("help_deploy", lang))
    d.add_argument("tag", help=t("help_tag", lang))
    d.add_argument("--yes", action="store_true", help=t("help_yes", lang))
    d.add_argument("--no-chat", action="store_true", help=t("help_no_chat", lang))
    args = p.parse_args(argv)

    if args.cmd is None:
        return wizard(lang)
    if args.cmd == "update":
        result = updates.check_all()
        cat, soft = result["catalog"], result["software"]
        print(f"catalog {cat['version']} ({cat['count']} models) "
              f"{'ok' if cat['ok'] else cat.get('error', '')}")
        print(f"software {soft['current']} -> {soft['latest'] or '?'}"
              f"{' (update available: ' + soft['url'] + ')' if soft['update'] else ''}")
        return 0
    if args.cmd == "detect":
        show_hardware(detect(), lang)
        return 0
    if args.cmd == "list":
        hw = detect()
        for m in CATALOG:
            how = (f"ollama pull {m.tag}"
                   if getattr(m, "engine", "ollama") == "ollama" else "ComfyUI")
            print(f"{m.name:28s} [{m.platform}] {m.size_gb:5.1f}GB  "
                  f"{tier_label(tier(m, hw), lang):18s} {how}")
        return 0
    if args.cmd == "recommend":
        hw = detect()
        if args.ram:
            hw.ram_gb = args.ram
        if args.vram is not None:
            hw.vram_gb = args.vram
        show_hardware(hw, lang)
        show_recommend(hw, args.use, lang)
        return 0
    if args.cmd == "deploy":
        return deploy(args.tag, yes=args.yes, do_chat=not args.no_chat, lang=lang)
    return 0


if __name__ == "__main__":
    sys.exit(main())

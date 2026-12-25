#!/usr/bin/env python3
"""Apply JDCOM branding to a clean RustDesk 1.5.5 checkout.

Usage: python3 apply_branding.py /path/to/rustdesk-checkout
Run from anywhere; assets are resolved relative to this script.
Failures are loud: every expected source snippet must match exactly once.
"""
from pathlib import Path
import shutil
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
RES = HERE / "res"

INTERNAL_NAME = "JDCOM-Remote"
DISPLAY_NAME = "JDCOM 원격"
ORG = "JDCOM"
SERVER = "jdcom.synology.me"
PUBKEY = "eOPjodKCJYapGl2EXyazyN6BCfbQuZ3P9Ya9WIgChyw="


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"[branding] expected exactly 1 match for {label}, found {count}")
    return text.replace(old, new, 1)


def patch(root: Path, rel: str, replacements: list[tuple[str, str, str]]) -> None:
    p = root / rel
    if not p.is_file():
        raise SystemExit(f"[branding] missing source file: {p}")
    text = p.read_text(encoding="utf-8")
    for old, new, label in replacements:
        text = replace_once(text, old, new, f"{rel}: {label}")
    p.write_text(text, encoding="utf-8", newline="")
    print(f"[branding] patched {rel}")


def copy_assets(root: Path) -> None:
    pairs = [
        ("assets/icon.ico", "flutter/assets/icon.ico"),
        ("assets/icon.png", "flutter/assets/icon.png"),
        ("assets/icon.svg", "flutter/assets/icon.svg"),
        ("assets/logo.png", "flutter/assets/logo.png"),
        ("assets/logo_light.png", "flutter/assets/logo_light.png"),
        ("assets/logo_dark.png", "flutter/assets/logo_dark.png"),
        ("assets/icon.ico", "flutter/windows/runner/resources/app_icon.ico"),
        ("res/32x32.png", "res/32x32.png"),
        ("res/64x64.png", "res/64x64.png"),
        ("res/128x128.png", "res/128x128.png"),
        ("res/128x128@2x.png", "res/128x128@2x.png"),
        ("res/icon.png", "res/icon.png"),
        ("res/icon.ico", "res/icon.ico"),
        ("res/tray-icon.ico", "res/tray-icon.ico"),
    ]
    for src_rel, dst_rel in pairs:
        src = HERE / src_rel
        dst = root / dst_rel
        if not src.is_file():
            raise SystemExit(f"[branding] missing branding asset: {src}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"[branding] copied {src_rel} -> {dst_rel}")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: apply_branding.py <rustdesk checkout>")
    root = Path(sys.argv[1]).resolve()
    if not (root / "libs/hbb_common/src/config.rs").is_file():
        raise SystemExit(f"[branding] not a RustDesk checkout with submodules: {root}")

    # --- server / app identity + numeric OTP default -----------------------
    patch(
        root,
        "libs/hbb_common/src/config.rs",
        [
            (
                'pub static ref ORG: RwLock<String> = RwLock::new("com.carriez".to_owned());',
                f'pub static ref ORG: RwLock<String> = RwLock::new("{ORG}".to_owned());',
                "ORG",
            ),
            (
                'pub static ref APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());',
                f'pub static ref APP_NAME: RwLock<String> = RwLock::new("{INTERNAL_NAME}".to_owned());',
                "APP_NAME",
            ),
            (
                'pub const RENDEZVOUS_SERVERS: &[&str] = &["rs-ny.rustdesk.com"];',
                f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{SERVER}"];',
                "RENDEZVOUS_SERVERS",
            ),
            (
                'pub const RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=";',
                f'pub const RS_PUB_KEY: &str = "{PUBKEY}";',
                "RS_PUB_KEY",
            ),
            (
                """    pub fn get_options() -> HashMap<String, String> {
        let mut res = DEFAULT_SETTINGS.read().unwrap().clone();
        res.extend(CONFIG2.read().unwrap().options.clone());
        res.extend(OVERWRITE_SETTINGS.read().unwrap().clone());
        res
    }""",
                """    pub fn get_options() -> HashMap<String, String> {
        let mut res = DEFAULT_SETTINGS.read().unwrap().clone();
        res.extend(CONFIG2.read().unwrap().options.clone());
        res.extend(OVERWRITE_SETTINGS.read().unwrap().clone());
        res.entry(keys::OPTION_ALLOW_NUMERNIC_ONE_TIME_PASSWORD.to_owned())
            .or_insert_with(|| "Y".to_owned());
        res
    }""",
                "get_options numeric OTP default",
            ),
            (
                """    pub fn get_option(k: &str) -> String {
        get_or(
            &OVERWRITE_SETTINGS,
            &CONFIG2.read().unwrap().options,
            &DEFAULT_SETTINGS,
            k,
        )
        .unwrap_or_default()
    }""",
                """    pub fn get_option(k: &str) -> String {
        let value = get_or(
            &OVERWRITE_SETTINGS,
            &CONFIG2.read().unwrap().options,
            &DEFAULT_SETTINGS,
            k,
        )
        .unwrap_or_default();
        if value.is_empty() && k == keys::OPTION_ALLOW_NUMERNIC_ONE_TIME_PASSWORD {
            return "Y".to_owned();
        }
        value
    }""",
                "get_option numeric OTP default",
            ),
        ],
    )

    # --- user-facing display name (internal paths stay ASCII-safe) --------
    patch(
        root,
        "src/common.rs",
        [
            (
                """#[inline]
pub fn get_app_name() -> String {
    hbb_common::config::APP_NAME.read().unwrap().clone()
}
""",
                """#[inline]
pub fn get_app_name() -> String {
    hbb_common::config::APP_NAME.read().unwrap().clone()
}

/// User-facing product name. Internal paths, service and registry keys use
/// `APP_NAME` (ASCII), while every window label and translated string uses this.
pub const APP_DISPLAY_NAME: &str = "JDCOM 원격";

#[inline]
pub fn get_display_app_name() -> String {
    APP_DISPLAY_NAME.to_owned()
}

// Exported markers so build verification can find the branding strings in the DLL.
#[used]
#[no_mangle]
pub static JDCOM_DISPLAY_NAME_UTF8: &str = APP_DISPLAY_NAME;

#[used]
#[no_mangle]
pub static JDCOM_INTERNAL_NAME_UTF8: &str = "JDCOM-Remote";
""",
                "APP_DISPLAY_NAME helper",
            )
        ],
    )

    patch(
        root,
        "src/lang.rs",
        [
            (
                "                let app_name = crate::get_app_name();",
                "                let app_name = crate::get_display_app_name();",
                "translation app name",
            ),
        ],
    )
    patch(
        root,
        "src/flutter.rs",
        [
            (
                """pub unsafe extern "C" fn get_rustdesk_app_name(buffer: *mut u16, length: i32) -> i32 {
    let name = crate::platform::wide_string(&crate::get_app_name());""",
                """pub unsafe extern "C" fn get_rustdesk_app_name(buffer: *mut u16, length: i32) -> i32 {
    let name = crate::platform::wide_string(&crate::get_display_app_name());""",
                "window title export",
            ),
        ],
    )
    patch(
        root,
        "src/ui_interface.rs",
        [
            (
                """pub fn get_app_name() -> String {
    crate::get_app_name()
}""",
                """pub fn get_app_name() -> String {
    crate::get_display_app_name()
}""",
                "Flutter UI app name",
            ),
        ],
    )
    patch(
        root,
        "src/ui.rs",
        [
            (
                "    frame.set_title(&crate::get_app_name());",
                "    frame.set_title(&crate::get_display_app_name());",
                "Sciter frame title",
            ),
        ],
    )
    patch(
        root,
        "src/tray.rs",
        [
            (
                '                crate::get_app_name(),\n                translate("Service is running".to_owned()),',
                '                crate::get_display_app_name(),\n                translate("Service is running".to_owned()),',
                "tray tooltip service",
            ),
            (
                '                crate::get_app_name(),\n                translate("Ready".to_owned()),',
                '                crate::get_display_app_name(),\n                translate("Ready".to_owned()),',
                "tray tooltip ready",
            ),
        ],
    )

    # --- Windows executable / resource metadata ---------------------------
    patch(
        root,
        "flutter/windows/runner/main.cpp",
        [
            (
                '  std::wstring app_name = L"RustDesk";',
                '  std::wstring app_name = L"JDCOM \\uC6D0\\uACA9";',
                "runner fallback title",
            ),
        ],
    )
    patch(
        root,
        "flutter/windows/runner/Runner.rc",
        [
            ('            VALUE "CompanyName", "Purslane Tech Pte. Ltd." "\\0"', '            VALUE "CompanyName", "JDCOM (제이디컴)" "\\0"', "CompanyName"),
            ('            VALUE "FileDescription", "RustDesk Remote Desktop" "\\0"', '            VALUE "FileDescription", "JDCOM 원격 Remote Desktop" "\\0"', "FileDescription"),
            ('            VALUE "InternalName", "rustdesk" "\\0"', '            VALUE "InternalName", "JDCOM-Remote" "\\0"', "InternalName"),
            ('            VALUE "LegalCopyright", "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved." "\\0"', '            VALUE "LegalCopyright", "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved. JDCOM custom build." "\\0"', "LegalCopyright"),
            ('            VALUE "OriginalFilename", "rustdesk.exe" "\\0"', '            VALUE "OriginalFilename", "JDCOM-Remote.exe" "\\0"', "OriginalFilename"),
            ('            VALUE "ProductName", "RustDesk" "\\0"', '            VALUE "ProductName", "JDCOM 원격" "\\0"', "ProductName"),
        ],
    )
    patch(
        root,
        "Cargo.toml",
        [
            ('LegalCopyright = "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved."\nProductName = "RustDesk"\nFileDescription = "RustDesk Remote Desktop"\nOriginalFilename = "rustdesk.exe"',
             'LegalCopyright = "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved. JDCOM custom build."\nProductName = "JDCOM 원격"\nFileDescription = "JDCOM 원격 Remote Desktop"\nOriginalFilename = "JDCOM-Remote.exe"',
             "Cargo winres metadata"),
        ],
    )

    patch(
        root,
        "libs/portable/Cargo.toml",
        [
            ('description = "RustDesk Remote Desktop"', 'description = "JDCOM 원격 Remote Desktop"', "portable description"),
            ('LegalCopyright = "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved."\nProductName = "RustDesk"\nOriginalFilename = "rustdesk.exe"\nFileDescription = "RustDesk Remote Desktop"',
             'LegalCopyright = "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved. JDCOM custom build."\nProductName = "JDCOM 원격"\nOriginalFilename = "JDCOM-Remote.exe"\nFileDescription = "JDCOM 원격 Remote Desktop"',
             "portable winres metadata"),
        ],
    )

    # --- Flutter hard-coded title in tab bar ------------------------------
    patch(
        root,
        "flutter/lib/desktop/widgets/tabbar_widget.dart",
        [
            (
                """                            child: const Text(
                              "RustDesk",
                              style: TextStyle(fontSize: 13),
                            ).marginOnly(left: 2))""",
                """                            child: Text(
                              appName,
                              style: TextStyle(fontSize: 13),
                            ).marginOnly(left: 2))""",
                "tabbar title",
            ),
        ],
    )

    copy_assets(root)
    print(f"[branding] done: {DISPLAY_NAME} ({INTERNAL_NAME}), server {SERVER}")


if __name__ == "__main__":
    main()

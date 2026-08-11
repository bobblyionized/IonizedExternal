#!/usr/bin/env python3
"""
Ionized External - Offset Auto-Updater
Fetches latest Roblox offsets from NtReadVirtualMemory/Roblox-Offsets-Website
and writes them to native/include/offsets.h
"""

import urllib.request
import re
import sys
import os

OFFSETS_URL = "https://raw.githubusercontent.com/NtReadVirtualMemory/Roblox-Offsets-Website/main/offsets_structured.hpp"
OUTPUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "native", "include", "offsets.h")

HEADER_TEMPLATE = """#pragma once
#include <cstdint>

// Roblox Version: {version}
// Source: https://github.com/NtReadVirtualMemory/Roblox-Offsets-Website
//
// WARNING: These offsets break on every Roblox update!
// Run update_offsets.py to fetch the latest.

namespace offsets {{

{namespaces}
}}
"""

def fetch_offsets():
    print(f"[*] Fetching offsets from GitHub...")
    req = urllib.request.Request(OFFSETS_URL, headers={"User-Agent": "IonizedExternal/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8")

def parse_offsets(raw):
    version = "unknown"
    ver_match = re.search(r'Roblox Version:\s*(version-\S+)', raw)
    if ver_match:
        version = ver_match.group(1)

    namespaces = {}
    current_ns = None

    for line in raw.splitlines():
        line = line.strip()

        ns_match = re.match(r'namespace\s+(\w+)\s*\{', line)
        if ns_match:
            current_ns = ns_match.group(1)
            if current_ns != "offsets":
                namespaces[current_ns] = []
            continue

        if line == '}' and current_ns and current_ns != "offsets":
            current_ns = None
            continue

        if current_ns and current_ns != "offsets":
            const_match = re.match(
                r'(?:inline\s+)?constexpr\s+uintptr_t\s+(\w+)\s*=\s*(0x[0-9A-Fa-f]+|0|\d+)\s*;',
                line
            )
            if const_match:
                name = const_match.group(1)
                value = const_match.group(2)
                namespaces[current_ns].append((name, value))

    return version, namespaces

def format_offsets(version, namespaces):
    ns_blocks = []
    for ns_name, entries in namespaces.items():
        lines = [f"    namespace {ns_name} {{"]
        for name, value in entries:
            lines.append(f"        inline constexpr uintptr_t {name} = {value};")
        lines.append("    }")
        ns_blocks.append("\n".join(lines))

    return HEADER_TEMPLATE.format(
        version=version,
        namespaces="\n\n".join(ns_blocks)
    )

def check_critical_offsets(namespaces):
    critical = {
        "Instance": ["Children", "Parent", "Name", "ClassDescriptor"],
        "Pointer": ["TaskScheduler", "FakeDataModelPointer"],
        "TaskScheduler": ["JobStart", "JobEnd"],
        "ModuleScript": ["ModuleScriptByteCode"],
    }
    missing = []
    for ns, keys in critical.items():
        if ns not in namespaces:
            missing.append(f"  Missing namespace: {ns}")
            continue
        ns_keys = {k for k, v in namespaces[ns]}
        for key in keys:
            if key not in ns_keys:
                missing.append(f"  Missing {ns}::{key}")
    return missing

def main():
    try:
        raw = fetch_offsets()
    except Exception as e:
        print(f"[!] Failed to fetch offsets: {e}")
        sys.exit(1)

    version, namespaces = parse_offsets(raw)
    print(f"[*] Parsed {sum(len(v) for v in namespaces.values())} offsets across {len(namespaces)} namespaces")
    print(f"[*] Roblox version: {version}")

    missing = check_critical_offsets(namespaces)
    if missing:
        print("[!] WARNING - Missing critical offsets:")
        for m in missing:
            print(m)
        print("[!] The executor may not work correctly!")

    content = format_offsets(version, namespaces)

    old_version = None
    if os.path.exists(OUTPUT_PATH):
        with open(OUTPUT_PATH, "r") as f:
            old = f.read()
            old_match = re.search(r'Roblox Version:\s*(version-\S+)', old)
            if old_match:
                old_version = old_match.group(1)

    if old_version == version:
        print(f"[=] Offsets already up to date ({version})")
        return

    with open(OUTPUT_PATH, "w") as f:
        f.write(content)

    if old_version:
        print(f"[+] Updated offsets: {old_version} -> {version}")
    else:
        print(f"[+] Wrote offsets for {version}")
    print(f"[+] Output: {OUTPUT_PATH}")

    # Reminder about hardcoded offsets
    print("\n[!] IMPORTANT: Also check these files for hardcoded offsets:")
    print("    - native/include/instance_utils.h (Parent offset)")
    print("    - native/src/execution/executor.h (Parent offset in FindUnloadedModule)")

if __name__ == "__main__":
    main()

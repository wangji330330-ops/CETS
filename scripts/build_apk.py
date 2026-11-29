"""Build a signed APK without Gradle: aapt2 + javac + d8 + zipalign + apksigner.

构建在纯 ASCII 路径（C:\\cet4build）下进行，避免 aapt2 对中文路径的兼容问题；
最终产物与版本清单写回项目目录。

用法：
  python scripts/build_apk.py
  python scripts/build_apk.py --code 2 --name 1.0.1 --notes "更新内容"
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import time
import zipfile

ROOT = r"E:\大肥鱼\CETS"
BT = os.path.join(ROOT, "build_tools")
# 这些工具对非 ASCII 路径（本项目路径含中文）会报 "数据无效/Illegal byte sequence"，
# 因此把它们镜像到纯 ASCII 目录后再调用。
TOOLSROOT = r"C:\cet4tools"
JDK_SRC = os.path.join(BT, "jdk17", "jdk-17.0.21.1+2")
TOOLS_SRC = os.path.join(BT, "build-tools-34", "android-14")
JAR_SRC = os.path.join(BT, "platform-35", "android-35", "android.jar")

JDK = os.path.join(TOOLSROOT, "jdk")
TOOLS = os.path.join(TOOLSROOT, "bt")
ANDROID_JAR = os.path.join(TOOLSROOT, "android.jar")
AAPT2 = os.path.join(TOOLS, "aapt2.exe")
ZIPALIGN = os.path.join(TOOLS, "zipalign.exe")
APKSIGNER = os.path.join(TOOLS, "apksigner.bat")
D8 = os.path.join(TOOLS, "d8.bat")
JAVAC = os.path.join(JDK, "bin", "javac.exe")
KEYTOOL = os.path.join(JDK, "bin", "keytool.exe")

SRC = os.path.join(ROOT, "android-src")
BUILDROOT = r"C:\cet4build"
STAGE = os.path.join(BUILDROOT, "stage")
WORK = os.path.join(BUILDROOT, "work")
KS = os.path.join(BT, "cet4.keystore")
KS_PASS = "cet4sprint"
KS_ALIAS = "cet4"

SITE_EXCLUDE_DIRS = {"download", "_shots", "build_tools", "_build", "scripts", "data-src",
                     "android-src", ".git", "node_modules", "assets", "data"}
SITE_EXCLUDE_FILES = {"sw.js"}  # 原生壳里不需要 service worker


def run(cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", shell=False)
    if p.returncode != 0:
        print("!! FAILED:", " ".join(str(c) for c in cmd))
        print((p.stdout or "")[-3000:])
        print((p.stderr or "")[-3000:])
        raise SystemExit(1)
    return (p.stdout or "") + (p.stderr or "")


def stage_site():
    dst = os.path.join(STAGE, "assets", "www")
    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(ROOT):
        src = os.path.join(ROOT, name)
        if name in SITE_EXCLUDE_DIRS or name in SITE_EXCLUDE_FILES or name.startswith("_"):
            continue
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(dst, name), dirs_exist_ok=True)
        elif not name.endswith(".apk"):
            shutil.copy2(src, os.path.join(dst, name))
    # assets/ 与 data/ 需要包含（被排除在根目录复制之外）
    for d in ("assets", "data"):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(dst, d), dirs_exist_ok=True)
    total = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(dst) for f in fs)
    print(f"assets/www: {total/1024:.0f} KB")


def ensure_tools():
    os.makedirs(TOOLSROOT, exist_ok=True)
    if not os.path.exists(AAPT2):
        print("mirroring build-tools to ASCII path ...")
        shutil.copytree(TOOLS_SRC, TOOLS, dirs_exist_ok=True)
    if not os.path.exists(ANDROID_JAR):
        shutil.copy2(JAR_SRC, ANDROID_JAR)
    if not os.path.exists(JAVAC):
        print("mirroring JDK to ASCII path ...")
        shutil.copytree(JDK_SRC, JDK, dirs_exist_ok=True)


def ensure_keystore():
    if os.path.exists(KS):
        return
    print("creating keystore ...")
    run([KEYTOOL, "-genkeypair", "-keystore", KS, "-alias", KS_ALIAS, "-keyalg", "RSA",
         "-keysize", "2048", "-validity", "12000", "-storepass", KS_PASS, "-keypass", KS_PASS,
         "-dname", "CN=CET4 Sprint, OU=Study, O=Self, L=Local, ST=NA, C=CN"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", type=int, default=1)
    ap.add_argument("--name", default="1.0.0")
    ap.add_argument("--notes", default="首个版本：625 词卡、同义替换测验、写作翻译模板、13 天计划")
    args = ap.parse_args()

    for p in (JAR_SRC, TOOLS_SRC, JDK_SRC):
        if not os.path.exists(p):
            raise SystemExit("缺少工具源：" + p)
    ensure_tools()
    os.environ["JAVA_HOME"] = JDK
    os.environ["PATH"] = os.path.join(JDK, "bin") + os.pathsep + TOOLS + os.pathsep + os.environ.get("PATH", "")
    for p in (ANDROID_JAR, AAPT2, D8, ZIPALIGN, APKSIGNER, JAVAC):
        if not os.path.exists(p):
            raise SystemExit("缺少工具：" + p)

    shutil.rmtree(BUILDROOT, ignore_errors=True)
    for d in (os.path.join(STAGE, "res"), os.path.join(STAGE, "java"), os.path.join(WORK, "classes"),
              os.path.join(WORK, "dex")):
        os.makedirs(d, exist_ok=True)
    shutil.copytree(os.path.join(SRC, "res"), os.path.join(STAGE, "res"), dirs_exist_ok=True)
    shutil.copytree(os.path.join(SRC, "java"), os.path.join(STAGE, "java"), dirs_exist_ok=True)
    stage_site()

    manifest = open(os.path.join(SRC, "AndroidManifest.xml"), encoding="utf-8").read()
    manifest = manifest.replace('android:versionCode="1"', f'android:versionCode="{args.code}"')
    manifest = manifest.replace('android:versionName="1.0.0"', f'android:versionName="{args.name}"')
    man_path = os.path.join(STAGE, "AndroidManifest.xml")
    open(man_path, "w", encoding="utf-8").write(manifest)

    print("1/6 aapt2 compile ...")
    res_zip = os.path.join(WORK, "res.zip")
    run([AAPT2, "compile", "--dir", os.path.join(STAGE, "res"), "-o", res_zip])

    print("2/6 aapt2 link ...")
    base_apk = os.path.join(WORK, "base.apk")
    gen = os.path.join(WORK, "gen")
    run([AAPT2, "link", "-o", base_apk, "-I", ANDROID_JAR, "--manifest", man_path,
         "-R", res_zip, "-A", os.path.join(STAGE, "assets"), "--java", gen, "--auto-add-overlay"])

    print("3/6 javac ...")
    java_files = []
    for base in (os.path.join(STAGE, "java"), gen):
        for dp, _, fs in os.walk(base):
            java_files += [os.path.join(dp, f) for f in fs if f.endswith(".java")]
    run([JAVAC, "-encoding", "UTF-8", "-source", "8", "-target", "8", "-nowarn",
         "-bootclasspath", ANDROID_JAR, "-classpath", ANDROID_JAR,
         "-d", os.path.join(WORK, "classes")] + java_files)

    print("4/6 d8 ...")
    classes = []
    for dp, _, fs in os.walk(os.path.join(WORK, "classes")):
        classes += [os.path.join(dp, f) for f in fs if f.endswith(".class")]
    run([D8, "--lib", ANDROID_JAR, "--min-api", "21", "--output", os.path.join(WORK, "dex")] + classes)

    print("5/6 打包 classes.dex ...")
    dex = os.path.join(WORK, "dex", "classes.dex")
    if not os.path.exists(dex):
        raise SystemExit("d8 没有产出 classes.dex")
    unsigned = os.path.join(WORK, "unsigned.apk")
    shutil.copy2(base_apk, unsigned)
    with zipfile.ZipFile(unsigned, "a", zipfile.ZIP_DEFLATED) as z:
        z.write(dex, "classes.dex")
    aligned = os.path.join(WORK, "aligned.apk")
    run([ZIPALIGN, "-f", "-p", "4", unsigned, aligned])

    print("6/6 签名 ...")
    ensure_keystore()
    os.makedirs(os.path.join(ROOT, "download"), exist_ok=True)
    out_apk = os.path.join(ROOT, "download", "cet4.apk")
    if os.path.exists(out_apk):
        os.remove(out_apk)
    run([APKSIGNER, "sign", "--ks", KS, "--ks-pass", f"pass:{KS_PASS}",
         "--key-pass", f"pass:{KS_PASS}", "--ks-key-alias", KS_ALIAS, "--out", out_apk, aligned])
    print(run([APKSIGNER, "verify", "--print-certs", out_apk]))

    size = os.path.getsize(out_apk)
    sha = hashlib.sha256(open(out_apk, "rb").read()).hexdigest()
    version = {
        "versionCode": args.code,
        "versionName": args.name,
        "date": time.strftime("%Y-%m-%d"),
        "apk": "download/cet4.apk",
        "size": f"{size/1024/1024:.2f} MB",
        "sizeBytes": size,
        "sha256": sha,
        "notes": args.notes,
        "minSdk": 21
    }
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "version.json"), "w", encoding="utf-8") as f:
        json.dump(version, f, ensure_ascii=False, indent=2)
    print(json.dumps(version, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
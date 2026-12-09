def inject_top(filepath, code_block):
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()
    last_inc = 0
    for i, line in enumerate(lines):
        if line.startswith("#include"):
            last_inc = i
    lines.insert(last_inc + 1, "\n" + code_block + "\n")
    with open(filepath, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print(f"[OK] Top externs -> {filepath}")

def inject_after(filepath, anchor, code_block):
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()
    for i, line in enumerate(lines):
        if anchor in line:
            lines.insert(i + 1, code_block + "\n")
            with open(filepath, "w", encoding="utf-8") as f:
                f.writelines(lines)
            print(f"[OK] After '{anchor}' -> {filepath}")
            return
    raise RuntimeError(f"Anchor '{anchor}' not found in {filepath}")

def inject_before(filepath, anchor, code_block):
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()
    for i, line in enumerate(lines):
        if anchor in line:
            lines.insert(i, code_block + "\n")
            with open(filepath, "w", encoding="utf-8") as f:
                f.writelines(lines)
            print(f"[OK] Before '{anchor}' -> {filepath}")
            return
    raise RuntimeError(f"Anchor '{anchor}' not found in {filepath}")

# 1. fs/exec.c
inject_top("fs/exec.c", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern bool ksu_execveat_hook __read_mostly;
extern int ksu_handle_execveat(int *fd, struct filename **filename_ptr, void *argv, void *envp, int *flags);
extern int ksu_handle_execveat_sucompat(int *fd, struct filename **filename_ptr, void *argv, void *envp, int *flags);
#endif""")
inject_after("fs/exec.c", "return PTR_ERR(filename);", """#ifdef CONFIG_KSU_MANUAL_HOOK
if (unlikely(ksu_execveat_hook)) {
ksu_handle_execveat(&fd, &filename, &argv, &envp, &flags);
} else {
ksu_handle_execveat_sucompat(&fd, &filename, &argv, &envp, &flags);
}
#endif""")

# 2. fs/open.c
inject_top("fs/open.c", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern int ksu_handle_faccessat(int *dfd, const char __user **filename_user, int *mode, int *flags);
#endif""")
inject_before("fs/open.c", "if (mode & ~S_IRWXO)", """#ifdef CONFIG_KSU_MANUAL_HOOK
ksu_handle_faccessat(&dfd, &filename, &mode, NULL);
#endif""")

# 3. fs/read_write.c
inject_top("fs/read_write.c", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern bool ksu_vfs_read_hook __read_mostly;
extern int ksu_handle_vfs_read(struct file **file_ptr, char __user **buf_ptr, size_t *count_ptr, loff_t **pos);
#endif""")
inject_before("fs/read_write.c", "if (!(file->f_mode & FMODE_READ))", """#ifdef CONFIG_KSU_MANUAL_HOOK
if (unlikely(ksu_vfs_read_hook)) {
ksu_handle_vfs_read(&file, &buf, &count, &pos);
}
#endif""")

# 4. fs/stat.c
inject_top("fs/stat.c", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern int ksu_handle_stat(int *dfd, const char __user **filename_user, int *flags);
#endif""")
inject_before("fs/stat.c", "if ((flags & ~(AT_SYMLINK_NOFOLLOW", """#ifdef CONFIG_KSU_MANUAL_HOOK
ksu_handle_stat(&dfd, &filename, &flags);
#endif""")

# 5. drivers/input/input.c
inject_top("drivers/input/input.c", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern bool ksu_input_hook __read_mostly;
extern int ksu_handle_input_handle_event(unsigned int *type, unsigned int *code, int *value);
#endif""")
inject_after("drivers/input/input.c", "if (is_event_supported(type, dev->evbit, EV_MAX)) {", """#ifdef CONFIG_KSU_MANUAL_HOOK
if (unlikely(ksu_input_hook)) {
ksu_handle_input_handle_event(&type, &code, &value);
}
#endif""")

# 6. Fix missing KEY_TP_GESTURE_* codes for NVT_Touch_X00TD
with open("include/uapi/linux/input-event-codes.h", "r", encoding="utf-8") as f:
    iec_content = f.read()

if "KEY_TP_GESTURE_W" not in iec_content:
    inject_before("include/uapi/linux/input-event-codes.h", "#define KEY_MAX", """#define KEY_TP_GESTURE_C0x2f0
#define KEY_TP_GESTURE_E0x2f1
#define KEY_TP_GESTURE_S0x2f2
#define KEY_TP_GESTURE_V0x2f3
#define KEY_TP_GESTURE_W0x2f4
#define KEY_TP_GESTURE_Z0x2f5
""")

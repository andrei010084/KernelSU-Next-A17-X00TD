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
\tif (unlikely(ksu_execveat_hook)) {
\t\tksu_handle_execveat(&fd, &filename, &argv, &envp, &flags);
\t} else {
\t\tksu_handle_execveat_sucompat(&fd, &filename, &argv, &envp, &flags);
\t}
#endif""")

# 2. fs/open.c
inject_top("fs/open.c", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern int ksu_handle_faccessat(int *dfd, const char __user **filename_user, int *mode, int *flags);
#endif""")
inject_before("fs/open.c", "if (mode & ~S_IRWXO)", """#ifdef CONFIG_KSU_MANUAL_HOOK
\tksu_handle_faccessat(&dfd, &filename, &mode, NULL);
#endif""")

# 3. fs/read_write.c
inject_top("fs/read_write.c", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern bool ksu_vfs_read_hook __read_mostly;
extern int ksu_handle_vfs_read(struct file **file_ptr, char __user **buf_ptr, size_t *count_ptr, loff_t **pos);
#endif""")
inject_before("fs/read_write.c", "if (!(file->f_mode & FMODE_READ))", """#ifdef CONFIG_KSU_MANUAL_HOOK
\tif (unlikely(ksu_vfs_read_hook)) {
\t\tksu_handle_vfs_read(&file, &buf, &count, &pos);
\t}
#endif""")

# 4. fs/stat.c
inject_top("fs/stat.c", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern int ksu_handle_stat(int *dfd, const char __user **filename_user, int *flags);
#endif""")
inject_before("fs/stat.c", "if ((flags & ~(AT_SYMLINK_NOFOLLOW", """#ifdef CONFIG_KSU_MANUAL_HOOK
\tksu_handle_stat(&dfd, &filename, &flags);
#endif""")

# 5. drivers/input/input.c
inject_top("drivers/input/input.c", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern bool ksu_input_hook __read_mostly;
extern int ksu_handle_input_handle_event(unsigned int *type, unsigned int *code, int *value);
#endif""")
inject_after("drivers/input/input.c", "if (is_event_supported(type, dev->evbit, EV_MAX)) {", """#ifdef CONFIG_KSU_MANUAL_HOOK
\tif (unlikely(ksu_input_hook)) {
\t\tksu_handle_input_handle_event(&type, &code, &value);
\t}
#endif""")

# 6. kernel/reboot.c (Required by KernelSU-Next v3.4.0-legacy Kbuild)
inject_top("kernel/reboot.c", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg);
#endif""")
inject_before("kernel/reboot.c", "if (!ns_capable(pid_ns->user_ns, CAP_SYS_BOOT))", """#ifdef CONFIG_KSU_MANUAL_HOOK
\tksu_handle_sys_reboot(magic1, magic2, cmd, &arg);
#endif""")

# 7. kernel/sys.c (setresuid hook for v3.4.0-legacy)
inject_top("kernel/sys.c", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern int ksu_handle_setresuid(uid_t old_uid, uid_t new_uid);
#endif""")
inject_after("kernel/sys.c", "SYSCALL_DEFINE3(setresuid, uid_t, ruid, uid_t, euid, uid_t, suid)", """#ifdef CONFIG_KSU_MANUAL_HOOK
\tksu_handle_setresuid(from_kuid_munged(current_user_ns(), current_uid()), ruid);
#endif""")

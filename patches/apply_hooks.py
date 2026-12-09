def inject_after(filepath, anchor, code_block):
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()
    for i, line in enumerate(lines):
        if anchor in line:
            lines.insert(i + 1, code_block + "\n")
            with open(filepath, "w", encoding="utf-8") as f:
                f.writelines(lines)
            print(f"[OK] {filepath} -> {anchor}")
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
            print(f"[OK] {filepath} -> {anchor}")
            return
    raise RuntimeError(f"Anchor '{anchor}' not found in {filepath}")

# 1. fs/exec.c
inject_before("fs/exec.c", "static int do_execveat_common(", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern bool ksu_execveat_hook __read_mostly;
extern int ksu_handle_execveat(int *fd, struct filename **filename_ptr, void *argv, void *envp, int *flags);
extern int ksu_handle_execveat_sucompat(int *fd, struct filename **filename_ptr, void *argv, void *envp, int *flags);
#endif""")
inject_after("fs/exec.c", "if (IS_ERR(filename))", """#ifdef CONFIG_KSU_MANUAL_HOOK
if (unlikely(ksu_execveat_hook))
ksu_handle_execveat(&fd, &filename, &argv, &envp, &flags);
else
ksu_handle_execveat_sucompat(&fd, &filename, &argv, &envp, &flags);
#endif""")

# 2. fs/open.c
inject_before("fs/open.c", "long do_faccessat(", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern int ksu_handle_faccessat(int *dfd, const char __user **filename_user, int *mode, int *flags);
#endif""")
inject_before("fs/open.c", "if (mode & ~S_IRWXO)", """#ifdef CONFIG_KSU_MANUAL_HOOK
ksu_handle_faccessat(&dfd, &filename, &mode, NULL);
#endif""")

# 3. fs/read_write.c
inject_before("fs/read_write.c", "ssize_t vfs_read(", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern bool ksu_vfs_read_hook __read_mostly;
extern int ksu_handle_vfs_read(struct file **file_ptr, char __user **buf_ptr, size_t *count_ptr, loff_t **pos);
#endif""")
inject_before("fs/read_write.c", "if (!(file->f_mode & FMODE_READ))", """#ifdef CONFIG_KSU_MANUAL_HOOK
if (unlikely(ksu_vfs_read_hook))
ksu_handle_vfs_read(&file, &buf, &count, &pos);
#endif""")

# 4. fs/stat.c
inject_before("fs/stat.c", "int vfs_statx(", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern int ksu_handle_stat(int *dfd, const char __user **filename_user, int *flags);
#endif""")
inject_before("fs/stat.c", "if ((flags & ~(AT_SYMLINK_NOFOLLOW", """#ifdef CONFIG_KSU_MANUAL_HOOK
ksu_handle_stat(&dfd, &filename, &flags);
#endif""")

# 5. drivers/input/input.c
inject_before("drivers/input/input.c", "void input_event(", """#ifdef CONFIG_KSU_MANUAL_HOOK
extern bool ksu_input_hook __read_mostly;
extern int ksu_handle_input_handle_event(unsigned int *type, unsigned int *code, int *value);
#endif""")
inject_after("drivers/input/input.c", "if (is_event_supported(type, dev->evbit, EV_MAX)) {", """#ifdef CONFIG_KSU_MANUAL_HOOK
if (unlikely(ksu_input_hook))
ksu_handle_input_handle_event(&type, &code, &value);
#endif""")
